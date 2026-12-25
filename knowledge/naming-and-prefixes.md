# Naming, Casing & Prefix Reference

Distilled from **Siemens Programming Style Guide V2.1.0** (`81318674`), **WinCC Unified HMI Style Guide V1.0** (`81318674`), and **SIMATIC PLC Clean Code Guidelines V1.0** (`docs/Clean-Code.md`).

---

## 1. General Rules
- **Language (`GL001`–`GL002`, `NF001`, `CC001`):** English (US) exclusively for all identifiers, block names, comments, and reference texts.
- **Character Set (`NF009`):** ASCII alphanumeric (`A-Z`, `a-z`, `0-9`); underscores (`_`) permitted only in constants (`UPPER_SNAKE_CASE`), after library prefixes (`L<Name>_`), and sparingly (≤ 3) for object specialization (`GetAxisData_PosAxis`).
- **Length & Abbreviations (`NF010`–`NF011`, `CC002`):** Keep single identifiers concise (recommended ≤ 24 characters), max 1 standard abbreviation per identifier, no undocumented custom abbreviations, no trailing differentiation numbers (`MotorControl1`), and no vague placeholders (`Block1`, `MyFB`, `Test`).
- **No Block-Type Prefixes (`CC002`):** Never use `FB_`, `FC_`, `DB_`, `FB`, `FC`, or `DB` prefixes on block names.
- **No Hungarian Data-Type Prefixes (`NF007`):** Never prefix variables with `bo`, `r32`, `i16`, `dw`, `str`, `ibo`, etc.

---

## 2. PLC Casing & Prefix Matrix (`PLC-NF004`–`NF008`)

> **Library Prefix Scope (`PLC-NF004`, `HMI-NF004`):** The library prefix `L<Name>_` (max 8 chars including `L`) applies to **all types and master copies inside a library** — not just FBs/FCs, but also Global DBs, PLC Data Types (**UDTs**: `LExample_type<Name>`), Named Value Data Types (**NVTs**: `LExample_nvt<Name>`), Tag Tables, Alarm Text Lists, Global Constants (`LEXAMPLE_<NAME>`), unpublished internal elements (`LExample_Unpub*` / `LExample_unpubType*` / `LExample_unpubNvt*`), and all WinCC Unified HMI library elements (`LExample_<Screen/Faceplate/Script>`, `LExample_type<HmiUdt/Graphic>`). Only standalone demo/example blocks illustrating library usage omit the prefix.

| Element Type | Casing | Required Prefix | Example |
| :--- | :--- | :--- | :--- |
| Library & main library subfolder | `UpperCamelCase` | `L` (total ≤ 8 chars) | `LGF`, `LCom`, `LExample` |
| Library block / DB / Tag Table / Alarm Text List | `UpperCamelCase` | `L<Name>_` | `LExample_MotorControl`, `LGF_AverageAndDeviation` |
| Library PLC Data Type (UDT) declaration | `UpperCamelCase` + `lowerCamelCase` | `L<Name>_type` | `LExample_typeDiagnostics`, `LExample_typeDriveCmd` |
| Library Named Value Data Type (NVT) declaration | `UpperCamelCase` + `lowerCamelCase` | `L<Name>_nvt` | `LExample_nvtStates` |
| Library internal / unpublished block | `UpperCamelCase` | `L<Name>_Unpub` | `LExample_UnpubHelper` |
| Library internal / unpublished UDT / NVT | `UpperCamelCase` + `lowerCamelCase` | `L<Name>_unpubType` / `L<Name>_unpubNvt` | `LExample_unpubTypeConfig`, `LExample_unpubNvtMode` |
| Library global constants (status / error / warning) | `UPPER_SNAKE_CASE` | `L<NAME>_` | `LEXAMPLE_MAX_ITEMS`, `LEXAMPLE_STATUS_OK`, `LEXAMPLE_ERR_TIMEOUT`, `LEXAMPLE_WARN_LIMIT` |
| Program Block (FB, FC, OB), Software Unit, TO, Tag Table, Watch/Force Table | `UpperCamelCase` | *(none)* | `MotorControlInfeed`, `RecipeParameters` |
| Global DB | `UpperCamelCase` | *(none)* | `ReleaseSignals` |
| Elements inside Global DB / UDT / STRUCT | `lowerCamelCase` | *(none)* | `powerBusReady`, `stateNumber` |
| Formal parameters (`Input`, `Output`, `InOut`) | `lowerCamelCase` | *(none)* | `enable`, `conveyorAxis`, `error` |
| PLC tags | `lowerCamelCase` | *(none)* | `lightBarrierLeft` |
| Temporary variables (`Temp`) | `lowerCamelCase` | `temp` | `tempIndex`, `tempScaledPressure` |
| Static internal variables (`Static`) | `lowerCamelCase` | `stat` | `statStep`, `statCycleCounter` |
| Static external-interface variables (`Static` for HMI/MES) | `lowerCamelCase` | `ext` | `extInterface`, `extOperatorCommand` |
| Multi-instance & parameter instances | `lowerCamelCase` | `inst` | `instWatchdogTimer`, `instConveyorDrive` |
| Single-instance DB | `UpperCamelCase` | `Inst` | `InstConveyorFeed` |
| PLC Data Type (UDT) declaration | `lowerCamelCase` | `type` | `typeDiagnostics`, `typeDriveCommand` |
| Named Value Data Type (NVT) declaration | `lowerCamelCase` | `nvt` | `nvtStates`, `nvtLoadStep` |
| Internal / unpublished library elements | `Upper`/`lowerCamelCase` | `Unpub` / `unpub` | `Lib_UnpubHelper`, `Lib_unpubTypeData` |
| Constants (local, global) & NVT members | `UPPER_SNAKE_CASE` | *(none; `STATUS_`/`ERR_` for codes)* | `MAX_BELTS`, `ERR_OVERTEMPERATURE` |

