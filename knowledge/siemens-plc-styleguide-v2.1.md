# Siemens PLC Programming Style Guide V2.1.0 Reference

**Source:** `docs/81318674_Programming_Styleguide_DOC_V2_1_0_en.pdf` (Entry-ID `81318674`, V2.1.0, 04/2025).
**Scope:** IEC 61131-3 (SCL, LAD, FBD, S7-GRAPH, CFC, CEM) for SIMATIC S7-1200 / S7-1500 in TIA Portal.

---

## 1. TIA Portal Environment & Globalization (`ES`, `GL`)
- `ES001` (Rule): UI language set to English.
- `ES002` (Rule): Mnemonics set to International.
- `ES003` (Rec): Non-proportional font in editors.
- `ES004` (Rule): Smart indentation with **2 spaces**.
- `ES005` (Rule): Symbolic representation of operands.
- `ES006` (Rule): IEC-conformant programming enabled.
- `ES007` (Rule): Explicit data access via HMI / OPC UA / Web API (disabled by default on new tags).
- `ES008` (Rule): Automatic ENO evaluation enabled.
- `ES009` (Rule): Automatic evaluation of Array boundaries enabled.
- `GL001`–`GL003` (Rules): Consistent language; editing and reference language set to `English (United States)`; supply texts in all active project languages.

---

## 2. Developer Header, Library Prefixes & Formatting (`NF003`, `NF004`, `NF014`)
Include in every SCL block inside `REGION Description header`:

```scl
REGION Description header
  //=======================================================================
  // (C)Copyright <Company> <Year of first release> - <Year of last change>
  //-----------------------------------------------------------------------
  // Title:             <Title of this block>
  // Comment/Function:  <Function implemented in this block>
  // Library/Family:    <Library or functional family>
  // Author:            <Department / person in charge / contact>
  // Tested on System:  <CPU model and FW version>
  // Engineering:       TIA Portal <SW version>
  // Restrictions:      <OB types, call constraints, etc.>
  // Requirements:      <Hardware, technological packages, etc.>
  //-----------------------------------------------------------------------
  // Change log table:
  // Version     | Date       | Expert in charge | Changes applied
  //-------------|------------|------------------|-------------------------
  // 001.000.000 | yyyy-mm-dd | <name>           | First released version
  //=======================================================================
END_REGION Description header
```

Other key formatting & library rules:
- **`NF004` (Rule — Library Prefixes for ALL Elements):** Library identifier starts with `L` (total ≤ 8 chars, e.g., `LExample`). **Every** type and master copy in the library carries the `LExample_` prefix:
  - Blocks (`FB`/`FC`/`OB`), Global DBs, PLC Tag Tables, Alarm Text Lists: `LExample_<Name>`
  - **PLC Data Types (UDTs):** `LExample_type<Name>`
  - **Named Value Data Types (NVTs):** `LExample_nvt<Name>`
  - **Internal / unpublished library elements (`NF007`):** `LExample_Unpub<Name>`, `LExample_unpubType<Name>`, `LExample_unpubNvt<Name>`
  - **Global library constants:** `LEXAMPLE_<NAME>` (`LEXAMPLE_STATUS_*`, `LEXAMPLE_ERR_*`/`LEXAMPLE_ERROR_*`, `LEXAMPLE_WARN_*`/`LEXAMPLE_WARNING_*`)
  - *(Standalone example/demo blocks showing how to use the library do not require the prefix.)*
- **`NF012` (Rule):** Initialize values in matching literal format.
- **`NF013` (Rec):** Hide optional formal parameters.
- **`NF014` (Rule — Meaningful SCL Formatting):**
  1. Prefer line comments `//` (never leave dead commented-out code).
  2. Use spaces before and after operators.
  3. **Always enclose relational/comparison expressions in parentheses `()`** (see `CC028`), e.g., `(#tempPositionAct > #MIN_POS)`.
  4. Separate conditions (`THEN`, `ELSE`, `CASE`, `FOR`, `WHILE`) from instructions with a line break.
  5. **Multi-line `IF`/`ELSIF` conditions (see `CC029`):** Indent continuation lines by 2 spaces, place logical operators (`AND`, `OR`, `XOR`) **at the beginning of each continuation line**, place `THEN` on its own line aligned with `IF`, and format parenthesized multi-condition groups `(...)` across new lines with closing `)` on its own line.

---

## 3. Reusability, Allocation & Security (`RU`, `AL`, `SE`)
- `RU001` (Rec): Enable support for different target systems (virtual PLC / simulation — note know-how protection trade-off).
- `RU003` (Rule): Keep only **released** library types in released projects.
- `RU004` (Rule): Use only local variables inside reusable blocks (no direct global DB accesses).
- `RU005` (Rule): Use symbolic constants (`UPPER_SNAKE_CASE`).
- `RU006` (Rule): Program fully symbolically.
- `RU007` (Rec): Program independently from hardware.
- `RU008` (Rec): Use block templates (e.g., LGF templates).
- `AL001` (Rule): Use multi-instances (`inst*`) instead of single instances.
- `AL002` (Rec): Define array boundaries from `0` to a named constant.
- `AL003` (Rule/Rec): Declare flexible array parameters as `ARRAY[*]`.
- `AL004` (Rule): Specify the required `String[n]` length on memory-allocating declarations (`UDT` members, `DB` elements, `VAR_TEMP`, and `FB` `VAR_INPUT`/`VAR_OUTPUT`/`VAR`) to avoid unbounded default 254-byte strings where unnecessary. **TIA Portal compiler rule:** formal `String`/`WString` parameters on an **`FC`** (`VAR_INPUT`, `VAR_OUTPUT`, `VAR_IN_OUT`) MUST omit `[n]` (unsized `String`/`WString`) because TIA Portal passes them by reference and rejects length specifiers on `FC` interfaces.
- `SE001` (Rule): Validate actual input values before processing.
- `SE002` (Rule): Initialize all temporary variables (`temp*`) before reading.
- `SE003` (Rule): Handle `ENO` on instructions that can fail or overflow.
- `SE004` (Rule): Enable HMI / OPC UA / Web API access selectively per tag.
- `SE005` (Rule): Evaluate error/status codes returned by called system functions and sub-blocks.
- `SE006` (Rule): Implement Error OBs with meaningful evaluation logic.
- `SE007` (Rule): Compare `Real` / `LReal` values using tolerance ranges, never exact `=`.

