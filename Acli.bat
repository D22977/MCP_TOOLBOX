@echo off
setlocal

REM Forward to rd.bat with all arguments
set "ROOT=%~dp0"
if exist "%ROOT%rd.bat" (
  call "%ROOT%rd.bat" %*
  exit /b %ERRORLEVEL%
) else (
  echo [Acli] Error: rd.bat not found next to Acli.bat
  exit /b 1
)
