#Requires -Version 7.0
[CmdletBinding()]
param([ValidateSet('All','Codex','Claude')][string]$Platform='All')
$ErrorActionPreference='Stop'
$python = Get-Command python3 -ErrorAction SilentlyContinue
if (-not $python) { $python = Get-Command python -ErrorAction Stop }
& $python.Source (Join-Path $PSScriptRoot 'build_plugins.py') --platform $Platform.ToLowerInvariant()
if ($LASTEXITCODE -ne 0) { throw "Plugin build failed: $LASTEXITCODE" }
