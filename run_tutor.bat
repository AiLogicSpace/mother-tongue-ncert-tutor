@echo off
REM ---- Mother-Tongue NCERT Tutor: double-click to start (Windows) ----
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo First run: creating a private Python environment and installing packages...
    echo This needs internet ONCE. After that the tutor works offline.
    python -m venv .venv || (echo Python not found. Install Python 3.10+ from python.org and tick "Add to PATH". & pause & exit /b 1)
    ".venv\Scripts\python.exe" -m pip install --upgrade pip
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt || (echo Package install failed. Check internet and try again. & pause & exit /b 1)
)
echo Starting the tutor... your browser will open at http://localhost:8501
start "" cmd /c "timeout /t 6 >nul & start http://localhost:8501"
".venv\Scripts\python.exe" -m streamlit run app.py
pause
