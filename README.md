# Django Starter Template

A small, working Django + Django REST Framework project. It runs and its tests
pass out of the box, so you can focus on the ticket instead of on setup.

## Getting started

You need Python 3.11 or newer.

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up the database (SQLite — no server to install)
python manage.py migrate

# 4. Run it
python manage.py runserver
```

The API is now at http://localhost:8000/api/

Check it's alive:

```bash
curl http://localhost:8000/api/health/
# {"status":"ok"}
```

## Running the tests

```bash
pytest
```

All tests should pass before you start, and they must still pass when you
submit. The same command runs in CI on every push.

## Linting

```bash
ruff check .          # report problems
ruff check . --fix    # fix what can be fixed automatically
```

## What's in here

```
.
├── config/                  Project settings and root URL routing
│   ├── settings.py          All settings, one file
│   ├── urls.py              Top-level routes; /api/ points at the core app
│   ├── wsgi.py / asgi.py    Server entrypoints (you rarely touch these)
├── core/                    The application
│   ├── models.py            Project and Task models and their behaviour
│   ├── serializers.py       Converts models to/from JSON, validates input
│   ├── views.py             Endpoint logic
│   ├── urls.py              Routes for the core app
│   ├── admin.py             Django admin registration
│   ├── migrations/          Database schema history
│   └── tests/               Test suite
│       ├── test_models.py   Model and domain-logic tests
│       └── test_api.py      Endpoint tests
├── .github/workflows/ci.yml CI: lint, migration check, tests
├── requirements.txt         Dependencies
├── pytest.ini               Test configuration
└── ruff.toml                Lint configuration
```

## The API

| Method | Path | What it does |
|---|---|---|
| GET | `/api/health/` | Liveness check |
| GET | `/api/tasks/` | List tasks (paginated, 20 per page) |
| POST | `/api/tasks/` | Create a task |
| GET | `/api/tasks/{id}/` | Get one task |
| PUT | `/api/tasks/{id}/` | Replace a task |
| PATCH | `/api/tasks/{id}/` | Update some fields of a task |
| DELETE | `/api/tasks/{id}/` | Delete a task |
| POST | `/api/tasks/{id}/done/` | Mark a task done |

A task can belong to a project: send `project` with the project's ID. The answer also
has `project_name`. There are no project endpoints yet. Create projects in the admin.

Query parameters on the list endpoint:

- `?status=TODO` — filter by status (`TODO`, `IN_PROGRESS`, `DONE`)
- `?search=text` — match against title and description

Example:

```bash
curl -X POST http://localhost:8000/api/tasks/ \
  -H "Content-Type: application/json" \
  -d '{"title": "My first task"}'
```

## Working on a ticket

1. Read the ticket's acceptance criteria and test checklist first.
2. Create a branch: `git checkout -b my-ticket`.
3. Write your code. Most tickets touch `core/models.py`, `core/serializers.py`,
   `core/views.py`, and `core/urls.py`.
4. Add tests in `core/tests/` for what you built.
5. If you changed a model, generate a migration:
   `python manage.py makemigrations`
6. Run `pytest` and `ruff check .` locally until both are clean.
7. Push and open a pull request. CI runs automatically — your reviewer sees the
   result, so make sure it's green.

## Notes

- The database is SQLite, stored in `db.sqlite3`. It's gitignored. Delete it and
  re-run `migrate` any time you want a clean slate.
- Endpoints are open by default. Users exist (Django's own user model), and each
  project has an `owner`, but no endpoint checks it. To call an endpoint as a user, send a
  username and password with `curl -u name:password`, or use
  `client.force_authenticate(user)` in tests.
- `SECRET_KEY` has an insecure development default so the project runs with no
  configuration. Copy `.env.example` to `.env` if you want to override settings.
- Create an admin login with `python manage.py createsuperuser`, then visit
  http://localhost:8000/admin/
