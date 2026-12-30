# SIMATIC TIA Portal MCP Safety & Workflow Rules

These rules apply whenever the `simatic-tia-mcp` companion plugin is enabled.

## 1. Respect Binding Presets & Read-Only Default
- Call `GetState` first in any new TIA Portal session to inspect active binding presets (`--project-path`, `--software-path`, `--export-path`) and whether `--allow-write` is enabled.
- Never attempt to override or invent paths outside the configured presets.
- Use root-relative block paths (e.g., `Infeed/MotorControl`, NOT `Program blocks/Infeed/MotorControl`); discover exact paths via `GetProjectTree` and `GetSoftwareTree`.

## 2. Mandatory Human Approval Gates for TIA Openness Actions
- **Read-only inspection** (`GetState`, `TiaConnect`, `GetProjectTree`, `GetSoftwareTree`, `GetSourceBlock`, `GetSourceType`, `GetCrossReferences`, `GetExportFormats`, `TiaPull`, `TiaPushPreview`) may run to gather context or prepare audits.
- **STOP and obtain explicit user approval before ANY mutating, compile, save, or commit MCP call:**
  - `TiaPush`, `ImportPlcProgramChanges`, `OverwritePlcProgram`, `ImportHardware`, `ImportWatchTable`
  - `Create*`, `Rename*`, `Move*`, `Delete*`
  - `Compile`, `SaveProject`, `SaveSession`, `CommitChanges`
- **Always run `TiaPushPreview` / `PreviewImport` first** and show the user the full preview before requesting confirmation to push or overwrite.
- **Fail-Safe (F-Program) Hard Stop:** NEVER create, modify, import, overwrite, or delete fail-safe blocks (`F-FB`, `F-FC`, `F-DB`), F-compliant UDTs, Safety Unit settings, or F-hardware via MCP without explicit approval from a qualified human safety engineer.
- **Openness F-CPU Download Constraint:** Siemens TIA Openness blocks downloading fail-safe CPU data via API (`"Loading or overloading fail-safe data in Openness is not permitted."`). Do not attempt headless Openness downloads against an F-enabled CPU; use a standard non-F CPU for automated unit-test/simulation templates.

## 3. Verbatim Compiler & Preview Tables
- Whenever `Compile`, `TiaPushPreview`, or `PreviewImport` returns structured diagnostic tables, present the results verbatim and completely before summarizing or proposing fixes.
