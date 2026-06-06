# Pixora

Two-layer application for automated and on-demand AI video generation.

## Stack

- Backend: Django REST Framework
- Database: SQLite locally by default, PostgreSQL in Docker
- Worker: Celery + Redis
- UI: Angular responsive web app for desktop, tablet, and mobile
- Video API: OpenAI video generation endpoint, configured with `OPENAI_API_KEY`

## Local Debug

Backend:

```powershell
cd C:\Personal\projects\daily-motivational-reels\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8000
```

Frontend:

```powershell
cd C:\Personal\projects\daily-motivational-reels\frontend
npm install
npm start
```

Open `http://localhost:4200`.

## IDE Debugging

VS Code launch profiles are included in `.vscode/launch.json`.

- `Pixora Backend (Django)`: starts Django under the Python debugger on `http://localhost:8000`.
- `Pixora Frontend (Angular)`: starts Angular on `http://localhost:4201` and opens Edge with source maps.
- `Pixora Frontend (Chrome)`: same frontend debugger using Chrome.
- `Pixora Full Stack`: starts backend and frontend debugging together.

The frontend debug server uses port `4201` so it can run even when another Angular app is already using `4200`.

## Docker

```powershell
cd C:\Personal\projects\daily-motivational-reels
Copy-Item .env.example .env
docker compose up --build
```

Open `http://localhost:8080`. The API is available at `http://localhost:8000/api/`.

## REST API

- `GET /api/health/`
- `GET /api/video-jobs/`
- `POST /api/video-jobs/`
- `GET /api/video-jobs/{id}/`
- `POST /api/video-jobs/{id}/run_now/`

## API Docs

- Swagger UI: `http://localhost:8000/api/docs/`
- OpenAPI schema: `http://localhost:8000/api/schema/`
- ReDoc: `http://localhost:8000/api/redoc/`

## Next Production Items

- Add authentication and role-based access.
- Add Celery Beat for daily scheduled creation.
- Add OpenAI usage/cost tracking per job.
- Add mobile app shell if native mobile install is required beyond responsive web.
