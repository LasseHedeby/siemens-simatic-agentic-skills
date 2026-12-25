# SIMATIC S7-1200 / S7-1500 System Architecture Reference

**Source:** `docs/81318674_Programming_guideline_DOC_v16_en.pdf` (Entry-ID `81318674`, V1.6, 12/2018).
**Authority:** **Tier 3** — foundational S7-1200/1500 architecture facts, valid **except** where superseded by Tier 1 (Safety Guideline V1.6, 07/2024) or Tier 2 (Programming Style Guide V2.1.0, 04/2025).

> [!WARNING]
> **Dated Source Notice (12/2018):** Written around TIA Portal V14/V15. Predates Software Units (V15.1+), Safety Units (V18+), Named Value Data Types (V18+), SIMATIC S7-1200 G2, TIA Portal V19–V21, and WinCC Unified. Verify version-dependent limits before relying on them.

---

## 1. Optimized Blocks & Memory Model (Ch. 2.6, 3.4, 3.5)
- **Use Optimized Block Access by Default:** S7-1200/1500 CPUs align tags automatically in optimized DBs/FBs for fastest processor access, eliminate offset-shift bugs, enable per-tag retentivity, and support downloading with memory reserve without reinitializing actual values (Ch. 3.2.8).
- **Avoid Mixing Optimized & Non-Optimized Blocks:** Passing structures between optimized and standard (non-optimized) blocks forces runtime layout conversion and performance penalties (Ch. 2.6.4–2.6.5).
- **No Bit Memory (`%M`):** Use optimized Global DBs and local `Static`/`Temp` memory instead of `%M` memory (Ch. 4.2, `CC005`).
- **Retentivity:** Configure retentivity selectively on optimized DB variables (or individual UDT/FB members via *"Set in IDB"* sparingly — note `PLC-PE002` recommends avoiding *"Set in IDB"* where not needed).

---

## 2. Parameter Passing: Call-by-Value vs. Call-by-Reference (Ch. 3.3)
- **Elementary data types** (`Bool`, `Int`, `DInt`, `Real`, `Time`, etc.): Passed by **value** on `Input`/`Output` (copied on call/return).
- **Structured data types** (`STRUCT`, `ARRAY`, `UDT`, `String`) on `InOut`: Passed by **reference** (pointer — fast, zero-copy) when caller and callee share the same access type (both optimized). Passing large structures via `Input`/`Output` copies the entire structure every scan (`PLC-PE003`).
- **`VARIANT` Notice (Superseded):** Guideline V1.6 (2018) recommended `VARIANT` over legacy `ANY`, **but Style Guide V2.1.0 (2025) `PLC-PE004` supersedes this** and recommends avoiding `Variant` formal parameters due to runtime overhead — prefer `ARRAY[*]` (`PLC-AL003`) or typed UDTs (`PLC-DA004`).

---

## 3. Symbolic Addressing, Arrays, UDTs & Slice Access (Ch. 3.6, 3.10)
- **Fully Symbolic Addressing:** Never use absolute addresses (`%DB1.DBW4`, `P#...`); rely on symbolic names, system constants (`HW_IO`, hardware IDs), and user constants (`UPPER_SNAKE_CASE`).
- **Dynamic Arrays (`ARRAY[*]`):** Pass variable-length arrays into FCs/FBs via `InOut` using `ARRAY[*]` and query runtime bounds with `LOWER_BOUND(ARR := ..., DIM := 1)` and `UPPER_BOUND(ARR := ..., DIM := 1)` (`CC019`).
- **UDTs for I/O Mapping:** Assign PLC Data Types (`type*`) directly to input/output tag addresses (`%I` / `%Q` base address) in PLC Tag Tables for clean, strongly typed structured I/O access (Ch. 3.6.5).
- **Slice Access:** Address bits/bytes/words inside bit-strings cleanly via slice notation (`#tempStatus.%X0`, `#tempDWord.%B1`, `#tempDWord.%W0`) instead of error-prone bit masks (`PLC-PE010`).
- **SCL Loop Hygiene (Ch. 3.10.5–3.10.8):**
  - Never mutate a `FOR` loop counter inside the loop body.
  - Use `DInt` for loop counters (`PLC-PE008`).
  - Use `FOR ... BY -1` when iterating backwards.
  - Use `CASE` for multi-branch integer/NVT dispatch (`PLC-DA016`, `PLC-DA017`).

---

## 4. Libraries & Typing (Ch. 3.7)
- Separate reusable **Types** (versioned FBs, FCs, UDTs, HMI Faceplates/Scripts) from **Master Copies** (unversioned templates/DBs/OBs).
- Enforce semantic library versioning and keep only released type versions in production projects (`PLC-RU003`, `HMI-RU003`).

---

## 5. Superseded Chapters in V1.6 (Do Not Cite Directly)
- **Ch. 5 (*STEP 7 Safety in the TIA Portal*):** Superseded by [siemens-safety-v1.6.md](./siemens-safety-v1.6.md) (`109750255`, V1.6, 07/2024).
- **Ch. 6 (*Automatically generate visualization / SiVArc*):** Written for legacy WinCC Comfort/Advanced; verify against WinCC Unified SiVArc documentation if needed.

> `[VERIFY ON WEB: Siemens Entry-ID 81318674 newer Programming Guideline (> V1.6, 12/2018), TIA Portal V20/V21 SCL features, Named Value Data Type (NVT) S7-1200/S7-1200 G2 support, and Software Units best practices]`
