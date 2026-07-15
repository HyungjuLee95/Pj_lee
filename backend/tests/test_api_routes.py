import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as value:
        yield value


def test_health_and_monitoring_routes(client: TestClient) -> None:
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    summary = client.get("/api/monitor/summary")
    assert summary.status_code == 200
    assert summary.json()["data"]["channels"]["total"] > 0


def test_login_and_authenticated_profile(client: TestClient) -> None:
    login = client.post(
        "/api/auth/login",
        data={"username": "admin", "password": "0000"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    profile = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert profile.status_code == 200
    assert profile.json()["role"] == "ADMIN"


def test_hrd_search_excel_and_workspace_routes(client: TestClient) -> None:
    params = [
        ("sid", "PMP"),
        ("company_codes", "1000"),
        ("company_codes", "2000"),
        ("company_codes", "3000"),
        ("table_names", "MDM_IF_FA"),
    ]
    hrd = client.get("/api/sap-po/hrd-interfaces", params=params)
    assert hrd.status_code == 200
    assert hrd.json()["success"] is True
    assert hrd.json()["data"]

    excel = client.get("/api/sap-po/hrd-interfaces/excel", params=params)
    assert excel.status_code == 200
    assert excel.headers["content-type"].startswith(
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    assert excel.content.startswith(b"PK")

    workspace = client.put(
        "/api/workspaces/1842/event",
        json={"transfer_date": "2026-07-15T20:44:00"},
    )
    assert workspace.status_code == 200
    assert workspace.json()["id"] == 1842
