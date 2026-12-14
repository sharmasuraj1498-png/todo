import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from app.app import app, db, Task


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200


def test_add_task(client):
    response = client.post(
        "/add",
        data={"title": "Pytest Test Task"}
    )

    assert response.status_code == 302

    with app.app_context():
        task = Task.query.filter_by(
            title="Pytest Test Task"
        ).first()

        assert task is not None
        db.session.delete(task)
        db.session.commit()


def test_complete_task(client):
    with app.app_context():
        task = Task(title="Complete Test Task")
        db.session.add(task)
        db.session.commit()
        task_id = task.id

    client.get(f"/complete/{task_id}")

    with app.app_context():
        task = db.session.get(Task, task_id)
        assert task.completed is True

        db.session.delete(task)
        db.session.commit()


def test_delete_task(client):
    with app.app_context():
        task = Task(title="Delete Test Task")
        db.session.add(task)
        db.session.commit()
        task_id = task.id

    client.get(f"/delete/{task_id}")

    with app.app_context():
        assert db.session.get(Task, task_id) is None


def test_health_api(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "OK"
