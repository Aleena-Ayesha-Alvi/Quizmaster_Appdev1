# QuizMaster: Full-Stack Quiz Management App

A multi-user quiz platform built for the Modern Application Development I course at IIT Madras, using **Flask, SQLAlchemy, Jinja2 and Bootstrap**.

**Live demo:** _LIVE_URL_

| Role | Username | Password |
|---|---|---|
| Admin | admin@demo.com | Admin@123 |
| Student | student@demo.com | Student@123 |

> Changes made on the live demo are temporary. It runs on a serverless host, and the database resets when the instance restarts.

## Features

- **Two roles:** an admin and users (students).
- **Admin:**
  - full CRUD for subjects, chapters, quizzes and multiple-choice questions
  - search
  - a summary dashboard with charts generated in Matplotlib
- **Users:**
  - browse and take timed quizzes, with instant scoring
  - a score history
  - a personal performance summary
- **Security:**
  - session-based login
  - role-based access control enforced centrally in a `before_request` hook, so users can only open their own pages and only admins reach admin routes
  - passwords stored as salted hashes (Werkzeug scrypt)
  - debug mode off by default

## Tech stack

Flask · Flask-SQLAlchemy · SQLite (local and demo) / PostgreSQL (via `SQLALCHEMY_DATABASE_URI`) · Jinja2 · Bootstrap 5 · Matplotlib

## Run locally

```bash
pip install -r requirements.txt
python app.py                     # uses instance/demo_database.sqlite3
python scripts/build_demo_db.py   # rebuild the demo database with fresh demo content
```

Set `SQLALCHEMY_DATABASE_URI` to use PostgreSQL. Set `FLASK_SECRET_KEY` for stable sessions.
