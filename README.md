# Cyber Squad — Investigation Graph Analysis Prototype

An academic team prototype exploring how relationship graphs, structured evidence and explainable association scoring can support analysis of **synthetic** investigation cases. Developed in connection with the college-level Smart India Hackathon project.

## Current components

| Module | Purpose |
| --- | --- |
| `frontend/` | React + TypeScript/Vite interface with case dashboard and investigation views; Cytoscape-based graph tooling |
| `backend/backend/` | FastAPI routes for cases, entities, evidence, graph, dashboard, analysis, authentication and security |
| `database/` | PostgreSQL schema, synthetic seed and database documentation |
| `AI_layer/` | Graph feature extraction, temporal proximity analysis, weighted association scoring and explanations |
| `datasets/` | Synthetic case-related sample files and dataset generation script |
| `security_module/` | Security-related prototype code, threat-model documentation and local demo dependencies |

## Architecture

```text
Synthetic case data
       ↓
PostgreSQL case/evidence storage + Neo4j graph queries
       ↓
FastAPI routes + experimental graph/temporal scoring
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

For the backend, use an isolated Python environment, configure a local test PostgreSQL/Neo4j database, and review `database/README.md` and the FastAPI entry point. The prototype does not yet include a complete reproducible backend dependency manifest and integrated setup instructions. Some imports, configuration handling and API integration still need validation; do not assume the full stack is runnable without resolving them.

## Research limitations and ethical use

Association scores are heuristic signals based on graph and temporal features; they are not trained or calibrated predictions of guilt, criminal intent, or individual responsibility. The output is for academic exploration on fictional datasets only, never automated decision-making about real people. Human review, provenance, confidentiality, privacy protection, validation and bias evaluation are essential for any future real-world application.