---

## 4. Design & Architecture (`DA`) — PLCopen & Status Codes
- `DA001` (Rule): Structure and group projects/libraries logically (folders, Software Units, `REGION`s).
- `DA002` (Rec): Choose the appropriate IEC 61131-3 language per task.
- `DA003` (Rule): Set/evaluate block properties (optimized block access, IEC check, etc.).
- `DA004` (Rule): Use PLC Data Types (`type*`).
- `DA005` (Rule): Exchange data only via formal parameters.
- `DA006` (Rule): Access static variables (`stat*`) only from within their owning block.
- `DA007` (Rec): Group formal parameters logically.
- `DA008` (Rule): Write each `Output` parameter only once per scan.
- `DA009` (Rule): Keep only used code and elements in released projects.
- `DA010`–`DA013` (Rules): Develop multi-cycle asynchronous blocks per **PLCopen**:
  - **Continuous execution (`DA011`):** `enable : Bool` (level-triggered) → `valid : Bool`, `busy : Bool`, `error : Bool`, `status : Word` (+ optional `diagnostics`). Clear `diagnostics` on new rising edge of `enable`.
  - **Single-shot execution (`DA012`):** `execute : Bool` (rising-edge triggered) → `done : Bool`, `busy : Bool`, `error : Bool`, `status : Word` (+ optional `diagnostics`).
- `DA016` (Rec): Prefer `CASE` over long `ELSIF` chains.
- `DA017` (Rule): Always include an `ELSE` branch in every `CASE`.
- `DA018` (Rec): Avoid `Jump` and `Label`.
- `DA019` (Rec): Use Named Value Data Types (`nvt*`) for states and status/error enumerations.

### Standardized `status` Value Ranges (`DA014`)

| Range (`Word`) | Meaning |
| :--- | :--- |
| `16#0000` | Command finished, no warnings, no further details |
| `16#0001` .. `16#0FFF` | Command finished with further details |
| `16#7000` | No command in execution (initial value) |
| `16#7001` | First call after new command (rising edge on `execute`/`enable`) |
| `16#7002` | Follow-up call during active execution (no further details) |
| `16#7003` .. `16#7FFF` | Follow-up call with details / warnings not halting execution |
| `16#8001` .. `16#81FF` | Error: Wrong operation of the function block |
| `16#8200` .. `16#83FF` | Error: Wrong parameterization |
| `16#8400` .. `16#85FF` | Error: External execution error (e.g., bad I/O, axis not homed) |
| `16#8600` .. `16#87FF` | Error: Internal error during execution (e.g., system call failure) |
| `16#8800` .. `16#8FFF` | Reserved |
| `16#9000` .. `16#FFFF` | User-defined error classes |

### Diagnostics Structure (`DA015`)
Minimal `typeDiagnostics` fields:
- `status : Word` — current block status/error code
- `subfunctionStatus : DWord` (or `Word`) — status returned by failed sub-block / system instruction
- `stateNumber : DInt` — internal state machine step where the error occurred
- *(Extended optional fields: `timestamp`, `additionalValue1`, ...)*

---

## 5. Performance Recommendations (`PE001`–`PE017`)
- `PE001`: Deactivate *"Create extended status info"*.
- `PE002`: Avoid *"Set in IDB"* on formal parameters.
- `PE003`: Pass structured parameters by reference (`InOut`).
- `PE004`: **Avoid formal parameters of type `Variant`** (supersedes 2018 Guideline V1.6 Ch. 7).
- `PE005`: Avoid generic `mode` parameter multiplexing unrelated behaviors in one block.
- `PE006` / `PE007`: Prefer `temp*` for scratch data; declare important online-diagnostic test values as `stat*`.
- `PE008`: Declare loop control and array index variables as **`DInt`**.
- `PE009`: Avoid repeated indexing with the same calculated index — cache in a `temp*` variable.
- `PE010`: Use slice access (`#tempWord.%X0`) instead of bit masking.
- `PE011` / `PE012`: Simplify `IF`/`ELSE` expressions; sort `IF`/`ELSIF` branches by most-likely first.
- `PE013` / `PE014`: Avoid memory-intense and runtime-intense instructions inside tight cyclic paths.
- `PE015`: Use SCL/LAD/FBD for time-critical paths.
- `PE016`: Verify minimum cycle-time configuration.
- `PLC-PE017`: Avoid multiple reads/writes to the same I/O or Technology Object (TO) variable per cycle (copy once to local `temp*`).
