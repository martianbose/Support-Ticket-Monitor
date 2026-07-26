from fastapi.testclient import TestClient

from support_monitor.api import app, repository
from support_monitor.database import TicketRepository


def client_for(tmp_path):
    store = TicketRepository(tmp_path / "api.db")
    store.initialize()
    app.dependency_overrides[repository] = lambda: store
    return TestClient(app)


def test_create_and_resolve_ticket(tmp_path):
    with client_for(tmp_path) as client:
        response = client.post("/tickets", json={
            "customer": "Alicia Morgan", "email": "alicia@example.com",
            "subject": "Cannot access my account", "category": "Account",
            "priority": "high", "assignee": "Maya Chen",
        })
        assert response.status_code == 201
        ticket_id = response.json()["ticket_id"]
        assert client.patch(f"/tickets/{ticket_id}", json={"status": "resolved", "assignee": "Maya Chen"}).status_code == 200
        summary = client.get("/summary").json()
        assert summary["resolved_tickets"] == 1
        assert summary["open_tickets"] == 0


def test_dashboard_health_and_export(tmp_path):
    with client_for(tmp_path) as client:
        assert client.get("/").status_code == 200
        assert client.get("/health").json() == {"status": "ok"}
        assert client.get("/tickets/export.csv").status_code == 200


def test_rejects_invalid_priority(tmp_path):
    with client_for(tmp_path) as client:
        response = client.post("/tickets", json={
            "customer": "Customer", "email": "c@example.com", "subject": "Need help",
            "category": "General", "priority": "urgent", "assignee": "Unassigned",
        })
        assert response.status_code == 422
