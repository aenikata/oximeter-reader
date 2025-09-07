@echo off
echo Installing Tesseract OCR for Windows...
echo.
echo This script will help you install Tesseract OCR which is required for text detection.
echo.
echo Please follow these steps:
echo.
echo 1. Download Tesseract installer from:
echo    https://github.com/UB-Mannheim/tesseract/wiki
echo.
echo 2. Choose the latest version for Windows (usually tesseract-ocr-w64-setup-v5.x.x.exe)
echo.
echo 3. Run the installer and follow the installation wizard
echo.
echo 4. During installation, make sure to:
echo    - Install to the default location (C:\Program Files\Tesseract-OCR)
echo    - Check "Add Tesseract to your PATH environment variable"
echo.
echo 5. After installation, restart your command prompt/terminal
echo.
echo 6. Test the installation by running: tesseract --version
echo.
echo Alternative installation using Chocolatey (if you have it installed):
echo    choco install tesseract
echo.
echo Alternative installation using Scoop (if you have it installed):
echo    scoop install tesseract
echo.
pause
