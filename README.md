# Online Student Feedback Collection System
DevOps Mini Project – 5th Sem, SNPSU (Project #15)

Students register, log in and rate their courses (teaching, content, interaction, overall + comments).
Admins manage courses, view average ratings and comments, and export a CSV report.

**Tech stack:** HTML, CSS, JavaScript, Python Flask, MySQL (SQLite fallback for quick local runs),
Git/GitHub, GitHub Actions, Docker, Render.

## Default admin login
`admin@college.edu` / `admin123` (change with `ADMIN_EMAIL` / `ADMIN_PASSWORD` env vars)

## Project structure
```
app.py               Flask app (routes, models, seeding)
templates/ static/   HTML, CSS, JavaScript
tests/               pytest unit tests
schema.sql           Reference MySQL schema
Dockerfile           Container image
docker-compose.yml   Flask + MySQL together
.github/workflows/   GitHub Actions CI/CD
render.yaml          Render deployment blueprint
```

## 1. Run in VS Code (quickest, no MySQL needed)
1. Install **Python 3.10+** and **VS Code** (with the *Python* extension).
2. `File > Open Folder…` and choose this folder.
3. Open the terminal (`Ctrl + ~`) and run:

   **Windows (PowerShell)**
   ```
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python app.py
   ```
   **Mac/Linux**
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   python app.py
   ```
   (If PowerShell blocks activation: `Set-ExecutionPolicy -Scope Process Bypass`.)
4. Open http://localhost:5000. Without `DATABASE_URL` it uses a local SQLite file.
5. Press `F5` in VS Code to run/debug using the included launch config.

## 2. Run with Docker + MySQL (the full DevOps setup)
1. Install **Docker Desktop** and start it.
2. In the VS Code terminal:
   ```
   docker compose up --build
   ```
3. Open http://localhost:5000. Stop with `Ctrl+C`, then `docker compose down`
   (add `-v` to also delete the MySQL data).

To run only the image: `docker build -t student-feedback .` then
`docker run -p 5000:5000 student-feedback`.

## 3. Run the tests
```
pytest -v
```

## 4. Version control (GitHub)
```
git init
git add .
git commit -m "Initial commit: student feedback system"
git branch -M main
git remote add origin https://github.com/<your-username>/student-feedback-system.git
git push -u origin main
```
Each team member should work on a feature branch (`git checkout -b feature/admin-dashboard`),
push it, and open a Pull Request – this shows collaboration in your commit history.

## 5. CI/CD with GitHub Actions
`.github/workflows/ci.yml` runs on every push/PR to `main`:
1. **test** – installs dependencies and runs `pytest`
2. **docker** – builds the Docker image and smoke-tests `/health`

View results in the repo's **Actions** tab.

## 6. Deploy on Render (free)
1. Push the code to GitHub.
2. On https://render.com: **New > Blueprint** (or **New > Web Service**), connect the repo.
   Render detects `render.yaml` / the `Dockerfile`.
3. Set `ADMIN_PASSWORD`. Optionally set `DATABASE_URL` to an external MySQL
   (`mysql+pymysql://user:pass@host:3306/db`); if unset, SQLite is used (data may reset on redeploy).
4. Your live URL will look like `https://student-feedback-system.onrender.com`.

## Requirement checklist (from the project document)
| Requirement | Where it is covered |
|---|---|
| Working application with main features | Register/login, course feedback form, admin dashboard, results, CSV export |
| Source Code Management (Git & GitHub) | Section 4, `.gitignore` |
| Python Flask / HTML / CSS / JavaScript | `app.py`, `templates/`, `static/` |
| MySQL database | `docker-compose.yml`, `schema.sql`, `DATABASE_URL` |
| CI/CD (GitHub Actions) | `.github/workflows/ci.yml` |
| Docker containerization | `Dockerfile`, `docker-compose.yml` |
| Deployment with working URL (Render) | `render.yaml`, Section 6 |
| Documentation (GitHub README) | This file |

## Suggested team split (5 students)
1. Authentication (register/login/logout)  2. Student feedback form + JS
3. Admin dashboard, results, CSV export  4. Database design + tests
5. DevOps: GitHub repo, Actions, Docker, Render deployment, README

## Demo script
1. Show the GitHub repo, commits and branches.  2. Show the green Actions run.
3. `docker compose up --build` and open the app.  4. Register a student, submit feedback.
5. Log in as admin, show results and CSV.  6. Show the live Render URL.
