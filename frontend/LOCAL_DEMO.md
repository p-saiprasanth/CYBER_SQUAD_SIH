# React UI for the local synthetic demo

The original landing, login, dashboard, and investigation visuals remain unchanged as a **mock visual prototype**. Their banner directs you to the connected React interface at **/local-demo**.

1. From the repository root follow the root README to start the dedicated local synthetic demo backend at http://127.0.0.1:8000. Use its generated demonstration account; never copy real credentials, connect live Neo4j/PostgreSQL providers, or provide real personal or evidence data.
2. In this frontend directory, run npm install then npm run dev. Open http://127.0.0.1:3000/local-demo.
3. Sign in with the backend's synthetic demo account. Create fictional cases, update status, register harmless text evidence, check the content hash, review explicit recorded graph links and inspect audit events.

The Vite dev and preview servers bind to loopback, use a fixed port 3000 and proxy relative /api requests to loopback port 8000. The proxy rewrites only the two exact local UI origins to the API target so the backend's same-origin checks remain effective. Session cookies are HttpOnly; the React app keeps the CSRF value in memory and includes it on protected mutations. It does not use localStorage for credentials or call any AI provider.

Checks: npm run lint; npm run build. Optional end-to-end browser smoke: run python frontend/tests/browser_smoke.py from repository root after installing Playwright/Chromium and frontend/backend dependencies and running npm run build. It starts its own disposable backend and built Vite preview server, verifies the cross-origin guard and analyst/viewer flows, and shuts both down; keep ports 3000 and 8000 free. A viewer is read-only in the UI as well as at the API. This route intentionally demonstrates case/evidence workflows with fictional records, not real-world investigation, identification or predictive risk scoring.
