@echo off
chcp 65001 >nul
title Cai Thu Vien Python — kit-tu-vi-bat-tu-than-so-hoc-antigravity
echo ==============================================================================
echo   CAI DAT THU VIEN PYTHON CHO KHOA HOC: kit-tu-vi-bat-tu-than-so-hoc-antigravity
echo ==============================================================================
echo.

where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [LOI] Khong tim thay lenh 'python' trong PATH!
    echo Hay cai Python 3.11 - 3.13 tu https://www.python.org/downloads/
    echo va NHO TICH O "Add python.exe to PATH" khi cai dat!
    pause
    exit /b 1
)

python --version
echo.
echo [1/4] Cap nhat pip...
python -m pip install --upgrade pip

echo.
echo [2/4] Cai dat thu vien Python can thiet tu requirements.txt...
python -m pip install -r "%~dp0requirements.txt"

echo.
echo [3/4] Cai trinh duyet Chromium cho Playwright (chup anh la so mui ten & xuat PDF A4)...
python -m playwright install chromium

echo.
echo [4/4] Kiem tra ^& dung lai chi muc FTS5 + Hooks...
if exist "%USERPROFILE%\.gemini\config\scripts\setup_portable_antigravity.py" (
    python "%USERPROFILE%\.gemini\config\scripts\setup_portable_antigravity.py"
)

echo.
echo ==============================================================================
echo [HOAN TAT] Da cai xong thu vien Python cho kit-tu-vi-bat-tu-than-so-hoc-antigravity!
echo ==============================================================================
pause
