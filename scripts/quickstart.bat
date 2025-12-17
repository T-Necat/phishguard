@echo off
setlocal enabledelayedexpansion
REM PhishGuard Quick Start Script for Windows
REM This script sets up and launches the PhishGuard application

echo =================================
echo PhishGuard Quick Start Script
echo =================================
echo.

REM Step 1: Check Conda environment
echo Step 1: Checking Conda environment...
where conda >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Conda not found. Please install Miniconda or Anaconda first.
    pause
    exit /b 1
)
echo [OK] Conda found

REM Activate base environment
call conda activate base
if %errorlevel% neq 0 (
    echo [ERROR] Failed to activate conda base environment
    pause
    exit /b 1
)
echo [OK] Conda base environment active
echo.

REM Step 2: Install dependencies
echo Step 2: Installing Python dependencies...
if not exist requirements.txt (
    echo [ERROR] requirements.txt not found
    pause
    exit /b 1
)

pip install -q -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo [OK] Dependencies installed
echo.

REM Step 2.5: Check .env file
echo Step 2.5: Checking configuration...
if not exist .env (
    if exist env.example (
        echo [WARNING] .env file not found
        set /p "create_env=Would you like to create it from env.example? (y/n): "
        if /i "!create_env!"=="y" (
            copy env.example .env >nul
            echo [OK] .env file created
            echo [INFO] Please edit .env file to configure your LM Studio settings
            echo        Default: LM_STUDIO_URL=http://localhost:12345/v1
            echo                 LM_STUDIO_MODEL=qwen/qwen3-vl-30b
        )
    ) else (
        echo [WARNING] Using default configuration
    )
) else (
    echo [OK] .env file found
)
echo.

REM Step 3: Check and download dataset
echo Step 3: Checking test dataset...
set DATASET_DIR=datasets\phishguard_test_100
if exist "%DATASET_DIR%\ground_truth.csv" (
    echo [OK] Test dataset already exists
) else (
    echo Downloading test dataset...
    python datasets\download_dataset.py
    if errorlevel 1 (
        echo [WARNING] Dataset download failed ^(optional, continuing...^)
    ) else (
        echo [OK] Test dataset downloaded
    )
)
echo.

REM Step 4: Check LM Studio connection
echo Step 4: Checking LM Studio connection...
curl -s --max-time 5 http://localhost:12345 >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Cannot connect to LM Studio at http://localhost:12345
    echo.
    echo Please ensure:
    echo   1. LM Studio is installed and running
    echo   2. API server is started ^(Server tab^)
    echo   3. Qwen3-VL-30B-A3B-Instruct model is loaded
    echo   4. Server is running on port 12345
    echo.
    set /p "continue=Do you want to continue anyway? (y/n): "
    if /i not "!continue!"=="y" exit /b 1
) else (
    echo [OK] LM Studio is running
)
echo.

REM Step 5: Launch Streamlit
echo Step 5: Launching PhishGuard application...
echo.
echo ==================================
echo PhishGuard is starting...
echo The application will open in your browser
echo Press Ctrl+C to stop the application
echo ==================================
echo.

streamlit run src\app.py

REM Note: Script will wait here until Streamlit is stopped
echo.
echo PhishGuard stopped. Goodbye!
pause

