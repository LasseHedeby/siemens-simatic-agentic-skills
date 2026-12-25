# STEP 7 Safety Design & Review Checklist

**Authority:** Siemens *Programming Guideline Safety for SIMATIC S7-1200/1500* (`109750255`, V1.6, 07/2024) + *SIMATIC Safety – Configuring and Programming* (Tier 1).

| Project / Machine | F-CPU Model & FW | TIA / STEP 7 Safety Version | Safety Engineer Reviewer | Date |
| :--- | :--- | :--- | :--- | :--- |
| `<Project>` | `<CPU / FW>` | `<TIA Version>` | `<Name / Cert ID>` | `YYYY-MM-DD` |

---

## 1. Architecture & Structure (Sec. 2 & 3.1–3.6)
- [ ] **F-CPU Sizing (`SAF-2.1`):** F-runtime, PROFIsafe timing, and response time verified against the STEP 7 Response Time Table (`93839056`).
- [ ] **Safety Unit (`SAF-3.1.2`):** Safety Unit enabled (TIA V18+ / S7-1500 FW V2.6+) or documented reason for standard F-program grouping.
- [ ] **Call Hierarchy (`SAF-3.1.3`):** Maximum F-call depth strictly **≤ 8 call levels** (including F-FC chains).
- [ ] **7-Step Main Safety Call Order (`SAF-3.1.4`):**
  1. Receive F-CPU-to-F-CPU comm
  2. Error ack / F-module & F-channel reintegration
  3. Sensor evaluation
  4. Operating mode evaluation
  5. Safety logic & calculations
  6. Safe actuator control
  7. Send F-CPU-to-F-CPU comm
- [ ] **F-Compliant UDTs (`SAF-3.1.5`):** Structured interfaces use F-compliant PLC data types.
- [ ] **Closed-Circuit Release Naming (`SAF-3.2`):** Safety tags named for the release condition (`1` = safe/released, `0` = shutdown/tripped).

## 2. Standard ↔ Safety & HMI Data Exchange (Sec. 3.7)
- [ ] **Dedicated Coupling DBs (`SAF-3.7.1`–`3.7.3`):** Separate Standard→Safety and Safety→Standard coupling DBs per F-runtime group; published (green icon) when using Safety Units.
- [ ] **No Direct HMI Writes to Safety (`SAF-3.7.4`):** HMI commands pass through a standard-program buffer/handshake outside F-interruption windows (or `ACK_OP`), never directly into F-DBs or tags read asynchronously by F-logic.
- [ ] **Non-Safe Inputs Documented (`SAF-3.7.5`):** Any standard signal read inside F-logic is justified against the machine risk assessment and never relied on for safety shutdown.

## 3. F-Signatures, Operational Switching & Reintegration (Sec. 3.8–3.10)
- [ ] **F-Signature Isolation (`SAF-3.8`):** Non-safety diagnostics and reporting live in the standard program so F-signatures stay stable.
- [ ] **Operational Switching Reset (`SAF-3.9`):** Standard operational actuator commands reset on safety trip to prevent unexpected restart upon re-release.
- [ ] **Passivation Monitoring (`SAF-3.10.1`):** `PASS_OUT` / `QBAD` evaluated and reported to standard diagnostics.
- [ ] **Automatic Reintegration Approval (`SAF-3.10.2`):** Any automatic reintegration (`ACK_REI`) is explicitly approved against the machine risk assessment; otherwise manual operator acknowledgment (`SAF-3.10.3`) is enforced.

## 4. Data-Corruption, F-CPU STOP Prevention & Optimization (Sec. 4.1–4.2)
- [ ] **HMI / OPC UA Write Disabled (`SAF-4.2`):** *"Writable from HMI/OPC UA"* deactivated on **all** fail-safe tags in every OB, FB, FC, and DB.
- [ ] **F-Math `ENO` Interconnected (`SAF-4.2`):** `ENO` checked (with safe substitute values) on every `ADD`, `SUB`, `MUL`, `DIV`, `NEG`, `ABS`, `DWORD_TO_WORD` to prevent overflow/underflow/div-by-0 F-CPU `STOP`.
- [ ] **Zero Standard / Pointer Writes to F-Data (`SAF-4.2`):** Confirmed zero standard-program or indirect pointer writes into F-I/O or F-DB areas.
- [ ] **Jumps Avoided (`SAF-4.1.1`):** No jump-to-label patterns in F-code (binary state machines used instead).
- [ ] **Safety Timers Minimized (`SAF-4.1.2`):** Instances of `EV1oo2DI`, `TWO_H_EN`, `ACK_OP`, `ESTOP1`, `FDBACK`, `MUT_P`, `TOF`, `TON`, `TP` minimized; multi-instances used where appropriate (`SAF-4.1.3`).
- [ ] **Commissioning Test Hygiene (`CC026`):** `_TESTING_SAFETY` (if used during commissioning) is isolated from `_TESTING`, non-writable from HMI/OPC UA, and scheduled for **mandatory deletion before SAT**.

---

## 5. Mandatory Human Safety Engineer Sign-Off
> **Notice:** Automated tools and AI agents **cannot** certify SIL / PL functional safety compliance.

- **Risk Assessment Reference:** `<Document ID / Revision>`
- **Collective F-Signature Verified:** `<Hex Signature>`
- **Approved Deviations / Automatic Reintegration Justification:** `<None / Reference>`
- **Safety Engineer Signature & Date:** `_________________________` / `YYYY-MM-DD`
