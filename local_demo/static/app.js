"use strict";
const $=id=>document.getElementById(id);
const ui={user:null,csrf:"",selected:null,evidence:[],verification:null};
const NS="http://www.w3.org/2000/svg";
function put(id,value){$(id).textContent=value??"";}
function show(id,isVisible){$(id).hidden=!isVisible;}
function node(tag,cls,text){const el=document.createElement(tag);if(cls)el.className=cls;if(text!==undefined)el.textContent=text;return el;}
function notice(message,error=false){const n=$("notice");n.textContent=message;n.className=error?"notice error":"notice";n.hidden=false;}
function clearNotice(){$("notice").hidden=true;}
async function api(path,method="GET",data){
 const headers={Accept:"application/json"};
 if(method!=="GET"&&method!=="HEAD"){headers["Content-Type"]="application/json";if(ui.csrf)headers["X-CSRF-Token"]=ui.csrf;}
 const response=await fetch(path,{method,headers,credentials:"same-origin",...(data!==undefined?{body:JSON.stringify(data)}:{})});
 let body={};try{body=await response.json();}catch{}
 if(!response.ok){
   if(response.status===401 && path!=="/api/auth/login" && path!=="/api/session") renderLogin();
   const error=typeof body.detail==="string"?body.detail:(Array.isArray(body.detail)?"Check the input and try again.":"Request failed ("+response.status+")");
   throw new Error(error);
 }
 return body;
}
function renderLogin(){
 ui.user=null;ui.csrf="";ui.selected=null;ui.evidence=[];ui.verification=null;
 show("login-view",true);show("workspace",false);
 $("password").value="";
}
function setRole(){
 document.querySelectorAll(".analyst-only").forEach(el=>{el.hidden=ui.user.role!=="analyst";});
 show("verify-form",false);
}
async function renderWorkspace(user){
 ui.user=user;ui.csrf=user.csrf;show("login-view",false);show("workspace",true);
 put("session-info","Signed in as "+user.username+" · "+user.role);
 setRole();await refresh();
}
function busy(form,yes){form.querySelectorAll("button,input,textarea,select").forEach(el=>el.disabled=yes);}
function handleForm(id,fn){const form=$(id);form.addEventListener("submit",async e=>{e.preventDefault();clearNotice();busy(form,true);try{await fn();}catch(err){notice(err.message,true);}finally{busy(form,false);}});}
function dateText(iso){const date=new Date(iso);return Number.isNaN(date.getTime())?String(iso):date.toISOString().slice(0,19).replace("T"," ");}
async function refresh(){
 const [dashboard,cases,audit]=await Promise.all([api("/api/dashboard"),api("/api/cases"),api("/api/audit")]);
 put("m-cases",dashboard.cases);put("m-open",dashboard.open);put("m-review",dashboard.review);put("m-evidence",dashboard.evidence);
 const list=$("case-list");list.replaceChildren();
 if(!cases.length) list.append(node("p","muted","No cases yet."));
 for(const c of cases){
   const btn=node("button","case-link"+(c.id===ui.selected?" active":""));btn.type="button";
   btn.append(node("strong","",c.title),node("span","small","CS-"+c.id+" · "+c.status+" · "+c.evidence_count+" evidence"));
   btn.addEventListener("click",async()=>{clearNotice();ui.selected=c.id;try{await refresh();}catch(e){notice(e.message,true);}});
   list.append(btn);
 }
 const tbody=$("audit-rows");tbody.replaceChildren();
 for(const event of audit){const tr=node("tr");for(const value of [dateText(event.created_at),event.actor,event.action.replaceAll("_"," "),event.target])tr.append(node("td","",value));tbody.append(tr);}
 if(ui.selected===null&&cases.length)ui.selected=cases[0].id;
 if(ui.selected!==null) {
   if(!cases.some(c=>c.id===ui.selected)){ui.selected=null;show("case-detail",false);show("evidence-panel",false);show("empty-detail",true);}
   else await loadCase(ui.selected);
 } else {show("case-detail",false);show("evidence-panel",false);show("empty-detail",true);}
 // Updating active class after selection keeps initial highlight accurate.
 const buttons=list.querySelectorAll(".case-link");cases.forEach((c,i)=>buttons[i]?.classList.toggle("active",c.id===ui.selected));
}
async function loadCase(id){
 const [c,evidence,graph]=await Promise.all([api("/api/cases/"+id),api("/api/cases/"+id+"/evidence"),api("/api/cases/"+id+"/graph")]);
 if(ui.selected!==id)return;
 ui.evidence=evidence;ui.verification=null;
 show("case-detail",true);show("evidence-panel",true);show("empty-detail",false);
 put("detail-id","CASE CS-"+c.id);put("detail-title",c.title);put("detail-description",c.description);put("detail-status",c.status);
 $("status-select").value=c.status;put("evidence-count",evidence.length+(evidence.length===1?" item":" items"));show("verify-form",false);
 renderEvidence();renderGraph(graph);
}
function renderEvidence(){
 const list=$("evidence-list");list.replaceChildren();
 if(!ui.evidence.length)list.append(node("p","muted","No evidence registered."));
 for(const e of ui.evidence){
   const row=node("article","evidence-row");const detail=node("div");detail.append(node("h4","",e.label),node("p","",dateText(e.created_at)+" UTC · "+e.content),node("p","hash",e.sha256));row.append(detail);
   if(ui.user.role==="analyst"){
     const button=node("button","ghost","Verify");button.type="button";button.addEventListener("click",()=>{ui.verification=e.id;put("verify-target","Evidence #"+e.id+" · "+e.label);$("verify-text").value=e.content;$("verify-result").textContent="";show("verify-form",true);$("verify-text").focus();});row.append(button);
   }list.append(row);
 }
}
function svg(tag,attrs,text){const el=document.createElementNS(NS,tag);for(const [k,v] of Object.entries(attrs||{}))el.setAttribute(k,String(v));if(text!==undefined)el.textContent=text;return el;}
function renderGraph(graph){
 const canvas=$("graph");canvas.replaceChildren();
 const found=graph.nodes||[];const edges=graph.edges||[];const points=new Map();
 const items=found.slice(1);
 const n=items.length;const width=640;const rows=Math.max(1,Math.ceil(n/4));const height=Math.max(220,160+rows*90);
 canvas.setAttribute("viewBox","0 0 "+width+" "+height);
 if(!found.length)return;
 points.set(found[0].id,{x:320,y:55});
 items.forEach((v,i)=>{const row=Math.floor(i/4);const start=row*4;const thisRow=Math.min(4,n-start);const index=i-start;points.set(v.id,{x:80+(Math.max(1,thisRow)-1===0?240:index*(480/(thisRow-1))),y:145+90*row});});
 for(const e of edges){const a=points.get(e.source),b=points.get(e.target);if(a&&b)canvas.append(svg("line",{x1:a.x,y1:a.y,x2:b.x,y2:b.y,stroke:"#4b7775","stroke-width":1.5}));}
 for(const v of found){const p=points.get(v.id);if(!p)continue;const isCase=v.type==="case";canvas.append(svg("circle",{cx:p.x,cy:p.y,r:isCase?27:18,fill:isCase?"#234e45":"#20343c",stroke:isCase?"#75d4c8":"#e6bb73","stroke-width":2}));canvas.append(svg("text",{x:p.x,y:p.y+4,"text-anchor":"middle",fill:"#edf0e9","font-size":11,"font-weight":700},isCase?"CS":"E"));const label=String(v.label);const txt=svg("text",{x:p.x,y:p.y+(isCase?39:31),"text-anchor":"middle",fill:"#a3b2b2","font-size":10},label.length>24?label.slice(0,22)+"…":label);txt.append(svg("title",{},label));canvas.append(txt);}
 put("graph-caption",found.length+(found.length===1?" node":" nodes")+" · "+edges.length+(edges.length===1?" explicit link":" explicit links"));
}
handleForm("login-form",async()=>{const user=await api("/api/auth/login","POST",{username:$("username").value,password:$("password").value});$("password").value="";await renderWorkspace(user);});
handleForm("new-case-form",async()=>{const c=await api("/api/cases","POST",{title:$("case-title").value,description:$("case-description").value});ui.selected=c.id;$("new-case-form").reset();await refresh();notice("Fictional case created.");});
handleForm("status-form",async()=>{if(ui.selected===null)return;await api("/api/cases/"+ui.selected,"PATCH",{status:$("status-select").value});await refresh();notice("Case status updated.");});
handleForm("new-evidence-form",async()=>{if(ui.selected===null)return;await api("/api/cases/"+ui.selected+"/evidence","POST",{label:$("evidence-label").value,content:$("evidence-content").value});$("new-evidence-form").reset();await refresh();notice("Evidence registered and hashed.");});
handleForm("verify-form",async()=>{if(ui.verification===null)return;const result=await api("/api/evidence/"+ui.verification+"/verify","POST",{content:$("verify-text").value});const target=$("verify-result");target.className=result.verified?"result":"result bad";target.textContent=result.verified?"Integrity verified — SHA-256 matches.":"Integrity mismatch — candidate text differs.";const audit=await api("/api/audit");const t=$("audit-rows");t.replaceChildren();for(const a of audit){const tr=node("tr");for(const value of [dateText(a.created_at),a.actor,a.action.replaceAll("_"," "),a.target])tr.append(node("td","",value));t.append(tr);}});
$("refresh").addEventListener("click",()=>refresh().catch(err=>notice(err.message,true)));
$("logout").addEventListener("click",async()=>{try{await api("/api/auth/logout","POST",{});renderLogin();clearNotice();}catch(e){notice(e.message,true);}});
$("cancel-verify").addEventListener("click",()=>{ui.verification=null;show("verify-form",false);});
api("/api/session").then(renderWorkspace).catch(renderLogin);
