---
name: simatic-scl-author
description: >-
  Authors or refactors SIMATIC S7-1200/1500 SCL Function Blocks (FB), Functions (FC),
  Global DBs, UDTs, NVTs, and sequence state machines following Siemens Programming
  Style Guide V2.1.0 (Tier 2 authority) and SIMATIC PLC Clean Code Guidelines V1.1
  (CC001-CC032). Use when creating, refactoring, or templating TIA Portal SCL code.
  Do NOT use for fail-safe F-LAD/F-FBD safety blocks, WinCC Unified JavaScript scripts,
  or legacy S7-300/400 STL/AWL code.
---

# SIMATIC SCL Author

## Prerequisites
Read before authoring:
- [siemens-plc-styleguide-v2.1.md](../../../knowledge/siemens-plc-styleguide-v2.1.md)
- [naming-and-prefixes.md](../../../knowledge/naming-and-prefixes.md)
- [Clean-Code.md](../../../docs/Clean-Code.md) (for full SCL `CC001`–`CC032` patterns)

## Starter Templates (`./resources/`)
Start from the matching verified template when scaffolding new blocks:
- Single-shot PLCopen `execute` FB: [fb-plcopen-execute.scl](./resources/fb-plcopen-execute.scl)
- Continuous PLCopen `enable` FB: [fb-plcopen-enable.scl](./resources/fb-plcopen-enable.scl)
- Clean-Code state-machine sequence FB: [fb-sequence-template.scl](./resources/fb-sequence-template.scl)
- Pure `ARRAY[*]` computation FC: [fc-pure-template.scl](./resources/fc-pure-template.scl)

## Dual Mode: Source Files vs. Optional TIA Portal MCP
- **File Mode (default):** Read and write local `.scl` / `.s7dcl` / `.udt` / `.db` source files directly.
- **TIA Portal MCP Mode (optional, when `simatic-tiaportal` MCP tools are connected):**
  - Read existing PLC structure and blocks with `GetState`, `GetSoftwareTree`, `GetSourceBlock`, and `GetSourceType`.
  - Author/refactor into the configured export folder (or present source for review).
  - **STOP for explicit user approval (`AGENTS.md` Gate 3)** before invoking any write/import/compile/save MCP tool (`TiaPushPreview` → `TiaPush`, `ImportPlcProgramChanges`, `Compile`, `SaveProject`). Note that `tiaportal-mcp` is read-only unless started with `--allow-write`.

## Workflow
1. **Confirm Block Scope, Purity & Interface Pattern:**
   - Enforce Single Responsibility (`CC009`), DRY (`CC010`), and concise block size (`CC012`, target ≤ 200 executable lines / ≤ 5–7 top-level `REGION`s).
   - Keep `FC`s strictly **pure** — no global DB or physical I/O reads/writes (`CC011`); use fail-fast guard clauses with early `RETURN` (assigning all outputs before returning, `CC032`) and encapsulate complex nested conditionals into pure helper `FC`s (`CC031`). Use an `FB` whenever persistent state is needed (and never early-`RETURN` past unconditional `FB` timers/edge detectors or output mapping).
   - Decouple business logic from physical hardware I/O (`CC008`, `PLC-RU007`) and group > 8–10 related scalar pins into UDTs (`type*`, `CC007`).
   - Select synchronous (`FC`/`FB`) vs. PLCopen asynchronous pattern (`PLC-DA010`–`DA013`):
     - Continuous async: `enable` → `valid`, `busy`, `error`, `status` (+ optional `diagnostics`).
     - Single-shot async: `execute` → `done`, `busy`, `error`, `status` (+ optional `diagnostics`).
   - Pass structured parameters via `InOut` (`PLC-PE003`), avoid `Variant` formal params (`PLC-PE004`), use `ARRAY[*]` (`PLC-AL003`), specify bounded `String[n]` lengths on `UDT`/`DB`/`VAR_TEMP`/`FB` declarations (`PLC-AL004`) while always using **unsized `String`/`WString` on `FC` formal parameters** (`VAR_INPUT`/`VAR_OUTPUT`/`VAR_IN_OUT`, required by TIA Portal), and keep reusable blocks free of global DB access (`PLC-RU004`, `PLC-DA005`).
2. **Apply Naming, Casing & Prefixes (Tier 2 Precedence):**
   - Block & Global DB names: `UpperCamelCase`, no `FB_`/`FC_`/`DB_` prefixes (`PLC-NF005`, `CC002`). For library elements (`PLC-NF004`), prefix **every** type and master copy with `L<Name>_` (≤ 8 chars incl. `L`), including blocks, DBs, **UDTs (`L<Name>_type*`)**, **NVTs (`L<Name>_nvt*`)**, unpublished elements (`L<Name>_Unpub*`, `L<Name>_unpubType*`, `L<Name>_unpubNvt*`), and global constants (`L<NAME>_*`).
   - Variables, DB elements, formal params: `lowerCamelCase`, zero Hungarian prefixes (`PLC-NF006`, `PLC-NF007`), zero negative Boolean names (`CC004`).
   - Prefixes (`PLC-NF007`): formal params unprefixed; internal statics `stat*`; external-interface statics `ext*`; temps `temp*`; multi/param instances `inst*`; single-instance DBs `Inst*`; UDT declarations `type*`; NVT declarations `nvt*`; internal library items `unpub*`.
   - Constants & NVT members: `UPPER_SNAKE_CASE` (`PLC-NF008`, `CC006`).
   - Clean Code semantics (`CC003`): positive Booleans (`is*`, `has*`, `can*`), noun measurements, verb-noun commands, symmetric pairs (`start`/`stop`, `minimum`/`maximum`, `extend`/`retract`, `open`/`close`), standardized verbs (`Get`, `Set`, `Calculate`, `Reset`, `Convert`).
