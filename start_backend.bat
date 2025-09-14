@echo off
echo Starting Hogwarts Leaderboard Backend...
cd backend

REM Check if virtual environment exists in parent directory
if not exist "..\\.venv" (
    echo Creating virtual environment...
    cd ..
    python -m venv .venv
    cd backend
)

REM Activate virtual environment
echo Activating virtual environment...
call "..\\.venv\\Scripts\\activate.bat"

REM Install requirements
echo Installing requirements...
pip install -r requirements.txt

REM Start the server
echo Starting backend server...
python run.py
pause