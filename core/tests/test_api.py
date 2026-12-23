import pytest
from rest_framework.test import APIClient

from core.models import Project, Task


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def project(django_user_model):
    owner = django_user_model.objects.create_user("ada", password="test-pass")
    return Project.objects.create(name="House", owner=owner)


@pytest.mark.django_db
class TestHealthEndpoint:
    def test_health_returns_ok(self, client):
        response = client.get("/api/health/")

        assert response.status_code == 200
        assert response.data["status"] == "ok"


@pytest.mark.django_db
class TestTaskEndpoints:
    def test_list_is_empty_initially(self, client):
        response = client.get("/api/tasks/")

        assert response.status_code == 200
        assert response.data["count"] == 0

    def test_create_task(self, client):
        response = client.post("/api/tasks/", {"title": "Build the thing"})

        assert response.status_code == 201
        assert response.data["title"] == "Build the thing"
        assert response.data["status"] == "TODO"
        assert Task.objects.count() == 1

    def test_create_rejects_blank_title(self, client):
        response = client.post("/api/tasks/", {"title": "   "})

        assert response.status_code == 400
        assert "title" in response.data
        assert Task.objects.count() == 0

    def test_retrieve_task(self, client):
        task = Task.objects.create(title="Read the docs")

        response = client.get(f"/api/tasks/{task.id}/")

        assert response.status_code == 200
        assert response.data["id"] == task.id

    def test_update_task(self, client):
        task = Task.objects.create(title="Old title")

        response = client.patch(
            f"/api/tasks/{task.id}/", {"title": "New title"}
        )

        assert response.status_code == 200
        task.refresh_from_db()
        assert task.title == "New title"

    def test_delete_task(self, client):
        task = Task.objects.create(title="Temporary")

        response = client.delete(f"/api/tasks/{task.id}/")

        assert response.status_code == 204
        assert Task.objects.count() == 0

    def test_task_shows_its_project(self, client, project):
        created = client.post("/api/tasks/", {"title": "Paint", "project": project.id})
        without = client.post("/api/tasks/", {"title": "Alone"})

        assert created.status_code == 201
        assert created.data["project"] == project.id
        assert created.data["project_name"] == "House"
        assert without.data["project"] is None
        assert without.data["project_name"] is None

    def test_create_rejects_unknown_project(self, client):
        response = client.post("/api/tasks/", {"title": "Paint", "project": 99999})

        assert response.status_code == 400
        assert "project" in response.data

    def test_mark_done_action(self, client):
        task = Task.objects.create(title="Almost there")

        response = client.post(f"/api/tasks/{task.id}/done/")

        assert response.status_code == 200
        assert response.data["status"] == "DONE"
        assert response.data["is_done"] is True

    def test_filter_by_status(self, client):
        Task.objects.create(title="Pending one")
        done = Task.objects.create(title="Finished one")
        done.mark_done()

        response = client.get("/api/tasks/?status=DONE")

        assert response.status_code == 200
        assert response.data["count"] == 1
        assert response.data["results"][0]["title"] == "Finished one"

    def test_search_matches_title_and_description(self, client):
        Task.objects.create(title="Database migration")
        Task.objects.create(title="Unrelated", description="touches database")
        Task.objects.create(title="Nothing relevant")

        response = client.get("/api/tasks/?search=database")

        assert response.status_code == 200
        assert response.data["count"] == 2

    def test_404_for_missing_task(self, client):
        response = client.get("/api/tasks/99999/")

        assert response.status_code == 404
