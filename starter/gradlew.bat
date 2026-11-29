@echo off
setlocal
if not defined SKILL_PYTHON set "SKILL_PYTHON=python"
"%SKILL_PYTHON%" "%~dp0tools\gradle_launch.py" %*
exit /b %errorlevel%
