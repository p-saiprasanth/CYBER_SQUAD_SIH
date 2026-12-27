# Cyber Squad — Investigation Graph Analysis Prototype

An academic team prototype exploring how relationship graphs, structured evidence and explainable association scoring can support analysis of **synthetic** investigation cases. Developed in connection with the college-level Smart India Hackathon project.

## Current components

| Module | Purpose |
| --- | --- |
| `frontend/` | React + TypeScript/Vite interface with case dashboard and investigation views; Cytoscape-based graph tooling |
| `backend/backend/` | FastAPI demo routes for cases, entities, evidence, graph, dashboard, analysis, authentication and security; temporary in-memory storage and mock responses |
| `database/` | PostgreSQL schema, synthetic seed and database documentation |
| `AI_layer/` | Graph feature extraction, temporal proximity analysis, weighted association scoring and explanations |
| `datasets/` | Synthetic case-related sample files and dataset generation script |
| `security_module/` | Security-related prototype code, threat-model documentation and local demo dependencies |

## Architecture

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

## Local development

The frontend declares Node.js, React, TypeScript and Vite dependencies:

```bash
cd frontend
npm install
npm run dev
```

### Main backend (local demo)

From the repository root, create and activate a virtual environment, install the backend dependencies and use the real application entry point:

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
python -m uvicorn main:app --app-dir backend/backend --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/docs` for the demo API. The current case/evidence services use temporary in-memory data; graph and scoring responses in the main API are mocks. The separate experimental AI layer's Neo4j integration is not wired into these routes. No live database or paid AI provider is needed to run the main demo's smoke tests. All five synthetic API smoke tests passed in Python 3.12; the separate security-module API script also passed locally. Neither result establishes a production-ready service.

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

This module is a separate, local prototype for hashing, evidence verification, authentication, audit logs and rate limiting. The frontend currently uses demonstration data; the integrated frontend/backend and external database paths still need end-to-end verification. Do not deploy the development service publicly or use real credentials or records.

## Research limitations and ethical use

Association scores are heuristic signals based on graph and temporal features; they are not trained or calibrated predictions of guilt, criminal intent, or individual responsibility. The output is for academic exploration on fictional datasets only, never automated decision-making about real people. Human review, provenance, confidentiality, privacy protection, validation and bias evaluation are essential for any future real-world application.
