@echo off
chcp 65001 >nul
title Cai Dat 1-Click — kit-tu-vi-bat-tu-than-so-hoc-antigravity
echo ==============================================================================
echo   CAI DAT 1-CLICK: kit-tu-vi-bat-tu-than-so-hoc-antigravity
echo   Khoa hoc: Bộ Công Cụ Chiêm Tinh AI: Tử Vi Đẩu Số • Bát Tự 24 Tiết Khí • Thần Số Học Song Hệ
echo   [Core 5 Chot Chan + 3 Teams + Skills chuyen sau + FTS5 + 2 Hooks]
echo ==============================================================================
echo.

if not exist "%USERPROFILE%\.gemini\config\skills" mkdir "%USERPROFILE%\.gemini\config\skills"
if not exist "%USERPROFILE%\.gemini\config\plugins" mkdir "%USERPROFILE%\.gemini\config\plugins"
if not exist "%USERPROFILE%\.gemini\config\scripts" mkdir "%USERPROFILE%\.gemini\config\scripts"
if not exist "%USERPROFILE%\.gemini\config\rules" mkdir "%USERPROFILE%\.gemini\config\rules"
if not exist "%USERPROFILE%\.gemini\config\tools" mkdir "%USERPROFILE%\.gemini\config\tools"
if not exist "%USERPROFILE%\.gemini\config\workflows" mkdir "%USERPROFILE%\.gemini\config\workflows"
if not exist "%USERPROFILE%\.gemini\config\team_memory" mkdir "%USERPROFILE%\.gemini\config\team_memory"
if not exist "%USERPROFILE%\.gemini\config\docs" mkdir "%USERPROFILE%\.gemini\config\docs"

echo [1/6] Sao chep Luat Toan Cuc (GEMINI.md, 5 Chot Chan, rules/, docs/)...
copy /Y "%~dp0config\GEMINI.md" "%USERPROFILE%\.gemini\config\GEMINI.md" >nul
copy /Y "%~dp0config\QUY_TRINH_CHUNG_5_CHOT_CHAN_CHONG_AO_GIAC_AI.md" "%USERPROFILE%\.gemini\config\QUY_TRINH_CHUNG_5_CHOT_CHAN_CHONG_AO_GIAC_AI.md" >nul
if exist "%~dp0config\learned_patterns.md" copy /Y "%~dp0config\learned_patterns.md" "%USERPROFILE%\.gemini\config\learned_patterns.md" >nul
if exist "%~dp0config\rules" xcopy /E /I /H /Y "%~dp0config\rules\*" "%USERPROFILE%\.gemini\config\rules\" >nul
if exist "%~dp0config\docs" xcopy /E /I /H /Y "%~dp0config\docs\*" "%USERPROFILE%\.gemini\config\docs\" >nul

echo [2/6] Sao chep Bo Nao Lai Javis Engine, 2 Hooks, Tools ^& Workflows...
xcopy /E /I /H /Y "%~dp0config\scripts\*" "%USERPROFILE%\.gemini\config\scripts\" >nul
if exist "%~dp0config\tools" xcopy /E /I /H /Y "%~dp0config\tools\*" "%USERPROFILE%\.gemini\config\tools\" >nul
if exist "%~dp0config\workflows" xcopy /E /I /H /Y "%~dp0config\workflows\*" "%USERPROFILE%\.gemini\config\workflows\" >nul

echo [3/6] Khoi tao Bo Nho Team (khong ghi de du lieu da co tren may hoc vien)...
if exist "%~dp0config\team_memory" xcopy /E /I /H /D /Y "%~dp0config\team_memory\*" "%USERPROFILE%\.gemini\config\team_memory\" >nul

echo [4/6] Sao chep Skills cua khoa hoc vao %USERPROFILE%\.gemini\config\skills\...
if exist "%~dp0config\skills" xcopy /E /I /H /Y "%~dp0config\skills\*" "%USERPROFILE%\.gemini\config\skills\" >nul

echo [5/6] Sao chep Team Plugins cua khoa hoc vao %USERPROFILE%\.gemini\config\plugins\...
if exist "%~dp0config\plugins" xcopy /E /I /H /Y "%~dp0config\plugins\*" "%USERPROFILE%\.gemini\config\plugins\" >nul

if exist "%USERPROFILE%\.gemini\GEMINI.md" del /F /Q "%USERPROFILE%\.gemini\GEMINI.md"
if exist "%USERPROFILE%\.gemini\antigravity\GEMINI.md" del /F /Q "%USERPROFILE%\.gemini\antigravity\GEMINI.md"

echo [6/6] Dang ky MCP Server (agy-skill-hub), Hooks ^& Dung chi muc FTS5...
where python >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    python "%USERPROFILE%\.gemini\config\scripts\setup_portable_antigravity.py"
) else (
    echo [LUU Y] Chua tim thay lenh python trong PATH.
    echo Hay cai Python 3.11-3.13 (tich Add python.exe to PATH) roi chay CAI_THU_VIEN_PYTHON_CHO_SKILLS.bat!
)

echo.
echo ==============================================================================
echo [HOAN TAT 100%%] Da cai dat bo cong cu: kit-tu-vi-bat-tu-than-so-hoc-antigravity
echo Vi tri cai dat : %USERPROFILE%\.gemini\config\
echo Luu y          : Neu hoc them khoa khac, chay tiep file CAI_DAT_1_CLICK cua khoa do
echo                  he thong se tu dong gop them khong mat cong cu khoa nay!
echo Buoc tiep theo :
echo   1. Chay CAI_THU_VIEN_PYTHON_CHO_SKILLS.bat (neu may moi chua cai thu vien Python)
echo   2. Mo lai Google Antigravity App va dan Prompt mau trong README.md de thuc hanh!
echo ==============================================================================
pause
