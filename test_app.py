import os
import tempfile
import unittest
from fastapi.testclient import TestClient

temp = tempfile.TemporaryDirectory()
os.environ["INVENTORY_DB"] = temp.name + "/test.db"
from app import app
client = TestClient(app)


class Inventory(unittest.TestCase):
    def test_lifecycle(self):
        data = {"name": "Sample", "ip": "192.0.2.11"}
        created = client.post("/api/devices", json=data)
        self.assertEqual(created.status_code, 201)
        self.assertEqual(client.post("/api/devices", json=data).status_code, 409)
        key = created.json()["id"]
        self.assertEqual(client.post(f"/api/devices/{key}/toggle").status_code, 200)
        result = client.get("/api/inventory").json()
        self.assertEqual(result["events"][0]["online"], 0)
        self.assertEqual(result["devices"][-1]["name"], "Sample")

    def test_invalid(self):
        for ip in ("127.0.0.1", "192.0.2.255", "abc"):
            self.assertEqual(client.post("/api/devices", json={"name":"x","ip":ip}).status_code, 422)
        self.assertEqual(client.post("/api/devices/999/toggle").status_code, 404)
