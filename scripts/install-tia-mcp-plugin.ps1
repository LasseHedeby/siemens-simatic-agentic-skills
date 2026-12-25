<#
.SYNOPSIS
  Installs the optional 'simatic-tia-mcp' companion plugin on Windows into
  %USERPROFILE%\.gemini\config\plugins\simatic-tia-mcp\ using either:
    -Mode stdio  (recommended on Windows: spawns TiaMcpServer.exe directly)
    -Mode http   (connects to a remote Streamable HTTP /mcp proxy)

.EXAMPLE
  .\scripts\install-tia-mcp-plugin.ps1 `
    -Mode stdio `
    -ExePath "C:\Tools\tiaportal-mcp\TiaMcpServer.exe" `
    -TiaMajorVersion 21 `
    -ProjectPath "D:\Projects\Plant\Plant.ap21" `
    -SoftwarePath "PLC_1" `
    -ExportPath "D:\Projects\Plant\export"
#>
[CmdletBinding()]
param(
  [Parameter(Mandatory = $true)]
  [ValidateSet("stdio", "http")]
  [string]$Mode,

  [string]$ExePath = "",
  [string]$Url = "http://127.0.0.1:8787/mcp",
  [int]$TiaMajorVersion = 21,
  [string]$ProjectPath = "",
  [string]$SoftwarePath = "",
  [string]$ExportPath = "",
  [switch]$KeepStructure,
  [switch]$WithDependencies,
  [switch]$AllowWrite,
  [switch]$Enable
)

$ErrorActionPreference = "Stop"

if ($Mode -eq "stdio" -and -not $ExePath) {
  throw "-ExePath <path-to-TiaMcpServer.exe> is required when -Mode stdio is selected."
}

$repoRoot = Split-Path -Parent $PSScriptRoot
$srcDir = Join-Path $repoRoot "plugins\simatic-tia-mcp"
$destDir = Join-Path $env:USERPROFILE ".gemini\config\plugins\simatic-tia-mcp"

New-Item -ItemType Directory -Force -Path (Join-Path $destDir "rules") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $destDir "skills") | Out-Null

Copy-Item -Force (Join-Path $srcDir "README.md") (Join-Path $destDir "README.md")
Copy-Item -Recurse -Force (Join-Path $srcDir "rules\*") (Join-Path $destDir "rules")
Copy-Item -Recurse -Force (Join-Path $srcDir "skills\*") (Join-Path $destDir "skills")

$manifest = Get-Content -Raw (Join-Path $srcDir "plugin.json") | ConvertFrom-Json
if ($Enable) {
  $manifest.PSObject.Properties.Remove("disabled")
} else {
  $manifest | Add-Member -NotePropertyName "disabled" -NotePropertyValue $true -Force
}
$manifest | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 (Join-Path $destDir "plugin.json")

if ($Mode -eq "http") {
  $mcp = @{
    mcpServers = @{
      "simatic-tiaportal" = @{
        url = $Url
      }
    }
  }
} else {
  $tiaArgs = @("--tia-major-version", "$TiaMajorVersion", "--logging", "1")
  if ($ProjectPath)      { $tiaArgs += @("--project-path", $ProjectPath) }
  if ($SoftwarePath)     { $tiaArgs += @("--software-path", $SoftwarePath) }
  if ($ExportPath)       { $tiaArgs += @("--export-path", $ExportPath) }
  if ($KeepStructure)    { $tiaArgs += "--keep-structure" }
  if ($WithDependencies) { $tiaArgs += "--with-dependencies" }
  if ($AllowWrite)       { $tiaArgs += "--allow-write" }

  $mcp = @{
    mcpServers = @{
      "simatic-tiaportal" = @{
        command = $ExePath
        args = $tiaArgs
      }
    }
  }
}

$mcp | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 (Join-Path $destDir "mcp_config.json")

Write-Host "Installed optional companion plugin to: $destDir (Mode=$Mode)" -ForegroundColor Green
if (-not $Enable) {
  Write-Host "Plugin installed disabled by default. Enable 'SIMATIC TIA Portal MCP' in Antigravity Customizations -> Plugins when ready." -ForegroundColor Yellow
}
