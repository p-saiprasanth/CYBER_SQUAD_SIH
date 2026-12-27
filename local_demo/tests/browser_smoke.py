"""Optional local browser smoke test; requires Playwright and Chromium.
Starts a disposable database/server and never uses external services or real data.
Run: python local_demo/tests/browser_smoke.py
"""
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[2]
def run():
    with tempfile.TemporaryDirectory(prefix="cyber-squad-browser-") as tmp:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0)); port=sock.getsockname()[1]
        env={**os.environ,"CYBER_SQUAD_DEMO_DB":str(Path(tmp)/"browser.sqlite3"),
             "CYBER_SQUAD_DEMO_PASSWORD":"fictional-browser-analyst-password",
             "CYBER_SQUAD_VIEWER_PASSWORD":"fictional-browser-viewer-password"}
        server=subprocess.Popen([sys.executable,"-m","local_demo.run","--port",str(port)],cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        base=f"http://127.0.0.1:{port}"
        try:
            for _ in range(100):
                try:
                    urllib.request.urlopen(base+"/api/health",timeout=1).close();break
                except OSError:time.sleep(.1)
            else:raise RuntimeError("Local server did not start")
            with sync_playwright() as pw:
                exe=os.getenv("CHROMIUM_PATH") or None
                browser=pw.chromium.launch(executable_path=exe,headless=True,args=["--no-sandbox"])
                page=browser.new_page(viewport={"width":1280,"height":900})
                errors=[]
                page.on("pageerror",lambda error:errors.append(str(error)))
                page.goto(base)
                page.locator("#username").fill("analyst")
                page.locator("#password").fill("fictional-browser-analyst-password")
                page.get_by_role("button",name="Open workspace").click()
                expect(page.locator("#workspace")).to_be_visible()
                expect(page.locator("#detail-title")).to_have_text("Synthetic training case")
                page.locator("#case-title").fill("Browser synthetic case")
                page.locator("#case-description").fill("Fictional browser test record")
                page.get_by_role("button",name="Create case").click()
                expect(page.locator("#detail-title")).to_have_text("Browser synthetic case")
                page.locator("#evidence-label").fill("Browser note")
                page.locator("#evidence-content").fill("Fictional content")
                page.get_by_role("button",name="Register evidence & hash").click()
                expect(page.locator("#evidence-count")).to_have_text("1 item")
                page.get_by_role("button",name="Verify",exact=True).click()
                page.get_by_role("button",name="Compare SHA-256").click()
                expect(page.locator("#verify-result")).to_contain_text("Integrity verified")
                page.locator("#verify-text").fill("Changed fictional content")
                page.get_by_role("button",name="Compare SHA-256").click()
                expect(page.locator("#verify-result")).to_contain_text("Integrity mismatch")
                expect(page.locator("#graph-caption")).to_contain_text("2 nodes")
                expect(page.locator("#audit-rows")).to_contain_text("evidence mismatch")
                if os.getenv("DEMO_SCREENSHOT"):
                    page.screenshot(path=os.environ["DEMO_SCREENSHOT"],full_page=True)
                page.get_by_role("button",name="Sign out").click()
                expect(page.locator("#login-view")).to_be_visible()
                page.locator("#username").fill("viewer")
                page.locator("#password").fill("fictional-browser-viewer-password")
                page.get_by_role("button",name="Open workspace").click()
                expect(page.locator("#new-case-form")).to_be_hidden()
                expect(page.locator("#workspace")).to_be_visible()
                assert not errors,errors
                browser.close()
            print("BROWSER SMOKE PASS: login, case creation, evidence, SHA-256 match/mismatch, graph, audit, logout, viewer role")
        finally:
            server.terminate();server.wait(timeout=15)

if __name__=="__main__":run()
