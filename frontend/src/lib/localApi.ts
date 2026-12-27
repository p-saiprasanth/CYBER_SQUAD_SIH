export type Session = { username: string; role: string; csrf: string };
export type Status = 'open' | 'review' | 'closed';
export type CaseRecord = {
  id: string | number; title: string; description: string;
  status: Status; created_at: string; evidence_count?: number;
};
export type Evidence = {
  id: string | number; label: string; content?: string; sha256?: string; created_at?: string;
};
export type Graph = {
  nodes: { id: string; label: string; type: string }[];
  edges: { source: string; target: string; label: string }[];
  mode: string;
};
export type Metrics = {
  cases: number; open: number; review: number; closed: number;
  evidence: number; audit_events: number;
};
export type Verification = { verified: boolean; expected_sha256: string; actual_sha256: string };
export type AuditEvent = Record<string, unknown>;

export class ApiError extends Error {
  constructor(readonly status: number, message: string) { super(message); }
}
type RequestOptions = { method?: 'GET' | 'POST' | 'PATCH'; body?: unknown; csrf?: string };
export async function api<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const headers: Record<string, string> = { Accept: 'application/json' };
  if (options.body !== undefined) headers['Content-Type'] = 'application/json';
  if (options.csrf) headers['X-CSRF-Token'] = options.csrf;
  const response = await fetch('/api' + path, {
    method: options.method ?? 'GET',
    credentials: 'same-origin',
    headers,
    body: options.body === undefined ? undefined : JSON.stringify(options.body),
    cache: 'no-store',
  });
  const text = await response.text();
  let data: unknown;
  try { data = text ? JSON.parse(text) : undefined; }
  catch { throw new ApiError(response.status, 'Local API returned a non-JSON response. Is the backend running on port 8000?'); }
  if (!response.ok) {
    const detail = typeof data === 'object' && data !== null ? (data as { detail?: unknown }).detail : undefined;
    throw new ApiError(response.status, typeof detail === 'string' ? detail : 'Request failed (' + response.status + ')');
  }
  return data as T;
}
export const pathId = (id: string | number) => encodeURIComponent(String(id));
