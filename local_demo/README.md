# Cyber Squad — integrated local demo

A self-contained, runnable implementation of the academic case and evidence workflow using **fictional data only**. This additive module preserves the original React, backend, dataset and security-module prototypes. It does not connect to the older tracked configurations, external databases, paid model APIs or real investigation records.

## Start in minutes

From the root of the cloned GitHub repository:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r local_demo/requirements.txt
python -m local_demo.run
```

Open **http://127.0.0.1:8000**. The first run creates a private, local SQLite database under `local_demo/data/` and generates two random passwords printed to the terminal once (users `analyst` and `viewer`). Save the local demo passwords privately. You can supply your own 12+ character demo passwords before the first run:

```powershell
$env:CYBER_SQUAD_DEMO_PASSWORD = "choose-a-fresh-demo-password"
$env:CYBER_SQUAD_VIEWER_PASSWORD = "choose-another-demo-password"
python -m local_demo.run
```

For another fresh test database, set `CYBER_SQUAD_DEMO_DB` to a new local path. The app never automatically deletes records and never resets an existing user's password on startup.

## Architecture and implemented features

| Layer | Implementation |
| --- | --- |
| Frontend | Responsive HTML/CSS/JavaScript rendered on the same origin; no npm or CDN required |
| API | FastAPI with validated request bodies, meaningful error codes and local OpenAPI JSON at `/openapi.json` |
| Database | SQLite schema, parameterized queries, foreign keys, persistent case/evidence/session/audit records |
| Authentication | Salted PBKDF2-SHA256 password hashes, random session tokens stored as hashes, expiry and login throttling |
| Authorization | Analyst can create cases and evidence, change case status and verify evidence; viewer can only read |
| Browser security | HttpOnly SameSite cookies, CSRF token and Origin checking, host allowlist, basic security headers |
| Evidence integrity | SHA-256 registration and recomputation; match/mismatch result and audit event |
| Graph | Explicit saved case-to-evidence relationships shown visually; no automated inference about people |
| Audit | Recent authenticated activity and case/evidence events, persisted in the local database |

The dashboard displays case counts; select the preseeded fictional case or create your own. Register synthetic evidence text, then use Verify to check original and changed text. Case statuses, evidence and audit entries survive server restarts. Use the viewer login to see read-only mode.

## Test

```bash
python -m unittest discover -s local_demo/tests -p "test_*.py" -v
```

The nine tests passed locally. They use disposable SQLite databases and synthetic accounts, covering actual HTTP API responses, authentication, authorization, rate limiting, CSRF, input validation, case and evidence lifecycle, SHA-256 evidence verification, saved relationships and persistence across app restarts.

Optional browser test (requires Playwright and a working Chromium install):

```bash
python -m pip install playwright
python -m playwright install chromium
python local_demo/tests/browser_smoke.py
```

The browser smoke test also passed against a disposable loopback server and Chromium: sign-in, case creation, evidence registration, matching/tampered evidence verification, graph, audit log, logout and the viewer role. Use `CHROMIUM_PATH` if a custom Chromium executable is installed.

## Scope and limitations

This is a **localhost academic demo**. The default runner binds to loopback only; do not expose it to the internet. No production identity system, tamper-proof audit ledger, real evidence chain-of-custody, live PostgreSQL/Neo4j, person association prediction, integrated model provider or third-party deployment is claimed. The code demonstrates evidence workflows with fictional records and explicit links; it is not suitable for use with sensitive records or consequential decisions about people.

The original visual screens in `frontend/` remain mock learning prototypes, but its `/local-demo` route connects to this API. For the React setup and browser checks, see [the React demo guide](../frontend/LOCAL_DEMO.md). The legacy `backend/`, `database/`, `AI_layer/`, and `security_module/` remain separate research prototypes. Do not use their existing tracked credentials; the integrated demo doesn't read them.
