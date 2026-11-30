@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "HF_HUB_OFFLINE=1"
set "PYTHONIOENCODING=utf-8"
set "TEMP=%~dp0..\.local\tmp"
set "TMP=%TEMP%"
if not exist "%TEMP%" mkdir "%TEMP%"
if /i "%~1"=="--silent" (
    set "STAGE1_V3_SILENT=1"
    "%~dp0..\.venv\Scripts\python.exe" -m manim -ql --disable_caching -o Stage1_V3_BPE_Silent main.py Stage1V3BPE
    goto :finish
)
set "STAGE1_V3_SILENT=0"
"%~dp0..\.local\qwen3-tts\venv\Scripts\python.exe" generate_audio.py
if errorlevel 1 exit /b %ERRORLEVEL%
"%~dp0..\.venv\Scripts\python.exe" -m manim -ql --disable_caching -o Stage1_V3_BPE_Serena main.py Stage1V3BPE
:finish
set "RENDER_EXIT=%ERRORLEVEL%"
if not defined STAGE1_NO_PAUSE pause
exit /b %RENDER_EXIT%
