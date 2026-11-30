@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "STAGE1_VOICEOVER=0"
set "TEMP=%~dp0..\.local\tmp"
set "TMP=%TEMP%"
if not exist "%TEMP%" mkdir "%TEMP%"
"%~dp0..\.venv\Scripts\python.exe" -m manim -pql stage1_tokenizer.py Stage1Tokenizer --disable_caching %*
set "RENDER_EXIT=%ERRORLEVEL%"
if not defined STAGE1_NO_PAUSE pause
exit /b %RENDER_EXIT%
