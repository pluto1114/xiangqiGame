@echo off
echo Checking and installing dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Failed to install dependencies. Please check if Python and pip are installed correctly.
    pause
    exit /b
)

echo Starting Chinese Chess (Xiangqi)...
python main.py
if %errorlevel% neq 0 (
    echo.
    echo An error occurred.
    echo Please check the error message above.
    pause
)
