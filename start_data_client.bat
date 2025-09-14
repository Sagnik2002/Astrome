@echo off
echo Starting Data Client...

REM Check if virtual environment exists
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

REM Activate virtual environment
echo Activating virtual environment...
call ".venv\\Scripts\\activate.bat"

REM Install requirements
echo Installing requirements...
pip install -r requirements.txt

REM Start data client
echo Starting data client...
python data_client.py
pause