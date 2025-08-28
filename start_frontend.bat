@echo off
echo Starting ChatRoomAI Frontend...
echo.

cd frontend

echo Installing dependencies...
if exist node_modules (
    echo Dependencies already installed, skipping...
) else (
    npm install
)

echo.
echo Starting React development server...
echo Frontend will be available at: http://localhost:3000
echo.
echo Press Ctrl+C to stop the server
echo.

npm start

pause
