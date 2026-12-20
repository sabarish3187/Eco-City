# Run each service in a separate terminal for easier logs.
Write-Host "Terminal 1: cd ai-service; .\.venv\Scripts\Activate.ps1; uvicorn app.main:app --reload --port 8001"
Write-Host "Terminal 2: cd backend; mvn spring-boot:run"
Write-Host "Terminal 3: cd frontend; npm install; npm run dev"
