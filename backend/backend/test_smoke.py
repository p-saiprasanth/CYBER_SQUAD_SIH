"""Local-only smoke tests of the synthetic Cyber Squad demo API.

Run from backend/backend: python -m unittest test_smoke.py -v
Tests use in-memory data and make no requests to external services.
"""
import unittest
from fastapi.testclient import TestClient
from main import app
from services.database import cases_db
from routes.evidence import evidences


class DemoAPITests(unittest.TestCase):
    def setUp(self):
        cases_db.clear()
        evidences.clear()
        self.client = TestClient(app)

    def tearDown(self):
        cases_db.clear()
        evidences.clear()
        self.client.close()

    def test_health(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("status", response.json())

    def test_config_diagnostic_does_not_expose_secret(self):
        response = self.client.get('/config-test')
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('secret', response.json())
        self.assertIsInstance(response.json().get('secret_configured'), bool)

    def test_case_lifecycle(self):
        case = {
            "title": "Synthetic test case",
            "description": "Fictional educational data only",
            "crime_type": "example",
            "created_at": "2026-12-27T00:00:00",
        }
        created = self.client.post("/cases", json=case)
        self.assertEqual(created.status_code, 200)
        case_id = created.json()["id"]
        self.assertEqual(self.client.get(f"/cases/{case_id}").status_code, 200)
        self.assertEqual(len(self.client.get("/cases").json()), 1)
        self.assertEqual(self.client.get("/cases/99999").status_code, 404)

    def test_evidence_record(self):
        response = self.client.post("/cases/1/evidence", json={"description": "Fictional demo item"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["case_id"], 1)
        self.assertEqual(len(self.client.get("/cases/1/evidence").json()), 1)

    def test_mock_graph_and_dashboard(self):
        response = self.client.get("/graph/1")
        self.assertEqual(response.status_code, 200)
        self.assertIn("nodes", response.json())
        self.assertIn("edges", response.json())
        self.assertEqual(self.client.get("/dashboard").status_code, 200)

    def test_invalid_case_rejected(self):
        response = self.client.post("/cases", json={"title": "x"})
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
