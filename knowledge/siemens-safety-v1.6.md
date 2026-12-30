# Siemens STEP 7 Safety Programming Guideline V1.6 Reference

**Source:** `docs/109750255_Programming-Guideline-Safety_DOC_V1_6_en.pdf` (Entry-ID `109750255`, V1.6, 07/2024).
**Authority:** **Tier 1 (Highest Precedence)** alongside statutory standards (IEC 61508 / ISO 13849) and the manual *SIMATIC Safety – Configuring and Programming*.

> [!CAUTION]
> Non-compliance in fail-safe (F-CPU) programs can cause death, severe injury, or unplanned F-CPU `STOP`. Every safety change requires review and sign-off by a qualified human safety engineer.

---

## 1. F-CPU Configuration & Architecture (Sec. 2 & 3.1–3.6)
- **F-CPU Sizing (Sec. 2.1):** Evaluate safety runtime, PROFIsafe communication time, required safety response time, F-I/O count, device count, and memory; use the STEP 7 Response Time Table (Entry-ID `93839056`). Note the trade-off: shorter F-cycle improves safety response time but leaves less CPU budget for the standard program.
- **Change Tracking & Protection (Sec. 2.2–2.4):** Maintain F-change history, ensure consistent F-CPU upload capability, and handle know-how protection carefully.
- **Safety Unit (Sec. 3.1.2 — Recommended):**
  - Requirements: TIA Portal V18+ / STEP 7 V18+, S7-1500 F-CPU FW V2.6+, *"Manages safety program in the 'Safety Unit' environment"* enabled under Settings → STEP 7 Safety before creating the F-CPU.
- **Maximum Call Depth (Sec. 3.1.3):** Safety programs allow at most **8 call levels** (note: F-FCs are internally mapped as multi-instance FBs in the protection program, so pure FC chains also hit the 8-level error limit). Keep F-hierarchies flat.
- **Recommended 7-Step Call Sequence in Main Safety (Sec. 3.1.4):**
  1. Receive blocks from other CPUs (F-CPU-to-F-CPU communication)
  2. Error acknowledgment / reintegration of F-modules and F-channels
  3. Evaluation blocks for fail-safe sensors
  4. Operating mode evaluation
  5. Safety logic operations, calculations, and evaluations
  6. Control blocks for fail-safe actuators
  7. Send blocks to other CPUs (F-CPU-to-F-CPU communication)
- **F-Compliant PLC Data Types (Sec. 3.1.5):** Use F-compliant UDTs to standardize interfaces and structure F-DBs cleanly.
- **Closed-Circuit Release Naming (Sec. 3.2):** Name safety signals after the **release** condition (`1` = safe/released, `0` = shutdown/tripped) rather than ambiguous "shutdown" terms.

---

## 2. Standard ↔ Safety & HMI Data Exchange (Sec. 3.7)
- **Dedicated Coupling DBs (Sec. 3.7.1–3.7.3):**
  - Keep diagnostics, reporting, and non-safety logic in the standard user program to keep the safety program compact and minimize F-signature changes.
  - Use **separate coupling DBs per F-runtime group** (one Standard→Safety DB and one Safety→Standard DB).
  - When using **Safety Units**, coupling DBs must be **published** (indicated by the green icon in TIA Portal).
  - **Warning:** Modifying standard blocks read/written by the safety program can alter F-compilation/signatures; modifying data read by safety *during* F-runtime group execution causes **data corruption → F-CPU STOP**.
- **HMI Signals to Safety Program (Sec. 3.7.4):**
  - **Never** allow an HMI to write directly to tags read asynchronously by the safety program (communication interrupts have higher priority than safety by default, causing data corruption).
  - Transfer HMI commands through a controlled standard-program buffer/handshake outside the safety execution window (or via fail-safe acknowledgment instructions such as `ACK_OP`).
- **Non-Safe Inputs in Safety Logic (Sec. 3.7.5):**
  - Carefully evaluate against the machine risk assessment whether any standard signal can affect systematic safety capability; never rely on non-safe inputs for a safety shutdown function.

---

