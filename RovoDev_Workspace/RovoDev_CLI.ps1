param(
  [Parameter(ValueFromRemainingArguments = $true)]
  [string[]]$Args
)

$ErrorActionPreference = "Stop"

function Write-Info($msg) { Write-Host "[RovoDev] $msg" }
function Write-Warn($msg) { Write-Warning "[RovoDev] $msg" }
function Write-Err($msg) { Write-Error "[RovoDev] $msg" }

function Show-Help {
  Write-Host @"
RovoDev CLI (PowerShell thin wrapper)

Usage:
  rd help
  rd rovodev run [--source <path-to-acLISANBOX>]

This wrapper forwards all arguments to Python module:
  python -m copilot_debug.cli <args>

Examples:
  rd rovodev run
  rd rovodev run --source "D:\\acLISANBOX"

Run queued commands:
  python tools/runner/tmp_rovodev_single_run.py
"@
}

# Resolve workspace root (parent of this script directory)
$ScriptDir = Split-Path -Path $MyInvocation.MyCommand.Path -Parent
$ROOT = Split-Path -Path $ScriptDir -Parent

# Resolve Python executable
$python = $null
if (Get-Command python -ErrorAction SilentlyContinue) { $python = "python" }
elseif (Get-Command py -ErrorAction SilentlyContinue) { $python = "py" }
else {
  Write-Err "Python not found in PATH. Please install Python or add to PATH."
  exit 1
}

if (-not $Args -or ($Args.Count -eq 1 -and $Args[0].ToLowerInvariant() -eq "help")) {
  Show-Help
  exit 0
}

# Forward to Python module
Write-Info ("Forwarding to Python: -m copilot_debug.cli " + ($Args -join ' '))
& $python -m copilot_debug.cli @Args

exit $LASTEXITCODE
