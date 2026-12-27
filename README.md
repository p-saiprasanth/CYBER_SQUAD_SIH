# Cyber Squad (SIH) — Investigation Graph & Evidence Management Prototype

An academic team prototype exploring how relationship graphs, structured evidence and explainable association scoring can support analysis of **synthetic** investigation cases. Developed in connection with the college-level Smart India Hackathon project.

## Start here: working integrated local demo

The recommended runnable version is [`local_demo/`](local_demo/README.md), a self-contained **synthetic-data-only** workflow with persistent SQLite storage, authenticated FastAPI endpoints, a same-origin web frontend, explicit relationship graph, evidence hashing and verification, and an audit trail. No external database, API key or Node.js install is needed.

From the repository root:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r local_demo/requirements.txt
python -m local_demo.run
```

Open **http://127.0.0.1:8000** (local machine only). At first startup, the terminal displays generated local demo login credentials for the analyst and viewer roles. The [local demo guide](local_demo/README.md) includes setup, API and testing details.

**Verified:** nine end-to-end API/SQLite/security integration tests passed; the Chromium browser smoke test passed from sign-in to case creation, evidence registration and verification (match/mismatch), graph, audit, logout and read-only access.

Use fictional training data only. Do not expose this development service publicly.

### Optional: connected React interface

Keep the above Python backend running. In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open **http://127.0.0.1:3000/local-demo** and sign in using the generated demo account. The React interface calls the same local FastAPI/SQLite backend for case creation, status updates, evidence hashing and verification, graph links and audit history. The original visual screens remain mockups; use `/local-demo` for the connected workflow.

**Verified:** TypeScript checks, Vite production build and a headless Chromium end-to-end test all passed against a disposable SQLite backend; tested analyst/viewer access and cross-origin rejection. See [React setup and tests](frontend/LOCAL_DEMO.md).

## Original research components (separate prototypes)

| Module | Purpose |
| --- | --- |
| `local_demo/` | Runnable integrated synthetic-data web/API/SQLite demo |
| `frontend/` | React + TypeScript/Vite visual prototype and connected `/local-demo` route; Cytoscape-based graph tooling |
| `backend/backend/` | FastAPI demo routes for cases, entities, evidence, graph, dashboard, analysis, authentication and security; temporary in-memory storage and mock responses |
| `database/` | PostgreSQL schema, synthetic seed and database documentation |
| `AI_layer/` | Graph feature extraction, temporal proximity analysis, weighted association scoring and explanations |
| `datasets/` | Synthetic case-related sample files and dataset generation script |
| `security_module/` | Security-related prototype code, threat-model documentation and local demo dependencies |

## Original prototype architecture

```text
Synthetic case data
       ↓
Demo in-memory storage and mock graph responses
(proposed PostgreSQL + Neo4j integration)
       ↓
FastAPI demo routes | separate experimental scoring module
       ↓
React investigation dashboard
```

## Original prototype development (optional)

### Legacy standalone backend (mock data)

From the repository root, create and activate a virtual environment, install the backend dependencies and use the real application entry point:

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
python -m uvicorn main:app --app-dir backend/backend --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/docs` for the demo API. The current case/evidence services use temporary in-memory data; graph and scoring responses in the main API are mocks. The separate experimental AI layer's Neo4j integration is not wired into these routes. No live database or paid AI provider is needed to run the main demo's smoke tests. All six synthetic API smoke tests passed in Python 3.12; the separate security-module API script also passed locally. Neither result establishes a production-ready service.

```bash
cd backend/backend
python -m unittest test_smoke.py -v
```

### Separate security-module prototype

From the repository root:

```bash
cd security_module
python -m pip install -r requirements.txt
python test_api.py
```

This module is a separate, local prototype for hashing, evidence verification, authentication, audit logs and rate limiting. The original frontend screens use demonstration data; the separate `/local-demo` React route uses the integrated SQLite API. The live PostgreSQL/Neo4j integration of the research prototype remains unverified. The separate integrated local demo above is tested end to end. Do not deploy the development service publicly or use real credentials or records.

## Research limitations and ethical use

Association scores are heuristic signals based on graph and temporal features; they are not trained or calibrated predictions of guilt, criminal intent, or individual responsibility. The output is for academic exploration on fictional datasets only, never automated decision-making about real people. Human review, provenance, confidentiality, privacy protection, validation and bias evaluation are essential for any future real-world application.
