import { useCallback, useEffect, useState, type FormEvent } from 'react';
import { Link } from 'react-router-dom';
import { api, ApiError, pathId, type Session, type Status, type CaseRecord, type Evidence,
  type Graph, type Metrics, type Verification, type AuditEvent } from '../lib/localApi';
import './localDemo.css';

const errorMessage = (error: unknown) => error instanceof Error ? error.message : 'Unexpected local API error.';
const dateLabel = (value?: string) => {
  if (!value) return '—';
  const parsed = new Date(value);
  return Number.isNaN(parsed.getTime()) ? value : parsed.toLocaleString();
};

export default function LocalDemo() {
  const [session, setSession] = useState<Session | null>(null);
  const [initializing, setInitializing] = useState(true);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [busy, setBusy] = useState(false);
  const [metrics, setMetrics] = useState<Metrics | null>(null);
  const [cases, setCases] = useState<CaseRecord[]>([]);
  const [selected, setSelected] = useState<string | number | null>(null);
  const [record, setRecord] = useState<CaseRecord | null>(null);
  const [evidence, setEvidence] = useState<Evidence[]>([]);
  const [graph, setGraph] = useState<Graph | null>(null);
  const [audit, setAudit] = useState<AuditEvent[]>([]);
  const [status, setStatus] = useState<Status>('open');
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [label, setLabel] = useState('');
  const [content, setContent] = useState('');
  const [verifyId, setVerifyId] = useState<string | number | null>(null);
  const [verifyContent, setVerifyContent] = useState('');
  const [verification, setVerification] = useState<Verification | null>(null);
  const canWrite = session?.role === 'analyst';

  const handleError = useCallback((problem: unknown) => {
    if (problem instanceof ApiError && problem.status === 401) {
      setSession(null);
      setSelected(null);
      setRecord(null);
      setCases([]);
      setEvidence([]);
      setGraph(null);
      setAudit([]);
      setMetrics(null);
    }
    setError(errorMessage(problem));
  }, []);

  useEffect(() => {
    let active = true;
    api<Session>('/session').then(value => { if (active) setSession(value); })
      .catch(problem => {
        if (active && !(problem instanceof ApiError && problem.status === 401)) setError(errorMessage(problem));
      }).finally(() => { if (active) setInitializing(false); });
    return () => { active = false; };
  }, []);

  const refresh = useCallback(async () => {
    const [summary, caseList, events] = await Promise.all([
      api<Metrics>('/dashboard'), api<CaseRecord[]>('/cases'), api<AuditEvent[]>('/audit'),
    ]);
    setMetrics(summary); setCases(caseList); setAudit(events);
    setSelected(previous => previous !== null && caseList.some(row => row.id === previous) ? previous : (caseList[0]?.id ?? null));
  }, []);

  const loadCase = useCallback(async (id: string | number) => {
    const path = '/cases/' + pathId(id);
    const [detail, items, connections] = await Promise.all([
      api<CaseRecord>(path), api<Evidence[]>(path + '/evidence'), api<Graph>(path + '/graph'),
    ]);
    return { detail, items, connections };
  }, []);

  const applyCase = useCallback((data: Awaited<ReturnType<typeof loadCase>>) => {
    setRecord(data.detail);
    setStatus(data.detail.status);
    setEvidence(data.items);
    setGraph(data.connections);
  }, []);

  useEffect(() => {
    if (session) refresh().catch(handleError);
  }, [session, refresh, handleError]);

  useEffect(() => {
    let active = true;
    setRecord(null); setEvidence([]); setGraph(null);
    setVerification(null); setVerifyId(null); setVerifyContent('');
    setLabel(''); setContent('');
    if (session && selected !== null) loadCase(selected).then(data => {
      if (active) applyCase(data);
    }).catch(problem => { if (active) handleError(problem); });
    return () => { active = false; };
  }, [session, selected, loadCase, applyCase, handleError]);

  async function login(event: FormEvent) {
    event.preventDefault(); setBusy(true); setError(''); setNotice('');
    try {
      const value = await api<Session>('/auth/login', { method: 'POST', body: { username, password } });
      setSession(value);
      setNotice('Local session authenticated.');
    } catch (problem) { handleError(problem); }
    finally { setPassword(''); setBusy(false); }
  }
  async function mutate(action: () => Promise<void>, success: string) {
    if (!session || busy) return;
    setBusy(true); setError(''); setNotice('');
    try { await action(); setNotice(success); }
    catch (problem) { handleError(problem); }
    finally { setBusy(false); }
  }
  function createCase(event: FormEvent) {
    event.preventDefault();
    if (!session || !canWrite) return;
    void mutate(async () => {
      const created = await api<CaseRecord>('/cases', { method: 'POST', body: { title, description }, csrf: session.csrf });
      setTitle(''); setDescription(''); await refresh(); setSelected(created.id);
    }, 'Synthetic case created.');
  }
  function updateStatus(event: FormEvent) {
    event.preventDefault();
    if (!session || !canWrite || selected === null) return;
    const id = selected;
    void mutate(async () => {
      await api('/cases/' + pathId(id), { method: 'PATCH', body: { status }, csrf: session.csrf });
      await refresh(); applyCase(await loadCase(id));
    }, 'Case status updated.');
  }
  function addEvidence(event: FormEvent) {
    event.preventDefault();
    if (!session || !canWrite || selected === null) return;
    const id = selected;
    void mutate(async () => {
      await api('/cases/' + pathId(id) + '/evidence', { method: 'POST', body: { label, content }, csrf: session.csrf });
      setLabel(''); setContent(''); await refresh(); applyCase(await loadCase(id));
    }, 'Synthetic evidence registered.');
  }
  function verify(event: FormEvent) {
    event.preventDefault();
    if (!session || !canWrite || verifyId === null) return;
    setVerification(null);
    void mutate(async () => {
      const result = await api<Verification>('/evidence/' + pathId(verifyId) + '/verify', {
        method: 'POST', body: { content: verifyContent }, csrf: session.csrf,
      });
      setVerification(result); await refresh();
    }, 'Hash comparison complete.');
  }
  function logout() {
    if (!session) return;
    void mutate(async () => {
      await api('/auth/logout', { method: 'POST', csrf: session.csrf });
      setSession(null); setUsername(''); setSelected(null); setCases([]); setRecord(null);
      setMetrics(null); setEvidence([]); setGraph(null); setAudit([]); setVerification(null);
    }, 'Signed out locally.');
  }
  const messages = <div aria-live="polite">
    {error && <p className="wd-message wd-error" role="alert">{error}</p>}
    {notice && <p className="wd-message wd-success">{notice}</p>}
  </div>;

  return <div className="wd">
    <header className="wd-header">
      <div><p className="wd-kicker">CYBER SQUAD • LOCAL ACADEMIC DEMO</p><h1>Case and evidence workspace</h1></div>
      <div className="wd-actions"><Link to="/">Original visual prototype</Link>
        {session && <button disabled={busy} onClick={logout}>Sign out</button>}</div>
    </header>
    <p className="wd-banner"><strong>Synthetic demonstrations only.</strong> Use invented case details and harmless fictional evidence text. This workspace does not identify or predict real people, contact outside services, or constitute a production investigative system.</p>
    {messages}
    {initializing ? <p>Checking local session…</p> : !session ? <section className="wd-card wd-login">
      <h2>Local demo login</h2>
      <p>Start the separate local-demo backend and use only its generated demo account. Do not enter a real account password.</p>
      <form onSubmit={login}>
        <label>Demo username<input autoComplete="username" required value={username} onChange={event => setUsername(event.target.value)} /></label>
        <label>Demo password<input type="password" autoComplete="current-password" required value={password} onChange={event => setPassword(event.target.value)} /></label>
        <button disabled={busy} type="submit">{busy ? 'Signing in…' : 'Sign in'}</button>
      </form>
    </section> : <>
      <p className="wd-session">Local session: <strong>{session.username}</strong> · {session.role}{!canWrite && ' (read only)'}</p>
      <section className="wd-metrics" aria-label="Case overview">
        {Object.entries(metrics ?? {}).map(([key,value]) => <article key={key}><span>{key.replace(/_/g,' ')}</span><strong>{value}</strong></article>)}
      </section>
      <div className="wd-columns">
        <section className="wd-card">
          <h2>Synthetic cases</h2>
          <ul className="wd-list">
            {cases.map(item => <li key={item.id}>
              <button className={selected === item.id ? 'wd-select active' : 'wd-select'} aria-pressed={selected === item.id}
                disabled={busy} onClick={() => setSelected(item.id)}>
                <strong>{item.title}</strong><span>{item.status} · {item.evidence_count ?? 0} evidence records</span>
              </button>
            </li>)}
            {cases.length === 0 && <li>No synthetic cases yet.</li>}
          </ul>
          {canWrite && <><h3>New fictional case</h3>
          <form onSubmit={createCase}>
            <label>Title<input required minLength={3} maxLength={100} value={title} onChange={event => setTitle(event.target.value)} /></label>
            <label>Fictional description<textarea required minLength={5} rows={3} maxLength={2000} value={description} onChange={event => setDescription(event.target.value)} /></label>
            <button type="submit" disabled={busy}>Create case</button>
          </form></>}
        </section>
        <section className="wd-card">
          <h2>Case detail</h2>
          {selected === null ? <p>Select or create a case.</p> : !record ? <p>Loading case…</p> : <>
            <h3>{record.title}</h3><p>{record.description}</p>
            <p className="wd-muted">Created {dateLabel(record.created_at)}</p>
            {canWrite ? <form onSubmit={updateStatus} className="wd-row">
              <div><label htmlFor="local-case-status">Status</label><select id="local-case-status" value={status} onChange={event=>setStatus(event.target.value as Status)}>
                <option value="open">Open</option><option value="review">Review</option><option value="closed">Closed</option>
              </select></div><button disabled={busy} type="submit">Save status</button>
            </form> : <p>Status: <strong>{record.status}</strong></p>}
            <h3>Evidence records</h3>
            <ul className="wd-list">
              {evidence.map(item => <li key={item.id} className="wd-evidence">
                <strong>{item.label}</strong><span className="wd-muted">{dateLabel(item.created_at)}</span>
                {item.sha256 && <code>{item.sha256}</code>}
                {canWrite && <button disabled={busy} onClick={() => { setVerifyId(item.id); setVerifyContent(item.content ?? ''); setVerification(null); }}>Check content hash</button>}
              </li>)}
              {evidence.length === 0 && <li>No evidence records.</li>}
            </ul>
            {canWrite && <form onSubmit={addEvidence}>
              <label>Fictional evidence label<input required maxLength={100} value={label} onChange={event=>setLabel(event.target.value)} /></label>
              <label>Harmless synthetic evidence text<textarea required maxLength={10000} rows={4} value={content} onChange={event=>setContent(event.target.value)} /></label>
              <button disabled={busy} type="submit">Register evidence and hash</button>
            </form>}
            {canWrite && verifyId !== null && <form onSubmit={verify} className="wd-verification">
              <h3>Verify evidence #{verifyId}</h3>
              <label>Candidate text<textarea required maxLength={10000} rows={3} value={verifyContent} onChange={event=>setVerifyContent(event.target.value)} /></label>
              <button disabled={busy} type="submit">Compare SHA-256</button>
              {verification && <div aria-live="polite">
                <strong className={verification.verified ? 'wd-match' : 'wd-mismatch'}>{verification.verified ? 'Hash matches' : 'Hash mismatch'}</strong>
                <p>Expected: <code>{verification.expected_sha256}</code></p>
                <p>Actual: <code>{verification.actual_sha256}</code></p>
              </div>}
            </form>}
          </>}
        </section>
      </div>
      <div className="wd-columns">
        <section className="wd-card">
          <h2>Explicit case relationships</h2>
          <p className="wd-muted">Recorded links only, no inferred relationships or predictive scoring.</p>
          {graph ? <>
            <p>Mode: <strong>{graph.mode}</strong></p>
            <div className="wd-nodes">{graph.nodes.map(node => <div key={node.id}><strong>{node.label}</strong><span>{node.type}</span></div>)}</div>
            <ul className="wd-list">{graph.edges.map((edge,index) => <li key={index}>
              {graph.nodes.find(n=>n.id===edge.source)?.label ?? edge.source} → {edge.label} → {graph.nodes.find(n=>n.id===edge.target)?.label ?? edge.target}
            </li>)}</ul>
          </> : <p>Choose a case to view its recorded relationships.</p>}
        </section>
        <section className="wd-card">
          <h2>Local audit log</h2>
          <button disabled={busy} onClick={() => void refresh().catch(handleError)}>Refresh workspace</button>
          <ul className="wd-list">
            {audit.map((event,index) => <li key={index} className="wd-audit">
              <dl>{Object.entries(event).map(([key,value]) => <div key={key}><dt>{key.replace(/_/g,' ')}</dt><dd>{typeof value === 'string' ? value : JSON.stringify(value)}</dd></div>)}</dl>
            </li>)}
            {audit.length === 0 && <li>No audit events.</li>}
          </ul>
        </section>
      </div>
    </>}
    <footer>Localhost-only educational interface • Original React visuals are preserved as a separate mock prototype.</footer>
  </div>;
}
