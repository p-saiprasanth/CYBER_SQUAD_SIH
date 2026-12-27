# Cyber Squad (SIH)

An academic team prototype for investigation graph and evidence management, developed for the college-level Smart India Hackathon project. Explore fictional case records, evidence integrity and explicit relationship graphs through a working local application.

## Features

- Authenticated analyst and read-only viewer roles.
- Case creation, status management and persistent structured records.
- SHA-256 evidence registration and verification.
- Visual case-to-evidence graph with an audit history.
- Two interfaces: lightweight web demo and connected React workspace.

## Tech Stack

React · TypeScript · Vite · FastAPI · Python · SQLite

The separate research components explore PostgreSQL, Neo4j and heuristic graph analysis.

## Getting Started

From the repository root:

```bash
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r local_demo/requirements.txt
python -m local_demo.run
```

Open http://127.0.0.1:8000. First startup prints the generated demo credentials.

**React interface:** keep the Python backend running, then run `cd frontend`, `npm install`, `npm run dev` in a separate terminal. Open http://127.0.0.1:3000/local-demo.

## Testing

```bash
python -m unittest discover -s local_demo/tests -p "test_*.py" -v
```

Nine integration tests passed, along with fresh dependency installation, TypeScript checks, Vite build and Chromium end-to-end tests for both interfaces. See [local demo guide](local_demo/README.md) and [React testing guide](frontend/LOCAL_DEMO.md).

## Project Structure

| Module | Purpose |
| --- | --- |
| [local_demo](local_demo/) | Integrated API, SQLite database and web demo |
| [frontend](frontend/) | React interface |
| [backend](backend/) | Original standalone API prototype |
| [database](database/) | PostgreSQL schema and seed |
| [AI_layer](AI_layer/) | Experimental graph analysis |
| [datasets](datasets/) | Fictional research data |
| [security_module](security_module/) | Separate security research utilities |

**Scope:** working academic prototype using synthetic data. Original mock screens, external database integrations and heuristic scoring remain research work; not a production investigation system or predictor of criminality.
