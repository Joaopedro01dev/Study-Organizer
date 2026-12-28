# Study Organizer

A REST API written in Python with Flask to organize studies by subject and keep track of tasks, deadlines and progress.

The response messages are in Portuguese.

## Features

- Login with JWT authentication
- Create, list, update and delete subjects
- Create, list, update and delete study tasks with due dates
- Automatic progress for each subject: total tasks, completed tasks, percentage and next due date
- Task filters by subject and status
- Private data: each user can only access their own subjects and tasks
- Interactive documentation generated from the code

## Built with

- [Flask](https://flask.palletsprojects.com/)
- [Flask-JWT-Extended](https://flask-jwt-extended.readthedocs.io/) for authentication
- [SQLAlchemy](https://www.sqlalchemy.org/) and [Flask-Migrate](https://flask-migrate.readthedocs.io/) for the database (SQLite)
- [Pydantic](https://docs.pydantic.dev/) for data validation
- [SpecTree](https://github.com/0b01001001/spectree) for the documentation

## Getting started

You need **Python 3.10** or later.

### 1. Clone the repository

```bash
git clone https://github.com/Joaopedro01dev/Study-Organizer.git
cd Study-Organizer
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows (PowerShell)
venv\Scripts\Activate.ps1

# macOS and Linux
source venv/bin/activate
```

### 3. Install the dependencies

```bash
pip install -r requirements.txt
```

### 4. Set the environment variables

Copy `.env.example` to a new file called `.env` and change the values:

| Variable | Description |
|---|---|
| `SECRET_KEY` | Secret key used by Flask |
| `JWT_SECRET_KEY` | Key used to sign the access tokens. Required to log in |
| `ADMIN_EMAIL` | Email of the first user |
| `ADMIN_PASSWORD` | Password of the first user |

To generate a random key, run:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 5. Create the database and the first user

```bash
flask --app main db upgrade
python populate_database.py
```

The API has no sign-up route, so users are created with this script. Running it again with the same email updates the password.

### 6. Start the server

```bash
python main.py
```

The API runs at `http://localhost:5000`.

## Documentation

With the server running, open one of these pages:

- `http://localhost:5000/docs/swagger/` to read about the endpoints and try them in the browser
- `http://localhost:5000/docs/redoc/` for a reading version

To use the protected endpoints in Swagger, log in, click **Authorize** and type `Bearer` followed by a space and your token.

## Authentication

Send your email and password to `POST /auth/login`:

```json
{
  "email": "admin@example.com",
  "password": "your-password"
}
```

The response contains an `access_token`. Send it in the header of all other requests:

```text
Authorization: Bearer <access_token>
```

The token expires after 15 minutes. After that, log in again.

## Endpoints

| Method | Route | Description |
|---|---|---|
| `POST` | `/auth/login` | Log in and get a token |
| `GET` | `/users/me` | Get the logged-in user |
| `GET` | `/subjects/` | List your subjects with their progress |
| `POST` | `/subjects/` | Create a subject |
| `GET` | `/subjects/<id>` | Get one subject |
| `PUT` | `/subjects/<id>` | Update a subject |
| `DELETE` | `/subjects/<id>` | Delete a subject and all its tasks |
| `GET` | `/tasks/` | List your tasks, sorted by due date |
| `POST` | `/tasks/` | Create a task |
| `GET` | `/tasks/<id>` | Get one task |
| `PUT` | `/tasks/<id>` | Update a task or mark it as completed |
| `DELETE` | `/tasks/<id>` | Delete a task |

`PUT` requests only change the fields that are sent.

### Filters

`GET /tasks/` accepts one or both filters:

```text
/tasks/?subject_id=1&completed=false
```

### Fields

**Subject**

| Field | Type | Notes |
|---|---|---|
| `name` | string | Required, up to 128 characters |
| `description` | string | Optional |

**Task**

| Field | Type | Notes |
|---|---|---|
| `title` | string | Required, up to 128 characters |
| `description` | string | Optional |
| `due_date` | datetime | Required, such as `2027-01-10T18:00:00`; converted to UTC if it includes a time zone |
| `subject_id` | integer | Required when creating; cannot be changed later |
| `completed` | boolean | Only when updating |

### Example

Create a task with `POST /tasks/`:

```json
{
  "title": "Solve the exercise list",
  "description": "Chapters 3 and 4",
  "due_date": "2027-01-10T18:00:00",
  "subject_id": 1
}
```

Then `GET /subjects/1` returns the subject with its updated progress:

```json
{
  "id": 1,
  "name": "Math",
  "description": null,
  "total_tasks": 1,
  "completed_tasks": 0,
  "progress_percentage": 0.0,
  "next_due_date": "2027-01-10T18:00:00"
}
```

### Status codes

| Code | Meaning |
|---|---|
| `200` | Success |
| `201` | Created |
| `401` | Wrong login, or missing or expired token |
| `403` | The subject belongs to another user |
| `404` | Not found |
| `422` | Invalid data or malformed token |

## Database

The data is stored in `app.db`. A user has many subjects, and a subject has many tasks:

```mermaid
erDiagram
    user ||--o{ subject : has
    subject ||--o{ study_task : has
    user {
        int id
        string email
        string password_hash
        datetime created_at
    }
    subject {
        int id
        string name
        text description
        int user_id
    }
    study_task {
        int id
        string title
        text description
        datetime due_date
        boolean completed
        datetime completed_at
        int subject_id
    }
```

Passwords are stored as hashes, never as plain text.

After changing the models, create and apply a new migration:

```bash
flask --app main db migrate -m "describe your change"
flask --app main db upgrade
```

## Project structure

```text
Study-Organizer/
├── controllers/           # API routes
├── migrations/            # Database migrations
├── models/                # Database tables and request/response formats
├── utils/                 # Shared response classes
├── .env.example           # Example of environment variables
├── config.py              # App settings
├── factory.py             # Creates and configures the app
├── main.py                # Starts the server
├── populate_database.py   # Creates or updates the first user
├── requirements.txt
├── LICENSE
└── README.md
```

## License

Released under the MIT License. See [LICENSE](LICENSE) for details.
