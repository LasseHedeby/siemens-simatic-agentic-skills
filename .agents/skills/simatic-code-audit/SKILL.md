---
name: simatic-code-audit
description: >-
  Audits SIMATIC PLC (SCL/LAD/FBD exports, tag tables, DBs, Safety interfaces) and
  WinCC Unified HMI artifacts against the 4-tier workspace standard (Safety V1.6 >
  Siemens PLC/HMI Style Guides > Guideline V1.6 > Clean-Code.md CC001-CC032),
  including pre-FAT/pre-SAT release checks (_TESTING removal, TODO resolution,
  unused code). Use when reviewing code, preparing for FAT/SAT handover, or checking
  style/clean-code compliance. Do NOT use for authoring new blocks from scratch or
  modifying live PLC hardware configurations.
---

# SIMATIC Code Audit

## Prerequisites
Read as applicable to the audit scope:
- [naming-and-prefixes.md](../../../knowledge/naming-and-prefixes.md)
- [siemens-plc-styleguide-v2.1.md](../../../knowledge/siemens-plc-styleguide-v2.1.md)
- [Clean-Code.md](../../../docs/Clean-Code.md)
- [siemens-safety-v1.6.md](../../../knowledge/siemens-safety-v1.6.md) (if F-program in scope)
- [siemens-hmi-unified-v1.0.md](../../../knowledge/siemens-hmi-unified-v1.0.md) (if WinCC Unified HMI in scope)

## Automated Helper Script & Report Template
1. Run the static compliance scanner first on any `.scl`, `.s7dcl`, `.udt`, `.db`, or `.js` exports:
   ```bash
   python3 .agents/skills/simatic-code-audit/scripts/audit_simatic.py <path> --stage <DEV|FAT|SAT>
   ```
   *(Exit codes: `0` = PASS / PASS WITH RECOMMENDATIONS, `1` = Rule Violations, `2` = Blocked for SAT / Safety Blocker; add `--format json` for machine-readable output.)*
2. Format handover sign-offs using [audit-report-template.md](./resources/audit-report-template.md).

## Dual Mode: Source Files vs. Optional TIA Portal MCP
- **File Mode (default):** Scan local exported `.scl`, `.s7dcl`, `.udt`, `.db`, and `.js` files directly.
- **TIA Portal MCP Mode (optional, when `simatic-tiaportal` MCP tools are connected):**
  - Use read-only MCP tools (`GetState`, `TiaConnect`, `GetSoftwareTree`, `GetSourceBlock`, `GetCrossReferences`, or `TiaPull` to the shared `--export-path`) to inspect a live TIA Portal project without requiring `--allow-write`.
  - When `--export-path` is mounted locally, run `audit_simatic.py` directly on the pulled folder (both `.scl` and SIMATIC SD `.s7dcl` exports are supported).

## Workflow
1. **Determine Scope & Release Gate:**
   - Identify artifact types (SCL/XML exports, DBs, tag tables, Safety blocks, WinCC Unified screens/scripts) and stage (`DEV`, `FAT`, `SAT/HANDOVER`).
2. **Check Release-Gate Blockers (Mandatory for FAT/SAT):**
   - Scan for remaining `_TESTING` or `_TESTING_SAFETY` DBs or references (`CC026`, `PLC-DA009`).
   - Scan for all `TODO` comments (`CC027`): flag malformed entries (must match `TODO YYYY-MM-DD XXX: <action>`) and any unresolved `TODO` before SAT.
   - Flag commented-out dead code (`CC022`), unused blocks/tags/screens (`PLC-DA009`, `HMI-DA009`), and unreleased library types (`PLC-RU003`, `HMI-RU003`).
3. **Run PLC Style & Clean-Code Checks (`PLC-*`, `CC001`–`CC025`, `CC028`–`CC032`):**
   - **Naming & Language:** English (US) only (`PLC-GL002`, `CC001`); `UpperCamelCase` objects / `lowerCamelCase` code & DB elements (`PLC-NF005`–`NF006`); `inst*`/`Inst*`/`stat*`/`ext*`/`temp*`/`type*`/`nvt*` (`PLC-NF007`); no Hungarian prefixes; no `FB_`/`FC_`/`DB_` prefixes (`CC002`); no negative Booleans (`CC004`); `UPPER_SNAKE_CASE` constants (`PLC-NF008`).
   - **Architecture & Purity:** Zero `%M` memory (`CC005`), optimized DBs, no magic numbers (`CC006`), pure `FC`s (`CC011`), fail-fast guard clauses with early `RETURN` in `FC`s (`CC032`), complex nested conditionals extracted into pure helper `FC`s (`CC031`), SRP/DRY (`CC009`–`CC010`), hardware I/O decoupling (`CC008`), UDT grouping for large interfaces (`CC007`), block size & nesting ≤ 3 (`CC012`–`CC013`).
   - **Cyclic Safety & Defensive SCL:** Unconditional timer/edge-detector calls (`CC015`), initialized `temp*` and single output mapping per scan (`PLC-SE002`, `PLC-DA008`, `CC016`), bounded `WHILE`/`REPEAT` (`CC017`), guarded `Real`/`LReal` divisions & tolerance checks (`PLC-SE007`, `CC018`), `LOWER_BOUND`/`UPPER_BOUND` array guards (`CC019`), semantic array indexing (`CC020`), direct Booleans (`CC014`), `CASE` has `ELSE` (`PLC-DA017`), `CASE`-only dispatch for machine logic sequences (`CC030`), `REGION` structure (`CC021`), no external step-number reads (`PLC-DA006`, `CC024`), single state-mutation point (`CC025`), parenthesized comparisons (`CC028`), and multi-line `IF`/`ELSIF` with leading logical operators & new-line grouped parentheses (`CC029`).
   - **Performance & TIA Portal Source Hygiene:** No `Variant` formal params (`PLC-PE004`), `DInt` loop counters (`PLC-PE008`), no repeated I/O/TO reads (`PLC-PE017`), unsized `String`/`WString` on `FC` formal parameters (`TIA-FC-STR`), and pure 7-bit ASCII in `.scl`/`.udt`/`.db` files (`TIA-ASCII`, excluding `WSTRING#'...'` literals).
4. **Run Safety & WinCC Unified HMI Checks (when in scope):**
   - **Safety (Tier 1 `SAF-*`):** Disabled *"Writable from HMI/OPC UA"* on all F-tags, `ENO` checked on F-math, dedicated per-runtime-group coupling DBs, ≤ 8 call levels, no jumps in F-logic, automatic reintegration flagged for risk-assessment approval.
   - **WinCC Unified HMI (Tier 2 `HMI-*`):** `HMI-NF007` prefixes, `Visible = false` default on dynamized elements (`HMI-PE017`), zero cyclic triggers (`HMI-PE018`).
   - `[VERIFY ON WEB: TIA Portal Test Suite Advanced Style Guide Checker ruleset schema & automation in TIA Portal V20/V21]`

## Output Format
Return a structured Markdown Audit Report:
1. **Verdict:** `PASS` / `PASS WITH RECOMMENDATIONS` / `BLOCKED FOR SAT`.
2. **Summary Counts** by severity (`Tier 1 Safety Blocker`, `Release Blocker`, `Rule Violation`, `Recommendation`).
3. **Findings Table:** `File/Block`, `Line/Symbol`, `Rule ID` (`SAF-*`/`PLC-*`/`HMI-*`/`CC*`), `Tier`, `Severity`, `Finding`, `Proposed Fix`.
4. **Deviation Register:** Any justified rule exceptions requiring formal written approval.
