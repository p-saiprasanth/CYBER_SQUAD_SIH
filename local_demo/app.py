"""Local-only end-to-end Cyber Squad demo (synthetic data, SQLite, browser UI)."""
from __future__ import annotations

import hashlib
import os
import secrets
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .database import connect, initialize, password_digest, record_audit, sha256_text, utc_now

ROOT = Path(__file__).resolve().parent
COOKIE = "cyber_squad_demo"
SESSION_TTL = 8 * 60 * 60


class Login(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=256)


class CaseInput(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str = Field(min_length=5, max_length=2000)


class CaseStatus(BaseModel):
    status: Literal["open", "review", "closed"]


class EvidenceInput(BaseModel):
    label: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=1, max_length=10000)


class VerifyInput(BaseModel):
    content: str = Field(min_length=1, max_length=10000)


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def clean_text(value: str) -> str:
    value = value.strip()
    if not value:
        raise HTTPException(status_code=422, detail="Text must not be blank")
    return value


def create_app(db_path: Path | str | None = None, supplied_passwords: dict[str, str] | None = None) -> FastAPI:
    path = Path(db_path or os.getenv("CYBER_SQUAD_DEMO_DB", str(ROOT / "data" / "demo.sqlite3"))).resolve()

    @asynccontextmanager
    async def lifespan(_app):
        initialize(path, supplied_passwords)
        yield

    app = FastAPI(title="Cyber Squad · Synthetic local demo", version="1.0.0", lifespan=lifespan, docs_url=None, redoc_url=None)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"])

    @app.middleware("http")
    async def protections(request: Request, call_next):
        origin = request.headers.get("origin")
        if request.method in {"POST", "PATCH", "PUT", "DELETE"} and origin:
            expected = f"{request.url.scheme}://{request.url.netloc}"
            if origin != expected:
                return JSONResponse({"detail":"Cross-origin mutation not allowed"}, status_code=403)
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    def current_user(request: Request):
        token = request.cookies.get(COOKIE)
        if not token or len(token) > 128:
            raise HTTPException(401, "Sign in required")
        with connect(path) as conn:
            row = conn.execute(
                "SELECT u.id,u.username,u.role,s.csrf FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token_hash=? AND s.expires_at>?",
                (token_hash(token), int(time.time())),
            ).fetchone()
            if not row:
                raise HTTPException(401, "Session expired; sign in again")
            return dict(row)

    def mutate(request: Request, user: dict = Depends(current_user)):
        csrf = request.headers.get("X-CSRF-Token", "")
        if not csrf or not secrets.compare_digest(csrf, user["csrf"]):
            raise HTTPException(403, "Missing or invalid CSRF token")
        return user

    def analyst(user: dict = Depends(mutate)):
        if user["role"] != "analyst":
            raise HTTPException(403, "Analyst role required")
        return user

    def require_case(conn, case_id):
        row = conn.execute("SELECT * FROM cases WHERE id=?", (case_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Case not found")
        return row

    @app.get("/")
    def index():
        return FileResponse(ROOT / "static" / "index.html", headers={"Cache-Control":"no-cache"})

    @app.get("/api/health")
    def health():
        with connect(path) as conn:
            conn.execute("SELECT 1").fetchone()
        return {"status":"ok", "database":"sqlite", "mode":"synthetic-local"}

    @app.post("/api/auth/login")
    def login(payload: Login, response: Response):
        username = payload.username.strip().lower()
        key = token_hash(username)
        now = int(time.time())
        blocked = False
        session_token = None
        csrf = None
        role = None
        with connect(path) as conn:
            conn.execute("DELETE FROM login_failures WHERE happened_at<=?", (now-60,))
            count = conn.execute("SELECT COUNT(*) FROM login_failures WHERE username_key=?", (key,)).fetchone()[0]
            if count >= 5:
                blocked=True
            else:
                user = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
                # Compute even for unknown accounts to reduce enumeration timing differences.
                salt = user["salt"] if user else "0" * 32
                expected = user["password_hash"] if user else "0" * 64
                valid = secrets.compare_digest(password_digest(payload.password, salt), expected) and user is not None
                if not valid:
                    conn.execute("INSERT INTO login_failures VALUES(?,?)", (key, now))
                else:
                    conn.execute("DELETE FROM login_failures WHERE username_key=?", (key,))
                    conn.execute("DELETE FROM sessions WHERE expires_at<=?", (now,))
                    session_token, csrf = secrets.token_urlsafe(32), secrets.token_urlsafe(24)
                    conn.execute("INSERT INTO sessions VALUES(?,?,?,?)", (token_hash(session_token),user["id"],csrf,now+SESSION_TTL))
                    record_audit(conn, username, "login", "local session")
                    role=user["role"]
        if blocked:
            raise HTTPException(429, "Too many login attempts; wait one minute")
        if not session_token:
            raise HTTPException(401, "Invalid username or password")
        response.set_cookie(COOKIE,session_token,httponly=True,samesite="strict",max_age=SESSION_TTL,path="/")
        return {"username":username,"role":role,"csrf":csrf}

    @app.get("/api/session")
    def session(user: dict = Depends(current_user)):
        return {"username":user["username"],"role":user["role"],"csrf":user["csrf"]}

    @app.post("/api/auth/logout")
    def logout(request: Request, response: Response, user: dict = Depends(mutate)):
        with connect(path) as conn:
            conn.execute("DELETE FROM sessions WHERE token_hash=?", (token_hash(request.cookies[COOKIE]),))
            record_audit(conn,user["username"],"logout","local session")
        response.delete_cookie(COOKIE,path="/",httponly=True,samesite="strict")
        return {"ok":True}

    @app.get("/api/dashboard")
    def dashboard(_user: dict = Depends(current_user)):
        with connect(path) as conn:
            cases=conn.execute("SELECT status,COUNT(*) AS count FROM cases GROUP BY status").fetchall()
            evidence=conn.execute("SELECT COUNT(*) FROM evidence").fetchone()[0]
            audit=conn.execute("SELECT COUNT(*) FROM audit").fetchone()[0]
        counts={"open":0,"review":0,"closed":0}
        counts.update({x["status"]:x["count"] for x in cases})
        return {"cases":sum(counts.values()),"open":counts["open"],"review":counts["review"],"closed":counts["closed"],"evidence":evidence,"audit_events":audit}

    @app.get("/api/cases")
    def list_cases(_user: dict = Depends(current_user)):
        with connect(path) as conn:
            rows=conn.execute("SELECT c.*, (SELECT COUNT(*) FROM evidence e WHERE e.case_id=c.id) AS evidence_count FROM cases c ORDER BY c.id DESC").fetchall()
            return [dict(r) for r in rows]

    @app.post("/api/cases",status_code=201)
    def new_case(payload: CaseInput, user: dict = Depends(analyst)):
        title,description=clean_text(payload.title),clean_text(payload.description)
        with connect(path) as conn:
            cid=conn.execute("INSERT INTO cases(title,description,created_at) VALUES(?,?,?)",(title,description,utc_now())).lastrowid
            record_audit(conn,user["username"],"case_created",f"case:{cid}")
            return dict(require_case(conn,cid))

    @app.get("/api/cases/{case_id}")
    def get_case(case_id: int, _user: dict = Depends(current_user)):
        with connect(path) as conn:
            return dict(require_case(conn,case_id))

    @app.patch("/api/cases/{case_id}")
    def update_status(case_id: int,payload: CaseStatus,user: dict = Depends(analyst)):
        with connect(path) as conn:
            require_case(conn,case_id)
            conn.execute("UPDATE cases SET status=? WHERE id=?", (payload.status,case_id))
            record_audit(conn,user["username"],"case_status_changed",f"case:{case_id}")
            return dict(require_case(conn,case_id))

    @app.get("/api/cases/{case_id}/evidence")
    def evidence_list(case_id: int,_user: dict = Depends(current_user)):
        with connect(path) as conn:
            require_case(conn,case_id)
            return [dict(r) for r in conn.execute("SELECT id,case_id,label,content,sha256,created_at FROM evidence WHERE case_id=? ORDER BY id",(case_id,))]

    @app.post("/api/cases/{case_id}/evidence",status_code=201)
    def evidence_add(case_id: int,payload: EvidenceInput,user: dict = Depends(analyst)):
        label=clean_text(payload.label)
        content=payload.content
        if not content.strip():
            raise HTTPException(422,"Evidence text must not be blank")
        with connect(path) as conn:
            require_case(conn,case_id)
            eid=conn.execute("INSERT INTO evidence(case_id,label,content,sha256,created_at) VALUES(?,?,?,?,?)",
                (case_id,label,content,sha256_text(content),utc_now())).lastrowid
            record_audit(conn,user["username"],"evidence_registered",f"case:{case_id}/evidence:{eid}")
            return dict(conn.execute("SELECT * FROM evidence WHERE id=?",(eid,)).fetchone())

    @app.post("/api/evidence/{evidence_id}/verify")
    def verify(evidence_id:int,payload:VerifyInput,user:dict=Depends(analyst)):
        with connect(path) as conn:
            row=conn.execute("SELECT sha256 FROM evidence WHERE id=?",(evidence_id,)).fetchone()
            if not row:
                raise HTTPException(404,"Evidence not found")
            actual=sha256_text(payload.content)
            valid=secrets.compare_digest(row["sha256"],actual)
            record_audit(conn,user["username"],"evidence_verified" if valid else "evidence_mismatch",f"evidence:{evidence_id}")
            return {"verified":valid,"expected_sha256":row["sha256"],"actual_sha256":actual}

    @app.get("/api/cases/{case_id}/graph")
    def graph(case_id:int,_user:dict=Depends(current_user)):
        # Display explicit database relationships only, not inferred personal links.
        with connect(path) as conn:
            case=require_case(conn,case_id)
            items=conn.execute("SELECT id,label FROM evidence WHERE case_id=? ORDER BY id",(case_id,)).fetchall()
        nodes=[{"id":f"case-{case_id}","label":case["title"],"type":"case"}]
        edges=[]
        for e in items:
            nodes.append({"id":f"evidence-{e['id']}","label":e["label"],"type":"evidence"})
            edges.append({"source":f"case-{case_id}","target":f"evidence-{e['id']}","label":"contains"})
        return {"nodes":nodes,"edges":edges,"mode":"explicit-synthetic-relationships"}

    @app.get("/api/audit")
    def audit(_user:dict=Depends(current_user)):
        with connect(path) as conn:
            return [dict(r) for r in conn.execute("SELECT * FROM audit ORDER BY id DESC LIMIT 100")]

    app.mount("/static",StaticFiles(directory=ROOT/"static"),name="static")
    return app


app = create_app()
