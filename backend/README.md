# Cyber Squad — legacy API prototype

This directory contains the original FastAPI routes for cases, entities, evidence, graph, dashboard, analysis, authentication and security. Several responses are mocks or in-memory records. For the working authenticated SQLite-backed case/evidence application, use [local_demo](../local_demo/README.md) instead.

## Local test (from repository root)

```bash
python -m pip install -r backend/requirements.txt
python -m uvicorn main:app --app-dir backend/backend --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs. In a separate terminal, run `python -m unittest test_smoke.py -v` from `backend/backend/`. Six synthetic API smoke tests passed. This does not verify a live PostgreSQL or Neo4j connection. Do not use real records, existing tracked credentials, or public deployment.
