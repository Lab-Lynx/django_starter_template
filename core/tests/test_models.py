import pytest

from core.models import Project, Task


@pytest.mark.django_db
class TestTaskModel:
    def test_new_task_defaults_to_todo(self):
        task = Task.objects.create(title="Write the README")

        assert task.status == Task.Status.TODO
        assert task.is_done is False

    def test_mark_done_sets_status(self):
        task = Task.objects.create(title="Fix the bug")

        task.mark_done()
        task.refresh_from_db()

        assert task.status == Task.Status.DONE
        assert task.is_done is True

    def test_str_returns_title(self):
        task = Task.objects.create(title="Ship it")

        assert str(task) == "Ship it"

    def test_tasks_are_ordered_newest_first(self):
        first = Task.objects.create(title="First")
        second = Task.objects.create(title="Second")

        titles = list(Task.objects.values_list("title", flat=True))

        assert titles == [second.title, first.title]


@pytest.mark.django_db
class TestProjectModel:
    def test_project_belongs_to_a_user_and_has_tasks(self, django_user_model):
        owner = django_user_model.objects.create_user("ada", password="test-pass")
        project = Project.objects.create(name="House", owner=owner)
        task = Task.objects.create(title="Paint", project=project)

        assert str(project) == "House"
        assert list(owner.projects.all()) == [project]
        assert list(project.tasks.all()) == [task]
