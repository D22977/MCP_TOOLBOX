@echo off
setlocal

REM Use UTF-8 codepage for better Unicode output
chcp 65001 >nul 2>&1

REM Resolve script path relative to this batch file
set "SCRIPT=%~dp0RovoDev_Workspace\RovoDev_CLI.ps1"
if not exist "%SCRIPT%" (
  echo [rd] Error: CLI script not found: "%SCRIPT%"
  exit /b 1
)

REM Prefer PowerShell 7 (pwsh), fallback to Windows PowerShell
set "PS_CMD="
where pwsh >nul 2>&1 && set "PS_CMD=pwsh"
if not defined PS_CMD (
  where powershell >nul 2>&1 && set "PS_CMD=powershell"
)
if not defined PS_CMD (
  echo [rd] Error: PowerShell not found in PATH.
  exit /b 1
)

REM Default to 'help' when no args are provided
if "%~1"=="" (
  set "RD_ARGS=help"
) else (
  set "RD_ARGS=%*"
)

"%PS_CMD%" -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%" %RD_ARGS%
exit /b %ERRORLEVEL%
