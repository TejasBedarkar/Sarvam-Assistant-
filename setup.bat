@echo off
setlocal enabledelayedexpansion

:: Premium Voice Assistant - Windows Setup Script
:: Run this script to automatically set up the assistant

echo ================================================================
echo.
echo        Premium Voice Assistant v2.0 - Setup Script
echo.
echo ================================================================
echo.

:: Check Python installation
echo [*] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [X] Python not found!
    echo.
    echo Please install Python 3.8 or higher from:
    echo https://www.python.org/downloads/
    echo.
    echo Make sure to check "Add Python to PATH" during installation!
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [+] Python %PYTHON_VERSION% found
echo.

:: Check if pip is available
echo [*] Checking pip...
python -m pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [X] pip not found!
    echo Installing pip...
    python -m ensurepip --default-pip
)
echo [+] pip is available
echo.

:: Create virtual environment
echo [*] Setting up virtual environment...
if not exist "venv" (
    python -m venv venv
    echo [+] Virtual environment created
) else (
    echo [!] Virtual environment already exists
)
echo.

:: Activate virtual environment
echo [*] Activating virtual environment...
call venv\Scripts\activate.bat
echo.

:: Upgrade pip
echo [*] Upgrading pip...
python -m pip install --upgrade pip --quiet
echo [+] pip upgraded
echo.

:: Install core packages
echo [*] Installing core packages...
echo This may take a few minutes...
echo.

python -m pip install --quiet python-dotenv numpy requests
python -m pip install --quiet SpeechRecognition pyttsx3
python -m pip install --quiet sounddevice soundfile scipy

:: Install PyAudio for Windows
echo [*] Installing PyAudio...
python -m pip install --quiet pipwin
python -m pipwin install pyaudio
if %errorlevel% neq 0 (
    echo [!] pipwin failed, trying direct installation...
    python -m pip install pyaudio
    if %errorlevel% neq 0 (
        echo [X] PyAudio installation failed
        echo.
        echo Please install PyAudio manually:
        echo 1. Download wheel from: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
        echo 2. Install with: pip install PyAudio-0.2.11-cpXX-cpXXm-win_amd64.whl
        echo.
    ) else (
        echo [+] PyAudio installed
    )
) else (
    echo [+] PyAudio installed
)
echo.

:: Install AI packages
echo [*] Installing AI packages...
python -m pip install --quiet cerebras-cloud-sdk
echo [+] AI packages installed
echo.

:: Install optional packages
echo [*] Installing optional packages...
python -m pip install --quiet edge-tts gTTS 2>nul
echo [+] Optional packages installed
echo.

:: Create .env file
echo [*] Setting up configuration...
if not exist ".env" (
    echo Creating .env file...
    (
        echo # API Keys for AI Services
        echo CEREBRAS_API_KEY=your_cerebras_api_key_here
        echo SARVAM_API_KEY=your_sarvam_api_key_here
        echo.
        echo # Optional Configuration
        echo ASSISTANT_NAME=PremiumAssistant
        echo DEFAULT_LANGUAGE=en
        echo MAX_RESPONSE_LENGTH=500
    ) > .env
    echo [+] .env file created
    echo [!] Please edit .env file and add your API keys!
) else (
    echo [!] .env file already exists
)
echo.

:: Create directories
if not exist "logs" mkdir logs
if not exist "conversations" mkdir conversations

:: Test installation
echo [*] Testing installation...
echo.

python -c "import speech_recognition as sr; import pyttsx3; import numpy as np; print('[+] Core packages: OK'); r = sr.Recognizer(); mic = sr.Microphone(); print('[+] Microphone: OK'); engine = pyttsx3.init(); print('[+] Text-to-Speech: OK'); print(''); print('[+] All tests passed!')" 2>nul

if %errorlevel% equ 0 (
    echo.
    echo ================================================================
    echo                    Setup Complete!
    echo ================================================================
    echo.
    echo [+] Installation successful!
    echo.
    echo Next steps:
    echo    1. Edit .env file and add your API keys
    echo       notepad .env
    echo.
    echo    2. Run the assistant:
    echo       venv\Scripts\activate
    echo       python premium_voice_assistant_v2.py
    echo.
    echo For more information, see SETUP_GUIDE.md
) else (
    echo.
    echo ================================================================
    echo              Setup completed with warnings
    echo ================================================================
    echo.
    echo [!] Some packages may not have installed correctly
    echo.
    echo Please check:
    echo    • Python version is 3.8 or higher
    echo    • All error messages above
    echo    • SETUP_GUIDE.md for troubleshooting
)

echo.
echo ================================================================
echo   Need help? Check SETUP_GUIDE.md for troubleshooting
echo ================================================================
echo.
pause