---
name: tiaportal-mcp-bridge
description: >-
  Operates Siemens TIA Portal projects through the heilingbrunner/tiaportal-mcp
  MCP server (via direct Windows Stdio or Linux Streamable HTTP proxy) to inspect
  PLC software trees, read SCL/UDT/DB sources, pull exports for automated Clean
  Code auditing, preview changes, and execute user-approved imports/compiles.
  Use when a live TIA Portal project is connected via simatic-tiaportal MCP tools.
  Do NOT use when working strictly on offline local source files with no TIA
  Portal MCP server connected, or for WinCC Unified HMI screen editing.
---

# TIA Portal MCP Bridge (`heilingbrunner/tiaportal-mcp`)

## Prerequisites
- Confirm `simatic-tiaportal` MCP tools are available in the active toolset.
- Follow all mandatory approval gates in the companion plugin's [AGENTS.md](../../rules/AGENTS.md) and the core `simatic-engineering` 4-tier standards.

## Workflow

### 1. Session Preflight (Read-Only)
1. Call `GetState` to inspect:
   - Binding presets (`project-path`, `software-path`, `export-path`)
   - Active write policy (read-only vs. `--allow-write`)
2. If a `--project-path` preset is configured, connect in one step with `TiaConnect`. Otherwise ask the user which project to open before calling `OpenProject` / `OpenTiaProject`.
3. Discover the PLC structure with `GetSoftwareTree` (pass `sections` such as `blocks,types,tags` on large projects to keep responses compact). Remember all paths are **root-relative** (omit `Program blocks/`).

### 2. Read-Only Code Inspection & Automated Auditing
- **Single block / UDT review (works across Linux ↔ Windows with no shared folder):**
  - Fetch source directly via `GetSourceBlock` / `GetSourceType` (and `GetCrossReferences` with `maxDepth: 1` when checking dependencies or `CC024` external `statStep` reads).
  - Review against Tier 1 Safety V1.6, Tier 2 Style Guide V2.1.0 (`PLC-*`), and Tier 4 Clean Code (`CC001`–`CC029`).
- **Bulk Pre-FAT / Pre-SAT Audit (when `--export-path` is locally mounted):**
  1. Pull current PLC artifacts via `TiaPull` (respects `<exportPath>/tia.json`, supporting both `.s7dcl` and `.scl`/`.db`/`.udt`).
  2. Run `audit_simatic.py` against the pulled export folder at `--stage FAT` or `--stage SAT`.
  3. Return the full structured Audit Report with verdict (`PASS` / `BLOCKED FOR SAT`).

### 3. Gated Authoring, Push & Compile (Only When `--allow-write` Is Active)
1. If `--allow-write` is NOT enabled, inform the user that the MCP server is in safe read-only mode and output the updated `.scl`/`.s7dcl` files locally for manual import or ask if they want to restart the server with `--allow-write`.
2. When `--allow-write` IS enabled:
   - Write Clean-Code-compliant changes into the configured `--export-path` tree (never invent another staging folder).
   - Run `audit_simatic.py` locally on modified files first (`0` rule violations).
   - Call **`TiaPushPreview`** (or `PreviewImport`) and display the full preview table to the user.
   - **STOP and ask for explicit user approval** before calling `TiaPush`, `ImportPlcProgramChanges`, `Compile`, or `SaveProject`.
   - **Fail-Safe Hard Stop:** If any touched object is fail-safe (`F-FB`, `F-FC`, `F-DB`, F-UDT, Safety Unit, or coupling DB), halt and require explicit human safety-engineer approval.
3. After an approved `Compile`, display all compile warnings/errors verbatim before proposing fixes.

## Troubleshooting Checks
- Connection / Openness group error → have the user run `TiaMcpServer.exe --doctor` on the Windows TIA host.
- Linux Streamable HTTP unreachable → verify `start-tiaportal-mcp-http.ps1` is running on Windows and SSH tunnel / VM network reaches `/mcp`.
- `.s7dcl` vs. `.scl` mismatch → inspect `<exportPath>/tia.json` via `GetExportFormats`.
