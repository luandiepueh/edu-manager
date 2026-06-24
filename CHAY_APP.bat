@echo off
chcp 65001 > nul
echo.
echo  EduManager - Production Server (Waitress)
echo  Truy cap: http://localhost:5022
echo  Dung Ctrl+C de dung server
echo.
"g:\My Drive\Personal\Project Edu\venv\Scripts\python.exe" "g:\My Drive\Personal\Project Edu\wsgi.py"
pause
