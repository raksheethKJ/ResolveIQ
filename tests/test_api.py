import os
import tempfile
from fastapi.testclient import TestClient
from app import database
from app.main import app

def test_ticket_lifecycle():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    old = database.DB_PATH
    database.DB_PATH = path
    try:
        database.init_db()
        with TestClient(app) as client:
            created = client.post("/tickets", json={
                "customer_name": "Asha Kumar", "customer_email": "asha@example.com",
                "subject": "Payment charged twice", "description": "I was charged twice and need a refund."
            })
            assert created.status_code == 201
            ticket_id = created.json()["ticket_id"]
            fetched = client.get(f"/tickets/{ticket_id}")
            assert fetched.status_code == 200
            assert fetched.json()["category"] == "Billing"
            updated = client.patch(f"/tickets/{ticket_id}", json={"status": "Resolved", "resolution_note": "Refund initiated"})
            assert updated.status_code == 200
            assert updated.json()["status"] == "Resolved"
            assert client.get("/analytics/summary").json()["total_tickets"] == 1
    finally:
        database.DB_PATH = old
        os.remove(path)
