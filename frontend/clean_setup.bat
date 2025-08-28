@echo off
echo Cleaning and setting up ChatRoomAI Frontend...
echo.

echo Removing old node_modules and package-lock.json...
if exist node_modules rmdir /s /q node_modules
if exist package-lock.json del package-lock.json

echo.
echo Installing dependencies fresh...
npm install

echo.
echo Frontend setup complete!
echo Run 'npm start' to start the development server
pause

