<#
.SYNOPSIS
  Exposes heilingbrunner/tiaportal-mcp (TiaMcpServer.exe, Stdio-only) over
  Streamable HTTP (/mcp) so Linux or remote Antigravity clients can connect.

.DESCRIPTION
  Runs `TiaMcpServer.exe --doctor` first, then wraps TiaMcpServer.exe behind
  either `supergateway` (Node.js npx) or `mcp-proxy` (Python) using Streamable HTTP.
  Read-only by default; pass -AllowWrite only when project mutations are intended.

.EXAMPLE
  .\start-tiaportal-mcp-http.ps1 `
    -ExePath "C:\Tools\tiaportal-mcp\TiaMcpServer.exe" `
    -ProjectPath "D:\Projects\Plant\Plant.ap21" `
    -SoftwarePath "PLC_1" `
    -ExportPath "D:\Projects\Plant\export"
#>
[CmdletBinding()]
param(
  [Parameter(Mandatory = $true)]
  [string]$ExePath,

  [ValidateSet("supergateway", "mcp-proxy")]
  [string]$Proxy = "supergateway",

  [string]$BindHost = "127.0.0.1",
  [int]$Port = 8787,
  [int]$TiaMajorVersion = 21,
  [string]$ProjectPath = "",
  [string]$SoftwarePath = "",
  [string]$ExportPath = "",
  [switch]$KeepStructure,
  [switch]$WithDependencies,
  [switch]$AllowWrite,
  [switch]$SkipDoctor
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path -LiteralPath $ExePath)) {
  throw "TiaMcpServer.exe not found at: $ExePath"
}

$tiaArgs = @("--tia-major-version", "$TiaMajorVersion", "--logging", "1")
if ($ProjectPath)     { $tiaArgs += @("--project-path", $ProjectPath) }
if ($SoftwarePath)    { $tiaArgs += @("--software-path", $SoftwarePath) }
if ($ExportPath)      { $tiaArgs += @("--export-path", $ExportPath) }
if ($KeepStructure)   { $tiaArgs += "--keep-structure" }
if ($WithDependencies){ $tiaArgs += "--with-dependencies" }
if ($AllowWrite)      { $tiaArgs += "--allow-write" }

if (-not $SkipDoctor) {
  Write-Host "Running TiaMcpServer --doctor preflight..." -ForegroundColor Cyan
  & $ExePath @($tiaArgs + "--doctor")
  if ($LASTEXITCODE -ne 0) {
    throw "TiaMcpServer --doctor failed (exit $LASTEXITCODE). Verify 'Siemens TIA Openness' group membership."
  }
}

if ($BindHost -ne "127.0.0.1" -and $BindHost -ne "localhost") {
  Write-Warning "Binding to $BindHost exposes an unauthenticated MCP endpoint. Restrict access via VM host-only network, firewall, or Tailscale."
}

if ($AllowWrite) {
  Write-Warning "WRITE MODE ENABLED (--allow-write). Project-mutating TIA Openness tools will be registered."
} else {
  Write-Host "Starting in READ-ONLY mode (omit -AllowWrite to keep mutations disabled)." -ForegroundColor Green
}

Write-Host "Streamable HTTP endpoint: http://${BindHost}:${Port}/mcp" -ForegroundColor Green

if ($Proxy -eq "supergateway") {
  if (-not (Get-Command npx -ErrorAction SilentlyContinue)) {
    throw "'npx' not found. Install Node.js (https://nodejs.org) or use -Proxy mcp-proxy."
  }
  $quotedArgs = ($tiaArgs | ForEach-Object {
    if ($_ -match '\s') { '"' + $_ + '"' } else { $_ }
  }) -join ' '
  $stdioCmd = "`"$ExePath`" $quotedArgs"

  & npx -y supergateway `
    --stdio $stdioCmd `
    --outputTransport streamableHttp `
    --host $BindHost `
    --port $Port `
    --streamableHttpPath /mcp
}
else {
  if (-not (Get-Command mcp-proxy -ErrorAction SilentlyContinue)) {
    throw "'mcp-proxy' not found. Install via 'uv tool install mcp-proxy' or 'pip install mcp-proxy', or use -Proxy supergateway."
  }
  & mcp-proxy `
    --host $BindHost `
    --port $Port `
    --pass-environment `
    -- $ExePath @tiaArgs
}
