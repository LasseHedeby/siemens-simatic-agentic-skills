---
name: simatic-safety-review
description: >-
  Designs and reviews STEP 7 Safety (SIMATIC Safety Integrated) fail-safe PLC
  structures, Standard-to-Safety coupling DBs, HMI-to-Safety signal handling,
  F-I/O passivation/reintegration, and F-CPU STOP / data-corruption risks per
  Siemens Safety Guideline V1.6 (109750255, Tier 1 authority). Use when planning
  or reviewing F-CPU programs or safety interfaces. Do NOT use for standard
  non-safety PLC logic, HMI styling, or issuing formal SIL/PL safety certification
  (certified human safety engineer required).
---

# SIMATIC Safety Design & Review

> [!CAUTION]
> **Mandatory Human Approval Gate:** Any proposed change to F-blocks, F-DBs,
> Standard↔Safety coupling DBs, `_TESTING_SAFETY`, or F-I/O reintegration MUST be
> reviewed and explicitly approved by a qualified human safety engineer before
> implementation or download.

## Prerequisites
Read [siemens-safety-v1.6.md](../../../knowledge/siemens-safety-v1.6.md).

## Resources & Reference Examples
- Fill-in Safety Review & Sign-Off Checklist: [safety-review-checklist.md](./resources/safety-review-checklist.md)
- Standard-side Standard↔Safety Coupling Example: [standard-safety-coupling.scl](./examples/standard-safety-coupling.scl)

## Optional TIA Portal MCP Inspection (Read-Only)
When `simatic-tiaportal` MCP tools are connected, you may use **read-only** tools (`GetSoftwareTree`, `GetSourceBlock`, `GetCrossReferences`) to inspect coupling DBs, F-block call hierarchy, and tag attributes. **NEVER** invoke write/import/delete MCP tools on fail-safe F-blocks, F-DBs, or Safety Unit settings without explicit sign-off from a qualified human safety engineer (`AGENTS.md` Gate 1).

> **Openness API Limitation:** Siemens TIA Portal Openness prohibits downloading fail-safe (`S7-1500F` / `S7-1200F`) data via API (even to PLCSIM Advanced). Automated Openness/PLCSIM unit-test builds for standard blocks must target a non-F CPU (or disable F-activation on the disposable test template); F-program downloads must be executed manually in TIA Portal UI.

## Workflow
1. **Verify F-Architecture & Structure:**
   - Check F-CPU sizing, PROFIsafe communication time, and safety response time assumptions (Safety V1.6 Sec. 2.1).
   - Check Safety Unit eligibility (TIA V18+, S7-1500 FW V2.6+, Sec. 3.1.2) and verify F-call depth does not exceed **8 call levels** (Sec. 3.1.3).
   - Verify Main Safety follows the 7-step call sequence (Sec. 3.1.4):
     1. Receive F-CPU-to-F-CPU comm
     2. Error ack / F-module & F-channel reintegration
     3. Sensor evaluation
     4. Operating mode evaluation
     5. Safety logic / calculations
     6. Safe actuator control
     7. Send F-CPU-to-F-CPU comm
   - Confirm closed-circuit release naming (Sec. 3.2) and F-compliant PLC data types (Sec. 3.1.5).
2. **Audit Standard ↔ Safety & HMI Data Exchange (Sec. 3.7):**
   - Require dedicated Standard→Safety and Safety→Standard coupling DBs per F-runtime group (published if using Safety Units).
   - Confirm HMI signals are NEVER written directly to F-data or mutated asynchronously during F-runtime execution; enforce controlled standard-program handshakes outside F-interruption windows.
   - Verify any non-safe inputs used in F-logic are backed by the machine risk assessment (Sec. 3.7.5).
3. **Audit F-Signatures, Operational Switching & Reintegration (Sec. 3.8–3.10):**
   - Verify operational switching outputs reset properly on safety trip (Sec. 3.9).
   - Verify passivation status (`PASS_OUT`, `QBAD`) is evaluated and surfaced to standard diagnostics (Sec. 3.10.1).
   - Flag any **automatic reintegration (`ACK_REI`)** as a mandatory risk-assessment approval item (Sec. 3.10.2).
4. **Run Data-Corruption, STOP-Prevention & Optimization Checklist (Sec. 4.1–4.2):**
   - [ ] *"Writable from HMI/OPC UA"* disabled on ALL fail-safe tags in every OB, FB, FC, and DB.
   - [ ] `ENO` interconnected (with safe substitute values) on all F-math instructions (`ADD`, `SUB`, `MUL`, `DIV`, `NEG`, `ABS`, `DWORD_TO_WORD`).
   - [ ] Zero standard-program or pointer writes to F-data areas.
   - [ ] Jumps avoided in F-code; binary state machines used instead (Sec. 4.1.1).
   - [ ] Safety timer blocks (`EV1oo2DI`, `TWO_H_EN`, `ACK_OP`, `ESTOP1`, `FDBACK`, `MUT_P`, `TOF`, `TON`, `TP`) minimized; multi-instances used where appropriate (Sec. 4.1.2–4.1.3).
   - [ ] Any `_TESTING_SAFETY` DB (`CC026`) explicitly approved by a safety engineer, strictly isolated from `_TESTING`, non-writable via HMI/OPC UA, and scheduled for mandatory deletion before SAT.
   - `[VERIFY ON WEB: Siemens Entry-ID 109750255 newer edition beyond V1.6 (07/2024) and STEP 7 Safety V20/V21 / S7-1200 G2 Fail-Safe updates]`

## Output Format
Produce a **Safety Review Report** containing:
1. Risk Summary (`BLOCKER / STOP-RISK`, `SAFETY-APPROVAL-REQUIRED`, `OPTIMIZATION`).
2. Checklist Table mapped to Safety V1.6 section numbers (`SAF-*`).
3. Explicit Human Safety-Engineer Sign-Off Items.
