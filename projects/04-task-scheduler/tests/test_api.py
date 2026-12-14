from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from task_scheduler.api import create_app

RELEASE = {
    "tasks": [
        {"task_id": "build", "priority": 2},
        {"task_id": "lint", "priority": 1},
        {"task_id": "test", "priority": 1, "depends_on": ["build"]},
        {"task_id": "deploy", "priority": 1, "depends_on": ["test", "lint"]},
    ]
}


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    return TestClient(create_app(tmp_path / "tasks.db"))


def test_create_plan_returns_order(client: TestClient) -> None:
    response = client.post("/plan", json=RELEASE)
    assert response.status_code == 201
    assert response.json() == {"order": ["lint", "build", "test", "deploy"]}


def test_second_plan_is_a_conflict(client: TestClient) -> None:
    client.post("/plan", json=RELEASE)
    response = client.post("/plan", json=RELEASE)
    assert response.status_code == 409
    assert response.json() == {"detail": "a plan already exists"}


def test_cycle_is_rejected(client: TestClient) -> None:
    plan = {
        "tasks": [
            {"task_id": "a", "priority": 1, "depends_on": ["b"]},
            {"task_id": "b", "priority": 1, "depends_on": ["a"]},
        ]
    }
    response = client.post("/plan", json=plan)
    assert response.status_code == 422
    assert response.json() == {"detail": "plan has a cycle"}


@pytest.mark.parametrize(
    "bad_task",
    [
        {"task_id": "", "priority": 1},  # empty ID
        {"task_id": "build", "priority": 0},  # priority below 1
        {"task_id": "build", "priority": "high"},  # not a number
        {"priority": 1},  # ID missing
    ],
)
def test_badly_shaped_task_is_rejected(client: TestClient, bad_task: object) -> None:
    response = client.post("/plan", json={"tasks": [bad_task]})
    assert response.status_code == 422


def test_full_release(client: TestClient) -> None:
    client.post("/plan", json=RELEASE)
    claimed = []
    while (task_id := client.post("/claim").json()["task_id"]) is not None:
        claimed.append(task_id)
        assert client.post(f"/tasks/{task_id}/complete").status_code == 200
    assert claimed == ["lint", "build", "test", "deploy"]
    assert set(client.get("/plan").json()["tasks"].values()) == {"done"}


def test_claim_when_nothing_is_ready(client: TestClient) -> None:
    assert client.post("/claim").json() == {"task_id": None}


def test_completing_unclaimed_task_is_a_conflict(client: TestClient) -> None:
    client.post("/plan", json=RELEASE)
    response = client.post("/tasks/build/complete")
    assert response.status_code == 409
    assert response.json() == {"detail": "task is not claimed: build"}
