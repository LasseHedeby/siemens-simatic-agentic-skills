---
description: Core non-negotiable Siemens SIMATIC S7-1200/1500, STEP 7 Safety, WinCC Unified HMI, and SCL Clean Code workspace rules and approval gates.
---

# SIMATIC Engineering Workspace Rules

## 1. Authority & Conflict Precedence (Highest → Lowest)
Whenever two documents disagree, the higher tier ALWAYS wins:
1. **Tier 1 — Functional Safety & Statutory Standards:** IEC 61508 / ISO 13849, *SIMATIC Safety – Configuring and Programming*, and `docs/109750255_Programming-Guideline-Safety_DOC_V1_6_en.pdf` (V1.6, 07/2024).
2. **Tier 2 — Official Siemens Style Guides:**
   - `docs/81318674_Programming_Styleguide_DOC_V2_1_0_en.pdf` (V2.1.0, 04/2025) for PLC / IEC 61131-3.
   - `docs/81318674_HMI_Styleguide_DOC_v10_en.pdf` (V1.0, 03/2023) for SIMATIC WinCC Unified.
3. **Tier 3 — Official Siemens Architecture Guideline:** `docs/81318674_Programming_guideline_DOC_v16_en.pdf` (V1.6, 12/2018), except where superseded by Tier 1 (Safety V1.6 supersedes Ch. 5) or Tier 2 (`PLC-PE004` supersedes `VARIANT` formal parameters).
4. **Tier 4 — SIMATIC PLC Clean Code Guidelines:** `docs/Clean-Code.md` (V1.1, `CC001`–`CC032`). Lowest priority on any conflict with Tiers 1–3.

## 2. Non-Negotiable Engineering Constraints
- **Language (`PLC-GL001`–`GL002`, `PLC-NF001`, `CC001`):** All identifiers, block names, variables, comments, and reference texts MUST be exclusively English (US); supply HMI texts in all active project languages (`HMI-GL003`).
- **Naming & Prefixes (`PLC-NF004`–`NF008`, `HMI-NF005`–`NF007`, `CC002`–`CC004`):**
  - TIA objects (Blocks, Global DBs, Software Units, TOs, Tag Tables, HMI Screens/Faceplates): `UpperCamelCase`. Never use legacy `FB_`/`FC_`/`DB_` prefixes (`CC002`). Library prefix `L<Name>_` (≤ 8 chars incl. `L`, `PLC-NF004`, `HMI-NF004`) applies to **every** library element — blocks, DBs, tag tables, alarm lists, **UDTs (`L<Name>_type*`)**, **NVTs (`L<Name>_nvt*`)**, unpublished elements (`L<Name>_Unpub*`, `L<Name>_unpubType*`, `L<Name>_unpubNvt*`), global constants (`L<NAME>_*`), and HMI library types/faceplates/screens/scripts (excluding standalone usage examples). At most 3 `_` for specialization.
  - Code elements (variables, DB elements, formal parameters, UDTs, NVTs, HMI tags/elements): `lowerCamelCase`.
  - PLC prefixes (`PLC-NF007`): formal parameters unprefixed; internal statics `stat*`; external-interface statics `ext*`; temporaries `temp*`; multi/parameter instances `inst*`; single-instance DBs `Inst*`; UDT declarations `type*`; NVT declarations `nvt*`; internal library elements `unpub*`.
  - Constants & NVT members (`PLC-NF008`): `UPPER_SNAKE_CASE`.
  - **No Hungarian data-type prefixes** (`bo`, `r32`, `i16`, `ibo`) and **no negative Boolean names** (`CC004`).
  - Use consistent verbs (`Get`, `Set`, `Calculate`, `Reset`, `Convert`) and symmetric opposing pairs (`start`/`stop`, `minimum`/`maximum`, `extend`/`retract`, `open`/`close`) per `CC003`.
- **No Marker Memory (`CC005`, Guideline Ch. 4.2):** Legacy `%M`/`%MB`/`%MW`/`%MD` memory is prohibited; use optimized Global DBs and local block interfaces only.
- **Symbolic & Optimized Programming (`PLC-ES005`, `PLC-RU006`, `PLC-DA003`):** Program fully symbolically with optimized block access unless a documented external protocol requires non-optimized layout.
- **No Magic Numbers (`PLC-RU005`, `CC006`):** Declare `UPPER_SNAKE_CASE` constants or Named Value Data Types (`nvt*`, `PLC-DA019`) instead of bare literals without self-evident context.
- **Defensive & Deterministic SCL (`PLC-SE001`–`SE007`, `PLC-DA008`, `PLC-DA017`, `CC011`, `CC014`–`CC020`, `CC024`):**
  - Keep `FC`s pure — no hidden global DB or I/O side effects (`CC011`); validate preconditions with fail-fast guard clauses and early `RETURN` (setting all outputs before returning; never bypass unconditional `FB` timers/edge detectors or output mapping, `CC032`); extract complex nested conditionals into pure helper `FC`s (`CC031`).
  - Call timers (`TON`/`TOF`/`TP`) and edge detectors (`R_TRIG`/`F_TRIG`) unconditionally every scan (`CC015`).
  - Initialize `temp*` variables before read (`PLC-SE002`), prevent sticky outputs, and write each `VAR_OUTPUT` once per scan (`PLC-DA008`, `CC016`).
  - Guard dynamic array accesses with `LOWER_BOUND`/`UPPER_BOUND` (`CC019`), guard `WHILE`/`REPEAT` loops with `MAX_ITERATIONS` (`CC017`), guard `Real`/`LReal` divisions and compare with tolerance bands (`PLC-SE007`, `CC018`), include `ELSE` in every `CASE` (`PLC-DA017`), and use direct Boolean evaluation (`CC014`).
  - Never inspect another block's internal sequence step numbers externally (`PLC-DA006`, `CC024`).
  - Implement all machine-specific logic and sequences exclusively with `CASE` (with mandatory `ELSE`); reserve sequential `IF ... THEN` state machines strictly for self-contained reusable code, functions, and library elements (`CC030`).
