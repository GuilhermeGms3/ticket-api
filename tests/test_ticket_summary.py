import sys
import uuid
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.main import app


client = TestClient(app)


def auth_header() -> dict[str, str]:
    username = f"user_{uuid.uuid4().hex[:8]}"
    password = "StrongPass123!"

    register_payload = {
        "username": username,
        "full_name": "Test User",
        "password": password,
    }
    reg = client.post("/auth/register", json=register_payload)
    assert reg.status_code == 201

    token_resp = client.post(
        "/auth/token",
        data={"username": username, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert token_resp.status_code == 200
    token = token_resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_ticket_summary_endpoint() -> None:
    headers = auth_header()

    t1 = {"title": "cpu alert", "description": "cpu high", "priority": "high"}
    t2 = {"title": "disk alert", "description": "disk warning", "priority": "medium"}

    r1 = client.post("/tickets", json=t1, headers=headers)
    r2 = client.post("/tickets", json=t2, headers=headers)
    assert r1.status_code == 201
    assert r2.status_code == 201

    # Mark one ticket as closed to validate status aggregation.
    ticket_id = r2.json()["id"]
    upd = client.patch(f"/tickets/{ticket_id}", json={"status": "closed"}, headers=headers)
    assert upd.status_code == 200

    summary = client.get("/tickets/summary", headers=headers)
    assert summary.status_code == 200
    data = summary.json()

    assert data["total"] >= 2
    assert data["by_status"]["open"] >= 1
    assert data["by_status"]["closed"] >= 1
    assert data["by_priority"]["high"] >= 1
