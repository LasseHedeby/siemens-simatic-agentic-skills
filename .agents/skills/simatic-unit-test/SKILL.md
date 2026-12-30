---
name: simatic-unit-test
description: >-
  Writes and executes deterministic SIMATIC S7-1500 / S7-1200 G2 PLC unit tests
  using TiaUnitTest (tiaut CLI, *.tiaut.yaml suites, and pytest-tiaut) against
  S7-PLCSIM Advanced V8.0 and headless TIA Portal V20/V21 Openness builds. Use
  when creating unit tests for SCL FBs/FCs, generating disposable test harnesses,
  or running automated PLCSIM regression suites. Do NOT use for classic S7-1200
  G1 CPUs (unsupported by PLCSIM Advanced), fail-safe F-CPU Openness downloads,
  or static Clean-Code linting alone (use simatic-code-audit).
---

# SIMATIC Unit Testing (`TiaUnitTest` / `tiaut`)

## Prerequisites
Read [tia-openness-plcsim-v21.md](../../../knowledge/tia-openness-plcsim-v21.md) before designing harnesses or troubleshooting builds.

## Workflow
1. **Verify Target Constraints:**
   - Supported virtual CPUs: **S7-1500**, **ET 200SP**, and **S7-1200 G2** (PLCSIM Advanced V8.0+). Classic S7-1200 G1 is not supported.
   - **Standard (non-F) template CPU required:** Siemens Openness prohibits downloading fail-safe F-CPU data via API; always target a non-F template (e.g., `Empty_S7_1500`, `Empty_S7_1200_G2`) when unit-testing standard blocks.
   - Keep production/library blocks free of test scaffolding (`PLC-RU003`, `CC026`); rely on `tiaut build --auto-harness` / `tiaut gen-harness` to wrap standalone `FB`s and pure `FC`s behind a disposable Global DB + OB1.
2. **Pre-Flight Check:**
   - Verify connectivity and templates with `tiaut doctor` and `tiaut build --list-templates` (never hardcode personal hostnames or auth tokens into tracked test files; use `TIAUT_AGENT`, `TIAUT_AUTH_TOKEN`, `TIAUT_TLS_CA` env vars).
3. **Author Deterministic Tests (YAML or `pytest-tiaut`):**
   - Prefer **declarative `*.tiaut.yaml`** for straightforward scan/timer assertions and **`pytest-tiaut`** for parameterized boundary matrices (`approx`, `wait_until`, pooled `--tiaut-session-scope=pool` with `snapshot_restore`).
   - Test both happy paths and Clean-Code edge cases: boundary `ARRAY[*]` indices (`CC019`), zero-span / div-by-zero guards (`CC018`), `TON`/`TOF`/`TP` virtual-time timeouts (`CC015`), sticky-output prevention on fault/abort (`CC016`), and `CC032` early-`RETURN` guard clauses.
   - Remember PLCSIM Advanced enforces exact PLC tag types (`UInt` vs. `DInt`) and exposes only DBs/instances actively called in OB1. In `pytest-tiaut`, always wrap unsigned 64-bit values `>= 2^63` in `IecValue(val, "LWORD")` or `IecValue(val, "ULINT")` so Protobuf encodes `uint_val` instead of overflowing signed `int64`.
4. **Build (Cached) & Execute:**
   - Run static Clean-Code audit first (`audit_simatic.py --stage DEV`).
   - Build cached VSMC snapshot via `tiaut build <sources...> --auto-harness --template <template> --cpu <S7_1500|S7_1200_G2> -o <out.vsmc.zip>`. For multi-layer libraries with UDTs, layered FCs/FBs, and custom `Inst*Harness.db` files, call `AgentClient.build_vsmc(...)` with explicit topological `import_order` (because `tiaut build` CLI assigns flat `.db=5 < .scl=10` orders).
   - Execute tests via `tiaut run <suite.tiaut.yaml> --vsmc <out.vsmc.zip>` or `pytest --junitxml=...` and verify 100% pass before marking SCL work complete.