- **SCL Formatting & Structure (`PLC-ES004`, `PLC-NF003`, `PLC-NF014`, `CC021`–`CC022`, `CC028`–`CC029`):** Use 2-space indentation, `NF003` `REGION Description header`, named `REGION ... END_REGION` sections, *why*-focused comments, zero commented-out dead code, and pure 7-bit ASCII in `.scl`/`.udt`/`.db` files (`TIA-ASCII`; omit `[n]` on `FC` formal `String`/`WString` parameters per `TIA-FC-STR`). Always encapsulate comparison/relational expressions (`=`, `<>`, `<`, `<=`, `>`, `>=`) in parentheses `()` (`CC028`). For multi-condition `IF`/`ELSIF` statements, put each condition on a new line with the logical operator (`AND`, `OR`, `XOR`) first on every continuation line, place `THEN` on its own line aligned with `IF`, and place parenthesized multi-condition groups `(...)` on new lines (`CC029`).
- **Standard vs. Safety Isolation (Tier 1 Safety V1.6 Sec. 3.7 & 4.2):**
  - Never write directly from standard logic or HMI/OPC UA to fail-safe tags; disable *"Writable from HMI/OPC UA"* on all F-tags.
  - Exchange Standard↔Safety data only through dedicated per-runtime-group coupling DBs (published when using Safety Units).
  - Interconnect `ENO` on all F-math instructions (`ADD`, `SUB`, `MUL`, `DIV`, `NEG`, `ABS`, `DWORD_TO_WORD`) to prevent F-CPU STOP.
- **Commissioning & Release Hygiene (`PLC-RU003`, `PLC-RU004`, `PLC-DA005`, `PLC-DA009`, `HMI-DA009`, `CC026`–`CC027`):**
  - Reusable/library blocks MUST NOT access global DBs (including `_TESTING`).
  - Temporary project-level overrides MUST use `// TODO YYYY-MM-DD XXX: <action>` paired with `_TESTING` (or safety-approved `_TESTING_SAFETY`), and ALL test DBs, TODOs, unreleased library types, and unused elements MUST be removed before SAT.
  - Preserve original names/prefixes (`LGF_`, `LAxisCtrl_`, etc.) on released Siemens or third-party libraries.

## 3. Mandatory Human Approval Gates
STOP and obtain explicit user approval before:
1. **Any Fail-Safe (F-Program) Change:** Generating, modifying, or approving F-FB/F-FC/F-DB logic, F-runtime group settings, Standard↔Safety coupling DBs, `_TESTING_SAFETY` overrides, or automatic F-I/O reintegration (`ACK_REI`). The agent cannot certify SIL/PL functional safety.
2. **Any Rule Deviation:** Violating any mandatory rule (`Rule`) — deviations require documented justification and formal written approval (Style Guide Sec. 1.5).
3. **Destructive / Release-Gate Actions:** Deleting `_TESTING`/`_TESTING_SAFETY` DBs, clearing `TODO` overrides, modifying `./docs/`, or invoking external TIA Openness / VCI / live hardware tools.

## 4. Communication & Verification Standards
- Cite namespaced rule IDs (`SAF-*`, `PLC-*`, `HMI-*`, `CC*`) in all reviews, audits, and design justifications.
- Never fabricate Siemens instruction signatures, TIA Portal menu paths, or version-specific limits; flag unverified version facts with `[VERIFY ON WEB: <topic>]`.
- Keep `./docs/` read-only unless the user explicitly asks to update `docs/Clean-Code.md`.
- **Third-Party Licensing & Binary Hygiene:** Never commit copyrighted vendor manuals (`docs/*.pdf`) or proprietary Siemens/third-party DLLs or binaries to Git — link to official SIOS Entry-IDs or upstream repos instead. Before integrating any external open-source tool (e.g., MCP servers, proxies), verify its verbatim `LICENSE` file and include explicit copyright/license attribution in documentation.
- **No Personal / PoC Secrets in Tracked Files:** Never commit personal hostnames, local LAN IPs, OS usernames, or PoC test tokens/passwords into tracked code, docs, or examples — always use neutral placeholders (`*.example.local`, RFC-5737 `192.0.2.x`, `<strong-auth-token>`).