## 3. F-Signatures, Operational Switching & Reintegration (Sec. 3.8–3.10)
- **F-Signatures (Sec. 3.8):** Isolate frequently changing logic from stable safety blocks so collective F-signatures stay stable and re-acceptance effort is minimized.
- **Operational Switching (Sec. 3.9):** Reset operational switching outputs properly on safety trip to prevent unexpected restarts upon re-release.
- **Passivation & Reintegration (Sec. 3.10):**
  - Evaluate passivated modules/channels (`PASS_OUT`, `QBAD`) and report status to standard diagnostics (Sec. 3.10.1).
  - **Automatic Reintegration (Sec. 3.10.2):** Applies only to F-I/O / channel faults (e.g., discrepancy, wire break) and **MUST be explicitly approved against the machine risk assessment** before enabling.
  - **Manual Reintegration (Sec. 3.10.3):** Use explicit operator acknowledgment (`ACK_GL` / `ACK_REI`) where automatic reintegration is prohibited by risk assessment.

---

## 4. Runtime Optimization & F-CPU STOP Prevention (Sec. 4.1–4.2)

### Runtime & Compilation Optimization (Sec. 4.1)
- **Avoid Jumps in Safety Code (Sec. 4.1.1):** In F-programs, both jump alternatives (`TRUE` and `FALSE`) must be evaluated by the protection layer; use binary state machines instead of jumps.
- **Minimize Safety Timer Blocks (Sec. 4.1.2):** Fail-safe time generation is computationally expensive. Minimize instances of `EV1oo2DI`, `TWO_H_EN`, `ACK_OP`, `ESTOP1`, `FDBACK`, `MUT_P`, `TOF`, `TON`, and `TP`.
- **Use Multi-Instances (Sec. 4.1.3):** Consolidate F-FB calls using multi-instances where appropriate to reduce DB overhead and compile times.
- **Minimize Standard Data Accesses (Sec. 4.1.4):** Bundle standard↔safety transfers in coupling DBs rather than scattering reads across standard DBs.

### Mandatory Data-Corruption & F-CPU STOP Prevention Checklist (Sec. 4.2, Table 4-1)
- [ ] **OPC UA / HMI Write Protection:** Deactivate *"Writable from HMI/OPC UA"* on **all** fail-safe tags in every OB, FB, FC, and DB.
- [ ] **Overflow / Underflow Protection:** Interconnect `ENO` (and supply safe substitute values) on every F-math instruction: `ADD`, `SUB`, `MUL`, `DIV`, `NEG`, `ABS`, `DWORD_TO_WORD`.
- [ ] **Division-by-Zero Protection:** Guard divisors and interconnect `ENO` on `DIV` (division by 0 puts the F-CPU into `STOP`).
- [ ] **No Direct HMI Writes:** Verify no HMI writes directly to bit memory or DBs read by the safety program.
- [ ] **No Standard or Pointer Writes to F-Data:** Verify standard code and pointers never write to F-inputs, F-outputs, or F-DBs.
- [ ] **Test DB Isolation (`CC026`):** If `_TESTING_SAFETY` is ever approved during commissioning, keep it strictly isolated from `_TESTING`, disable HMI/OPC UA writes, and delete it before SAT.

### Verified TIA Portal Openness Limitation (F-CPU Downloads)
- **Openness API Prohibition (verified on TIA Portal V21):** Siemens TIA Portal Openness strictly blocks downloading fail-safe (`S7-1500F` / `S7-1200F`) data via API (`"Loading or overloading fail-safe data in Openness is not permitted."`), including downloads to S7-PLCSIM Advanced.
- **Engineering Consequence:** Automated headless Openness build/download/unit-testing pipelines MUST use a **standard (non-F) CPU** template (or disable F-capability under *Device Configuration → Properties → Fail-safe → F-activation*) when testing standard PLC blocks. Fail-safe program downloads remain strictly manual in TIA Portal UI with human safety-engineer verification.

> `[VERIFY ON WEB: Siemens Entry-ID 109750255 newer edition beyond V1.6 (07/2024) and STEP 7 Safety V20/V21 / S7-1200 G2 Fail-Safe updates]`