> **Notes (`NF007`):**
> - Data blocks derived from a UDT do **not** get `Inst` or `type` prefixes.
> - Variables of a UDT or NVT type do **not** carry `type`/`nvt` prefixes; only the type declaration does.

---

## 3. Clean Code Semantic Conventions (`CC003`–`CC004`)

- **Positive Booleans Only (`CC004`):** Use positive names (`isReady`, `isDoorClosed`, `isDriveEnabled`); avoid `isNotReady`, `disableDrive`, `noError`.
- **Boolean Patterns:** Prefix helping verbs `is*`, `has*`, `can*` or clear state adjectives (`conveyorRunning`, `mutingActive`).
- **Data / Measurements:** Nouns or noun phrases (`actualVelocity`, `cycleCounter`, `targetTemperature`).
- **Commands / Triggers:** Active verb + noun (`enableConveyor`, `resetAlarm`, `extendActuator`).
- **Symmetric Opposing Pairs:**
  - `start` / `stop`
  - `minimum` / `maximum`
  - `extend` / `retract`
  - `open` / `close`
- **Standardized Verbs ("One Word per Concept"):**
  - `Get` (retrieve value — not `Fetch`/`Retrieve`/`Read`)
  - `Set` (write parameter — not `Write`/`Update`/`Change`)
  - `Calculate` (math derivation — not `Compute`/`Determine`)
  - `Reset` (clear state/alarm/counter — not `Clear`/`Zero`/`Acknowledge`)
  - `Convert` (type/unit conversion — not `Change`/`Alter`/`Shift`)

---

## 4. WinCC Unified HMI Casing & Core Prefixes (`HMI-NF005`–`NF007`)

- **HMI Objects (`UpperCamelCase`):** Screens, Faceplates, HMI tag tables, Text/Graphic lists, Graphics, Dynamic SVGs, Global Scripts, Scheduled tasks, Parameter set types, Logs, Layers, Custom Controls.
- **HMI Code Elements (`lowerCamelCase`):** Tags, HMI data types, Faceplate/Graphic containers & interfaces, screen elements.
- **Core Prefixes:** External PLC tags (no prefix), system-wide HMI tags (`srv*`), faceplate containers (`inst*`), graphic containers (`gfxInst*`), graphic types & HMI UDTs (`type*`). Inside an HMI library (`HMI-NF004`), **every** library element carries `L<Name>_`, including Faceplates (`LExample_MotorFaceplate`), Screens, Global Scripts, HMI UDTs (`LExample_typeDiagnostic`), and Graphic types (`LExample_typeMotorIcon`). See [siemens-hmi-unified-v1.0.md](./siemens-hmi-unified-v1.0.md) for the complete screen-element and faceplate-property prefix tables.
