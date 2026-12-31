@echo off
rem Doble clic per obrir PRG Starter a Windows.
cd /d "%~dp0"
where py >nul 2>nul && (py -3 prg_starter.py & goto :eof)
python prg_starter.py
if errorlevel 1 pause
