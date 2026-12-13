# Flask-RESTful To-Do List API

A RESTful API built with Python, Flask, Flask-RESTful, and SQLite (Flask-SQLAlchemy) supporting full CRUD operations via `GET`, `POST`, `PUT`, and `DELETE` endpoints.

## API Endpoints
- `GET /api/tasks` — Retrieve a JSON list of all tasks
- `POST /api/tasks` — Create a new task with JSON `{"title": "Buy groceries", "completed": false}`
- `GET /api/tasks/<id>` — Retrieve a single task by ID
- `PUT /api/tasks/<id>` — Update an existing task's `title` and/or `completed` status
- `DELETE /api/tasks/<id>` — Delete a task by ID

## How to Run Locally
1. Install dependencies: `pip install -r requirements.txt`
2. Start the server: `python app.py`
3. Access the API at `http://localhost:5000/api/tasks`
