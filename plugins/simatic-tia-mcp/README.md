# SIMATIC TIA Portal MCP Companion Plugin (`simatic-tia-mcp`)

Optional companion plugin for **SIMATIC Engineering** that connects Antigravity to Siemens TIA Portal via [`heilingbrunner/tiaportal-mcp`](https://github.com/heilingbrunner/tiaportal-mcp) (MIT license).

Keeping this as a **separate companion plugin** lets you toggle TIA Portal Openness connectivity on or off in **Customizations → Plugins** independently of the offline-first `simatic-engineering` rules and skills.

---

## Prerequisites on the Windows TIA Portal Host

1. Siemens TIA Portal (V20 or V21; default `--tia-major-version 21`) with **TIA Portal Openness** installed.
2. Your Windows account MUST be a member of the **`Siemens TIA Openness`** local Windows user group (re-login after adding).
3. Build or download `TiaMcpServer.exe` from [`heilingbrunner/tiaportal-mcp`](https://github.com/heilingbrunner/tiaportal-mcp) (`.NET Framework 4.8`, x64).
4. Verify your environment first:
   ```powershell
   .\TiaMcpServer.exe --doctor
   ```
5. Accept the Siemens TIA Openness firewall dialog (*"Yes to all"*) the first time `TiaMcpServer.exe` attaches to TIA Portal.

---

## Transport Option 1 — Windows (Direct Stdio)

On Windows (or WSL2 invoking the Windows `.exe` via interop), Antigravity spawns `TiaMcpServer.exe` directly over **Stdio**.

Install from the repository root:
```powershell
# PowerShell (Windows) — read-only by default
.\scripts\install-tia-mcp-plugin.ps1 `
  -Mode stdio `
  -ExePath "C:\Tools\tiaportal-mcp\TiaMcpServer.exe" `
  -TiaMajorVersion 21 `
  -ProjectPath "D:\Projects\Plant\Plant.ap21" `
  -SoftwarePath "PLC_1" `
  -ExportPath "D:\Projects\Plant\export"
```

Or on WSL2:
```bash
./scripts/install-tia-mcp-plugin.sh \
  --mode stdio \
  --exe "/mnt/c/Tools/tiaportal-mcp/TiaMcpServer.exe" \
  --tia-version 21 \
  --project-path 'D:\Projects\Plant\Plant.ap21' \
  --software-path 'PLC_1' \
  --export-path 'D:\Projects\Plant\export'
```

Add `-AllowWrite` / `--allow-write` **only** if you explicitly want project-mutating tools registered.

---

## Transport Option 2 — Linux / Remote (Streamable HTTP)

Because `heilingbrunner/tiaportal-mcp` is currently **Stdio-only** (`.NET Framework 4.8` Windows executable), connect from a Linux workstation to a Windows TIA Portal host/VM by wrapping `TiaMcpServer.exe` behind a **Stdio → Streamable HTTP** proxy on the Windows host:

### Step 1: Start the Streamable HTTP Proxy on the Windows TIA Host
Run [scripts/start-tiaportal-mcp-http.ps1](./scripts/start-tiaportal-mcp-http.ps1) on the Windows machine (supports either `supergateway` via Node.js `npx` or Python `mcp-proxy`):

```powershell
# Safe default binds to 127.0.0.1:8787 (pair with SSH tunnel or Tailscale),
# or pass -BindHost <vm-host-only-ip> on a private VM network:
.\plugins\simatic-tia-mcp\scripts\start-tiaportal-mcp-http.ps1 `
  -ExePath "C:\Tools\tiaportal-mcp\TiaMcpServer.exe" `
  -Proxy supergateway `
  -BindHost "127.0.0.1" `
  -Port 8787 `
  -TiaMajorVersion 21 `
  -ProjectPath "D:\Projects\Plant\Plant.ap21" `
  -SoftwarePath "PLC_1" `
  -ExportPath "D:\Projects\Plant\export"
```

> [!WARNING]
> **Network Security:** Neither `supergateway` nor `mcp-proxy` enforces authentication by default. Bind to `127.0.0.1` and forward via SSH (`ssh -L 8787:127.0.0.1:8787 user@windows-tia-host`), use a private VM host-only adapter, or place it behind Tailscale/TLS — never expose an unauthenticated TIA Portal MCP port on a shared factory or corporate LAN.

### Step 2: Install the Companion Plugin on Linux
```bash
./scripts/install-tia-mcp-plugin.sh \
  --mode http \
  --url "http://127.0.0.1:8787/mcp"
```

Then enable **SIMATIC TIA Portal MCP** in Antigravity (**Customizations → Plugins**).

---

## Export Formats & Shared Folders (`tia.json`)

- `GetSourceBlock` / `GetSourceType` stream block source text directly over MCP with zero shared folders required.
- For bulk `TiaPull` / `TiaPush` workflows and running `audit_simatic.py` locally on Linux, mount the Windows `--export-path` directory on Linux (VM shared folder, SMB share, or WSL `/mnt/...`).
- Both **SIMATIC SD (`.s7dcl`)** (TIA Portal V20/V21 default in `tia.json`) and classic **`.scl` / `.db` / `.udt`** formats are supported by `audit_simatic.py`.

---

## Third-Party Integrations & Attribution

This companion plugin does **not** vendor or redistribute third-party binaries or source code; users install external dependencies separately:

- **[`heilingbrunner/tiaportal-mcp`](https://github.com/heilingbrunner/tiaportal-mcp)** — *Copyright (c) 2025 J.Heilingbrunner*, MIT License (installed/built separately on the Windows TIA Portal host).
- **Streamable HTTP Proxy (Linux/remote mode only):** [`supergateway`](https://github.com/supercorp-ai/supergateway) or [`mcp-proxy`](https://github.com/sparfenyuk/mcp-proxy), invoked on demand by the user on the Windows host.
- **Siemens TIA Portal Openness:** Proprietary Siemens software requiring a valid local Siemens TIA Portal installation and license.
