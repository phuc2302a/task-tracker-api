from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    """Provide an isolated TestClient backed by a temporary SQLite database."""
    app = create_app(db_path=str(tmp_path / "test_tasks.db"))
    with TestClient(app) as test_client:
        yield test_client


def test_health_check(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_get_task(client: TestClient) -> None:
    create_resp = client.post(
        "/api/v1/tasks",
        json={
            "title": "Hoc FastAPI 30 phut",
            "description": "Hoan thanh CRUD + pytest",
            "is_daily_habit": True,
        },
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["title"] == "Hoc FastAPI 30 phut"
    assert created["status"] == "todo"
    assert created["is_daily_habit"] is True

    get_resp = client.get(f"/api/v1/tasks/{created['id']}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == created["id"]


def test_list_and_filter_by_status(client: TestClient) -> None:
    first = client.post("/api/v1/tasks", json={"title": "Task 1"}).json()
    second = client.post("/api/v1/tasks", json={"title": "Task 2"}).json()
    client.patch(f"/api/v1/tasks/{second['id']}", json={"status": "done"})

    all_resp = client.get("/api/v1/tasks")
    assert all_resp.status_code == 200
    all_body = all_resp.json()
    assert all_body["total"] == 2
    assert len(all_body["items"]) == 2

    done_resp = client.get("/api/v1/tasks", params={"task_status": "done"})
    assert done_resp.status_code == 200
    done_body = done_resp.json()
    assert done_body["total"] == 1
    assert len(done_body["items"]) == 1
    assert done_body["items"][0]["id"] == second["id"]

    todo_resp = client.get("/api/v1/tasks", params={"task_status": "todo"})
    assert todo_resp.status_code == 200
    todo_body = todo_resp.json()
    assert todo_body["total"] == 1
    assert [item["id"] for item in todo_body["items"]] == [first["id"]]


def test_list_tasks_pagination(client: TestClient) -> None:
    for idx in range(1, 6):
        client.post("/api/v1/tasks", json={"title": f"Task {idx}"})

    resp = client.get("/api/v1/tasks", params={"limit": 2, "offset": 1})
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 5
    assert body["limit"] == 2
    assert body["offset"] == 1
    assert [item["title"] for item in body["items"]] == ["Task 4", "Task 3"]


@pytest.mark.parametrize(
    "params",
    [
        {"limit": 0},
        {"limit": 101},
        {"offset": -1},
    ],
)
def test_list_tasks_rejects_invalid_pagination(
    client: TestClient,
    params: dict[str, int],
) -> None:
    resp = client.get("/api/v1/tasks", params=params)
    assert resp.status_code == 422


def test_update_and_delete_task(client: TestClient) -> None:
    created = client.post("/api/v1/tasks", json={"title": "Doc tai lieu REST"}).json()
    task_id = created["id"]

    patch_resp = client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"status": "in_progress", "title": "Doc tai lieu REST API"},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "in_progress"
    assert patch_resp.json()["title"] == "Doc tai lieu REST API"

    del_resp = client.delete(f"/api/v1/tasks/{task_id}")
    assert del_resp.status_code == 204

    missing_resp = client.get(f"/api/v1/tasks/{task_id}")
    assert missing_resp.status_code == 404


def test_create_task_rejects_empty_title(client: TestClient) -> None:
    resp = client.post("/api/v1/tasks", json={"title": ""})
    assert resp.status_code == 422
