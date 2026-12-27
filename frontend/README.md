# Cyber Squad — React interface

React 19, TypeScript and Vite interface for the Smart India Hackathon academic prototype. The connected route is `/local-demo`, backed by the local FastAPI/SQLite service for fictional cases, evidence verification, explicit graph relationships and audit history. The other pages are original visual mockups, not production screens.

## Run locally

Start the backend using [the integrated demo guide](../local_demo/README.md). In this directory run:

```bash
npm install
npm run dev
```

Open http://127.0.0.1:3000/local-demo and use the generated synthetic demo login. No real credentials or data; do not expose the development servers publicly.

## Checks

```bash
npm run lint
npm run build
```

Both passed locally, along with a real Chromium smoke test for the integrated workflow. For setup, proxy behavior and repeatable browser test commands, see [LOCAL_DEMO.md](LOCAL_DEMO.md).
