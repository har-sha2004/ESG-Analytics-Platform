# Start Docker Compose and show output
Write-Host "Starting ESG Platform with Docker Compose..." -ForegroundColor Green
Write-Host "This may take 5-10 minutes on first run..." -ForegroundColor Yellow
Write-Host ""

docker-compose up --build
