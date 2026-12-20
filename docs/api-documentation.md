# API quick reference

Base URL: `http://localhost:8080`

## Auth
`POST /api/auth/register` JSON `{ "name":"...", "email":"...", "password":"..." }`
`POST /api/auth/login` JSON `{ "email":"...", "password":"..." }`
`GET /api/auth/me` Bearer JWT

## Reports
`POST /api/reports` multipart fields: `description`, `latitude`, `longitude`, `image`
`GET /api/reports` authenticated
`GET /api/reports/my-reports` authenticated
`GET /api/reports/map` authenticated
`GET /api/reports/{id}` authenticated

## Authority
`GET /api/authority/dashboard`
`GET /api/authority/alerts`
`POST /api/authority/tasks` JSON `{ "reportId": 1, "teamEmail":"team@ecoquestra.local" }`

## Cleanup task
`PATCH /api/tasks/{id}/status` JSON `{ "status":"IN_PROGRESS" }`
Supported values: `ASSIGNED`, `IN_PROGRESS`, `AWAITING_VERIFICATION`.

## AI
`GET /api/ai/analyze?reportId=1` (calls the local AI service; response is review-required, not a model prediction).
