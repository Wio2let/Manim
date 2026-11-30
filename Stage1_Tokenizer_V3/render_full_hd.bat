@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "HF_HUB_OFFLINE=1"
set "PYTHONIOENCODING=utf-8"
set "TEMP=%~dp0..\.local\tmp"
set "TMP=%TEMP%"
set "STAGE1_V3_SILENT=0"
if not exist "%TEMP%" mkdir "%TEMP%"
"%~dp0..\.local\qwen3-tts\venv\Scripts\python.exe" generate_audio.py --remaining
if errorlevel 1 exit /b %ERRORLEVEL%
"%~dp0..\.venv\Scripts\python.exe" -m manim -qh --fps 60 --disable_caching full.py Chapter01 Chapter02 Chapter03 Chapter05 Chapter06 Chapter07
if errorlevel 1 exit /b %ERRORLEVEL%
"%~dp0..\.venv\Scripts\python.exe" -m manim -qh --fps 60 --disable_caching main.py Stage1V3BPE
if errorlevel 1 exit /b %ERRORLEVEL%
"%~dp0..\.venv\Scripts\python.exe" assemble_preview.py --hd
exit /b %ERRORLEVEL%