3. **Structure & Implement Deterministic SCL:**
   - Start with `REGION Description header` (`PLC-NF003`) and structure all logic into named `REGION ... END_REGION` sections (`CC021`) with 2-space indentation (`PLC-ES004`).
   - **Conditional & expression formatting (`PLC-NF014`, `CC028`–`CC029`):**
     - Encapsulate every relational/comparison expression (`=`, `<>`, `<`, `<=`, `>`, `>=`) in parentheses `()` (`CC028`).
     - In multi-condition `IF`/`ELSIF` statements, put each condition on a new line with the logical operator (`AND`, `OR`, `XOR`) **first on every continuation line**, put `THEN` on its own line aligned with `IF`, and place parenthesized multi-condition groups `(...)` on new lines with closing `)` on its own line (`CC029`).
   - **Call all timers (`TON`/`TOF`/`TP`) and edge detectors (`R_TRIG`/`F_TRIG`) unconditionally every scan** in a dedicated `REGION` (`CC015`).
   - Initialize `temp*` and safe defaults at scan start (`PLC-SE002`), avoid sticky outputs, and assign each `VAR_OUTPUT` once in `REGION Output mapping` (`PLC-DA008`, `CC016`).
   - Keep nesting ≤ 3 levels (`CC013`); use direct Booleans (`CC014`); prefer `CASE` with mandatory `ELSE` (`PLC-DA016`, `PLC-DA017`); declare loop counters as `DInt` (`PLC-PE008`); use slice access over bit masking (`PLC-PE010`); copy I/O or TO tags once per scan (`PLC-PE017`).
   - For state machines (`CC023`–`CC025`, `CC030`, `PLC-DA019`): **always use `CASE` (with mandatory `ELSE`) for machine-specific logic and sequences**; reserve sequential `IF (#statStep = ...) THEN` state machines strictly for self-contained functions, library elements, and reusable FBs where multi-step same-scan progression is needed (with an explicit invalid-step guard). Declare step numbers as `UInt` (`0..65535`) using 1000-wide ranges in steps of 10 (`0–999` Idle/Init, `50000` Done, `60000–65000` Errors) in `nvt*` or `UPPER_SNAKE_CASE` constants; separate categories with empty `REGION ===== CATEGORY =====` / `END_REGION` dividers and wrap **every individual step** in its own `REGION <Step number> : <Descriptive step text>` block; keep a single `#statStep` mutation point; expose semantic status outputs so no external block ever inspects `#statStep`.
     - **TIA Portal SCL compiler notes:** Place `REGION ... END_REGION` **inside** `CASE` branches (never between `CASE ... OF` and a `#STEP_*:` label, which causes a syntax error; empty category dividers go at the top of the first branch or bottom of the preceding branch). When writing `#statStep : UInt` into `typeDiagnostics.stateNumber : DInt` (`PLC-DA015`), always convert explicitly via `UINT_TO_DINT(#statStep)` so IEC Check (`PLC-ES006`) passes.
   - Use `PLC-DA014` hex `status` ranges and `PLC-DA015` `typeDiagnostics` on async blocks.
4. **Defensive Guards & Comment Hygiene:**
   - Guard all dynamic array accesses with `LOWER_BOUND`/`UPPER_BOUND` (`CC019`); use explicit constant indices for semantic arrays (`CC020`).
   - Guard any `WHILE`/`REPEAT` loop with `MAX_ITERATIONS` (`CC017`).
   - Guard floating-point divisions (`ABS(#divisor) > #EPSILON`) and compare `Real`/`LReal` with tolerance bands (`PLC-SE007`, `CC018`).
   - Comment *why*, not *what*, leave zero commented-out dead code (`CC022`), and keep `.scl`/`.udt`/`.db` headers and comments strictly **7-bit ASCII** (`-`, `->`, `<=`, `>=`) so TIA Portal's Courier New editor and external source importer never render broken UTF-8 punctuation.
   - `[VERIFY ON WEB: TIA Portal V20/V21 SCL syntax additions and Named Value Data Type (NVT) support on S7-1200 / S7-1200 G2 vs. S7-1500]`

## Output Format
Provide import-ready TIA Portal SCL source (`FUNCTION_BLOCK`/`FUNCTION`/`TYPE`/`DATA_BLOCK` with `VAR_*` declarations, `NF003` `REGION Description header`, and named `REGION` sections) followed by a concise compliance summary citing applied rule IDs.

## Validation Checklist
- [ ] Tier 2 naming enforced: `inst*`/`Inst*`/`type*`/`nvt*`, `lowerCamelCase` DB elements, no Hungarian or `FB_`/`FC_`/`DB_` prefixes, no negative Booleans.
- [ ] Zero `%M` memory, zero magic numbers, zero `= TRUE`/`= FALSE`, zero `Variant` formal params, zero commented-out code.
- [ ] All timers/edge detectors called unconditionally (`CC015`); all `temp*` initialized; each `Output` written once (`CC016`).
- [ ] Dynamic arrays guarded (`CC019`), `WHILE`/`REPEAT` bounded (`CC017`), `Real`/`LReal` guarded (`CC018`), every `CASE` has `ELSE`, nesting ≤ 3.
- [ ] All comparisons parenthesized (`CC028`); multi-condition `IF`/`ELSIF` uses leading `AND`/`OR`/`XOR`, new lines for grouped `(...)`, and `THEN` on its own line (`CC029`).
- [ ] Unsized `String`/`WString` on `FC` formal parameters (`TIA-FC-STR`); pure 7-bit ASCII in `.scl`/`.udt`/`.db` headers and comments (`TIA-ASCII`).
