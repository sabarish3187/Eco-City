# EcoQuestra — local full-stack starter

A runnable student-project MVP scaffold for Chennai civic pollution reporting.

## Stack
- Frontend: React + TypeScript + Vite + Leaflet
- Backend: Java 21 + Spring Boot 3.4 + Spring Security + JPA + H2
- AI service: Python + FastAPI + Pillow
- Local image storage; H2 file database; PostgreSQL-ready configuration

## Important implementation status
This ZIP is a working **starter MVP**, not a production municipal system.
- Implemented: citizen/authority/team login roles, report submission, report listing/map feed, local image storage, priority scoring, task assignment/status workflow, AI-service HTTP integration with a transparent fallback, H2 persistence.
- AI service currently performs image validation and image-quality/visual-statistics checks. It does **not** identify garbage categories or provide a trained severity prediction. It returns `REVIEW_REQUIRED`; replace its analyzer with a validated vision model before making those claims.
- Face and number-plate blurring is not implemented. Do not use sensitive real-world photos until privacy processing is added.
- Demo authority/team accounts are seeded on first backend startup. Change/remove them before deployment.
- JWT is used for local demonstration. Configure a strong secret and HTTPS before any public deployment.
- The frontend is deliberately compact and functional; merge its API/service patterns into your team's existing design if you already have one.

## Requirements
Install Java 21, Maven 3.9+, Node.js 20+, Python 3.11+, and Git.
No Docker or AWS account is required. The project uses ordinary Windows ARM64-compatible runtimes.

## Run on Windows PowerShell

### 1. AI service
```powershell
cd ai-service
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```
AI health: http://127.0.0.1:8001/health
AI docs: http://127.0.0.1:8001/docs

### 2. Backend (new terminal)
```powershell
cd backend
Copy-Item .env.example .env
mvn spring-boot:run
```
Backend: http://localhost:8080
Swagger/OpenAPI: http://localhost:8080/swagger-ui/index.html
H2 console: http://localhost:8080/h2-console
JDBC URL: `jdbc:h2:file:./data/ecoquestra`; username `sa`; password blank.

### 3. Frontend (new terminal)
```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```
Open http://localhost:5173

## Demo accounts
Seeded on first backend start:
- Citizen: `citizen@ecoquestra.local` / `Citizen@123`
- Authority: `authority@ecoquestra.local` / `Authority@123`
- Cleanup team: `team@ecoquestra.local` / `Team@123`

Change these immediately for any shared demo. Registration creates a CITIZEN account only.

## API overview
- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/reports` (multipart: `description`, `latitude`, `longitude`, `image`)
- `GET /api/reports`
- `GET /api/reports/my-reports`
- `GET /api/reports/map`
- `GET /api/reports/{id}`
- `GET /api/authority/dashboard`
- `POST /api/authority/tasks` (JSON: `reportId`, `teamEmail`)
- `PATCH /api/tasks/{id}/status` (JSON: `status`)
- `GET /api/ai/analyze?reportId={id}`

## Notes
- Browser camera and geolocation require localhost or HTTPS and user permission.
- Map tiles require internet access and visible OpenStreetMap attribution.
- Images are stored under `backend/uploads/`; do not commit user photos.
- The frontend currently provides manual file selection as a fallback. Camera capture can be added using `getUserMedia`; a file input with `capture` is not a guarantee of live-only camera use.
- Do not expose arbitrary URL fetching from the backend. This starter does not fetch user-submitted URLs.
- Priority formula: severity 40%, independent nearby reports 25%, age 20%, recurrence 15%. Severity is a conservative default pending validated model/human review.
