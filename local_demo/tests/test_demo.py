"""End-to-end API and database tests with entirely fictional data and test-only accounts."""
import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from local_demo.app import create_app

PASSWORDS={"analyst":"local-test-analyst-password","viewer":"local-test-viewer-password"}


class IntegratedDemoTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"test.sqlite3"
        self.client=TestClient(create_app(self.path,PASSWORDS))
        self.client.__enter__()

    def tearDown(self):
        self.client.__exit__(None,None,None)
        self.tmp.cleanup()

    def login(self, username="analyst"):
        r=self.client.post("/api/auth/login",json={"username":username,"password":PASSWORDS[username]})
        self.assertEqual(r.status_code,200,r.text)
        self.assertIn("HttpOnly",r.headers["set-cookie"])
        self.assertIn("SameSite=strict",r.headers["set-cookie"])
        return {"X-CSRF-Token":r.json()["csrf"]}

    def test_health_and_static(self):
        self.assertEqual(self.client.get("/api/health").json(),{"status":"ok","database":"sqlite","mode":"synthetic-local"})
        self.assertEqual(self.client.get("/").status_code,200)
        self.assertIn("SYNTHETIC",self.client.get("/").text)
        self.assertEqual(self.client.get("/static/app.js").status_code,200)
        self.assertNotIn("secret",self.client.get("/api/health").text.lower())

    def test_authentication_required(self):
        for p in ["/api/cases","/api/dashboard","/api/audit","/api/cases/1/graph"]:
            self.assertEqual(self.client.get(p).status_code,401)

    def test_login_and_logout(self):
        headers=self.login()
        self.assertEqual(self.client.get("/api/session").json()["role"],"analyst")
        self.assertEqual(self.client.post("/api/auth/logout",headers=headers,json={}).status_code,200)
        self.assertEqual(self.client.get("/api/session").status_code,401)

    def test_case_and_evidence_end_to_end(self):
        headers=self.login()
        case=self.client.post("/api/cases",headers=headers,json={"title":"Fictional Test","description":"Synthetic test record"})
        self.assertEqual(case.status_code,201,case.text)
        cid=case.json()["id"]
        self.assertEqual(self.client.get(f"/api/cases/{cid}").status_code,200)
        updated=self.client.patch(f"/api/cases/{cid}",headers=headers,json={"status":"review"})
        self.assertEqual(updated.json()["status"],"review")
        ev=self.client.post(f"/api/cases/{cid}/evidence",headers=headers,json={"label":"Synthetic Note","content":"Fictional evidence"})
        self.assertEqual(ev.status_code,201,ev.text)
        eid=ev.json()["id"]
        self.assertEqual(len(ev.json()["sha256"]),64)
        self.assertEqual(self.client.get(f"/api/cases/{cid}/evidence").json()[0]["id"],eid)
        match=self.client.post(f"/api/evidence/{eid}/verify",headers=headers,json={"content":"Fictional evidence"})
        self.assertTrue(match.json()["verified"])
        mismatch=self.client.post(f"/api/evidence/{eid}/verify",headers=headers,json={"content":"Changed fictional evidence"})
        self.assertFalse(mismatch.json()["verified"])
        graph=self.client.get(f"/api/cases/{cid}/graph").json()
        self.assertEqual(len(graph["nodes"]),2)
        self.assertEqual(len(graph["edges"]),1)
        self.assertEqual(graph["mode"],"explicit-synthetic-relationships")
        events=[r["action"] for r in self.client.get("/api/audit").json()]
        for action in ["case_created","case_status_changed","evidence_registered","evidence_verified","evidence_mismatch"]:
            self.assertIn(action,events)

    def test_database_persistence(self):
        headers=self.login()
        created=self.client.post("/api/cases",headers=headers,json={"title":"Persistent Demo","description":"Fictional persisted case"})
        self.assertEqual(created.status_code,201)
        cid=created.json()["id"]
        with TestClient(create_app(self.path,PASSWORDS)) as second:
            second.post("/api/auth/login",json={"username":"analyst","password":PASSWORDS["analyst"]})
            self.assertEqual(second.get(f"/api/cases/{cid}").json()["title"],"Persistent Demo")

    def test_viewer_is_read_only(self):
        headers=self.login("viewer")
        self.assertEqual(self.client.get("/api/cases").status_code,200)
        self.assertEqual(self.client.post("/api/cases",headers=headers,json={"title":"Forbidden","description":"Synthetic note"}).status_code,403)
        self.assertEqual(self.client.post("/api/cases/1/evidence",headers=headers,json={"label":"Nope","content":"test"}).status_code,403)
        self.assertEqual(self.client.patch("/api/cases/1",headers=headers,json={"status":"closed"}).status_code,403)

    def test_csrf_and_cross_origin(self):
        headers=self.login()
        payload={"title":"Synthetic case","description":"No valid token"}
        self.assertEqual(self.client.post("/api/cases",json=payload).status_code,403)
        self.assertEqual(self.client.post("/api/cases",headers={"X-CSRF-Token":"wrong"},json=payload).status_code,403)
        self.assertEqual(self.client.post("/api/cases",headers={**headers,"Origin":"https://unrelated.example"},json=payload).status_code,403)

    def test_input_and_missing_case(self):
        headers=self.login()
        self.assertEqual(self.client.post("/api/cases",headers=headers,json={"title":"x","description":"short"}).status_code,422)
        self.assertEqual(self.client.get("/api/cases/999999").status_code,404)
        self.assertEqual(self.client.post("/api/cases/999999/evidence",headers=headers,json={"label":"demo","content":"test"}).status_code,404)

    def test_rate_limit(self):
        for _ in range(5):
            self.assertEqual(self.client.post("/api/auth/login",json={"username":"fakeuser","password":"bad-password"}).status_code,401)
        self.assertEqual(self.client.post("/api/auth/login",json={"username":"fakeuser","password":"bad-password"}).status_code,429)


if __name__ == "__main__":
    unittest.main()
