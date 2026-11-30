@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "STAGE1_VOICEOVER=1"
set "HF_HUB_OFFLINE=1"
set "TEMP=%~dp0..\.local\tmp"
set "TMP=%TEMP%"
if not exist "%TEMP%" mkdir "%TEMP%"
if not defined STAGE1_TTS_VOICE set "STAGE1_TTS_VOICE=Serena"
"%~dp0..\.venv\Scripts\python.exe" -m manim -qh stage1_tokenizer.py Stage1Tokenizer --disable_caching -o "Stage1Tokenizer_%STAGE1_TTS_VOICE%_Editor.mp4" %*
set "RENDER_EXIT=%ERRORLEVEL%"
if not defined STAGE1_NO_PAUSE pause
exit /b %RENDER_EXIT%
