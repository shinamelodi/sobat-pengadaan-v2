@echo off
cd /d "%~dp0"
echo Membuka website Sobat Pengadaan di http://localhost:4321 ...
start "" cmd /c "timeout /t 2 /nobreak >nul && start http://localhost:4321"
npm run preview
pause
