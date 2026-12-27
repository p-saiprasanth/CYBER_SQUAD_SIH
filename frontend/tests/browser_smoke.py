"""Run the React frontend against a disposable synthetic local-demo API.

Run after installing frontend dependencies and building with npm run build:
    python frontend/tests/browser_smoke.py
Requires Playwright + Chromium, and loopback ports 3000 and 8000 available.
CHROMIUM_PATH may identify an installed Chromium executable.
SIH_DEMO_ROOT optionally points to a separate checkout of the local-demo backend.
"""
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

FRONTEND = Path(__file__).resolve().parents[1]
BACKEND = Path(os.getenv("SIH_DEMO_ROOT", str(FRONTEND.parent))).resolve()
BASE = "http://127.0.0.1:3000"
TEST_ANALYST = "synthetic-react-test-password"
TEST_VIEWER = "synthetic-react-viewer-password"


def assert_port_free(port):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", port))


def run():
    expect.set_options(timeout=20000)
    for port in (3000, 8000):
        assert_port_free(port)
    node = shutil.which("node")
    if not node:
        raise RuntimeError("Install Node first")
    if not (FRONTEND / 'dist/index.html').exists():
        raise RuntimeError('Run npm run build in frontend first')
    with tempfile.TemporaryDirectory(prefix="sih-react-browser-") as temp:
        env = {
            **os.environ,
            "CYBER_SQUAD_DEMO_DB": str(Path(temp) / "react-demo.sqlite3"),
            "CYBER_SQUAD_DEMO_PASSWORD": TEST_ANALYST,
            "CYBER_SQUAD_VIEWER_PASSWORD": TEST_VIEWER,
        }
        server = subprocess.Popen(
            [sys.executable, "-m", "local_demo.run", "--port", "8000"],
            cwd=BACKEND, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        vite = None
        try:
            vite = subprocess.Popen(
                [node, str(FRONTEND / "node_modules/vite/bin/vite.js"), "preview", "--port", "3000", "--host", "127.0.0.1", "--strictPort"],
                cwd=FRONTEND, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            for _ in range(160):
                try:
                    with urllib.request.urlopen(BASE + "/api/health", timeout=1) as response:
                        result = json.load(response)
                    if result.get("mode") == "synthetic-local":
                        break
                except OSError:
                    pass
                if server.poll() is not None or vite.poll() is not None:
                    raise RuntimeError("One of the local demo services exited")
                time.sleep(0.2)
            else:
                raise RuntimeError("Synthetic local API was not available through the Vite proxy")

            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or None, headless=True, args=["--no-sandbox"])
                page = browser.new_page(viewport={"width": 1280, "height": 900})
                page.set_default_timeout(30000)
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.on("response", lambda response: print("API", response.request.method, response.url.split("/api",1)[1], response.status, flush=True) if "/api/" in response.url else None)
                page.goto(BASE + "/local-demo")

                # A non-local Origin must never acquire the proxy's trusted Origin.
                blocked = page.request.post(BASE + "/api/auth/login",
                    headers={"Origin": "https://outside.invalid"},
                    data={"username": "analyst", "password": TEST_ANALYST})
                assert blocked.status == 403, "Cross-origin mutation was not rejected"

                page.get_by_label("Demo username").fill("analyst")
                page.get_by_label("Demo password").fill(TEST_ANALYST)
                page.get_by_role("button", name="Sign in").click(no_wait_after=True)
                expect(page.get_by_role("heading", name="Synthetic cases")).to_be_visible()
                expect(page.get_by_role("heading", name="Synthetic training case")).to_be_visible()
                page.get_by_label("Title", exact=True).fill("React fictional test case")
                page.get_by_label("Fictional description").fill("Fictional evidence workflow test")
                page.get_by_role("button", name="Create case").click(no_wait_after=True)
                expect(page.get_by_role("heading", name="React fictional test case")).to_be_visible()
                page.get_by_label("Status", exact=True).select_option("review")
                page.get_by_role("button", name="Save status").click(no_wait_after=True)
                expect(page.get_by_text("Case status updated.", exact=True)).to_be_visible(timeout=12000)
                expect(page).to_have_url(BASE + "/local-demo")
                page.get_by_label("Fictional evidence label").fill("Synthetic test note")
                page.get_by_label("Harmless synthetic evidence text").fill("Fictional content for the React test")
                page.get_by_role("button", name="Register evidence and hash").click(no_wait_after=True)
                expect(page.get_by_text("Synthetic evidence registered.", exact=True)).to_be_visible()
                page.get_by_role("button", name="Check content hash").click(no_wait_after=True)
                page.get_by_role("button", name="Compare SHA-256").click(no_wait_after=True)
                expect(page.get_by_text("Hash matches", exact=True)).to_be_visible()
                page.get_by_label("Candidate text").fill("Changed fictional content")
                page.get_by_role("button", name="Compare SHA-256").click(no_wait_after=True)
                expect(page.get_by_text("Hash mismatch", exact=True)).to_be_visible()
                expect(page.get_by_text("explicit-synthetic-relationships", exact=True)).to_be_visible()
                expect(page.get_by_text("evidence_mismatch", exact=True)).to_be_visible()
                page.reload()
                expect(page.get_by_role("heading", name="Synthetic cases")).to_be_visible()
                page.get_by_role("button", name="Sign out").click(no_wait_after=True)
                expect(page.get_by_role("heading", name="Local demo login")).to_be_visible()
                page.get_by_label("Demo username").fill("viewer")
                page.get_by_label("Demo password").fill(TEST_VIEWER)
                page.get_by_role("button", name="Sign in").click(no_wait_after=True)
                expect(page.get_by_role("heading", name="Synthetic cases")).to_be_visible()
                expect(page.get_by_role("button", name="Create case")).to_have_count(0)
                expect(page.get_by_role("button", name="Register evidence and hash")).to_have_count(0)
                assert not errors, errors
                browser.close()
            print("REACT BROWSER SMOKE PASS: proxy origin guard, login, case/status, evidence, hash match/mismatch, graph/audit, session reload, logout, reader restrictions")
        finally:
            for process in (vite, server):
                if process and process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=15)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()


if __name__ == "__main__":
    run()
