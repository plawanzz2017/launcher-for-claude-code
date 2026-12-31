@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "ASKED="

:find
rem Windows has a "python" that only opens the Store: a Python counts when it really runs.
set "PY="
call :probe py -3
if not defined PY call :probe python
if not defined PY for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*" "%ProgramFiles%\Python3*") do call :probe "%%~D\python.exe"
if defined PY goto run

echo.
echo   Launcher needs Python 3.10 or newer. This PC does not have it yet.
echo   ต้องมี Python 3.10 ขึ้นไป เครื่องนี้ยังไม่มี
echo.
if defined ASKED goto manual
set "ASKED=1"
where winget >nul 2>nul || goto manual
choice /c YN /m "Install Python now?  ติดตั้ง Python ให้เลยหรือไม่"
if errorlevel 2 goto manual
winget install --id Python.Python.3.12 -e --source winget
goto find

:manual
echo   Install it, then open setup.cmd again.  ลง Python แล้วเปิด setup.cmd อีกครั้ง
echo     winget install --source winget Python.Python.3.12
echo     https://www.python.org/downloads/
echo.
pause
exit /b 1

:run
%PY% setup\setup.py %*
if errorlevel 1 pause
exit /b

:probe
%* -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul
if not errorlevel 1 set "PY=%*"
exit /b 0
