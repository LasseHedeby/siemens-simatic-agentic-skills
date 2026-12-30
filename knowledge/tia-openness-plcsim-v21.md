# TIA Portal V21 Openness & S7-PLCSIM Advanced V8.0 Field Notes

Field-verified engineering constraints and API quirks from live headless builds and unit-test runs on **Siemens TIA Portal V21 (Openness)** and **S7-PLCSIM Advanced V8.0** (verified December 2026).

---

## 1. CPU & Runtime Compatibility Matrix
- **Supported by PLCSIM Advanced:** `S7-1500`, `ET 200SP` CPU, and `S7-1200 G2` (**V8.0+**).
- **Not Supported by PLCSIM Advanced:** Classic `S7-1200 G1` (only standard S7-PLCSIM, which has no official automation API).
- **Openness Runtime Split:**
  - **TIA Portal V21 Openness:** Modular assemblies under `C:\Program Files\Siemens\Automation\Portal V21\PublicAPI\V21\net48\` (`Siemens.Engineering.Base.dll`, `Siemens.Engineering.Step7.dll`, etc.) — requires a **`.NET Framework 4.8` x64** process. *(TIA V17–V20 used monolithic `Siemens.Engineering.dll`.)*
  - **PLCSIM Advanced V8.0 API:** `Siemens.Simatic.Simulation.Runtime.Api.x64.dll` loads directly into modern **`.NET 8–11` x64** processes via dynamic `AssemblyLoadContext`. Scan both `C:\Program Files (x86)\Common Files\Siemens\PLCSIMADV\API` and `C:\Program Files\Common Files\Siemens\PLCSIMADV\API` (never commit Siemens DLLs to Git).

## 2. TIA Portal Openness Build & Download Gotchas
- **Fail-Safe (F-CPU) Download Prohibited:** Openness strictly blocks downloading fail-safe data (`"Loading or overloading fail-safe data in Openness is not permitted."`), even to PLCSIM Advanced. Use a **standard non-F CPU** (or disable F-activation under *Device Configuration → Properties → Fail-safe → F-activation*) in automated build/unit-test template projects.
- **Openness Group & Firewall Whitelist:** The Windows user must belong to local group `Siemens TIA Openness`. Any custom Openness executable must have its SHA-256 hash whitelisted in the TIA Openness Firewall registry — and **re-whitelisted after every rebuild**.
- **Template Project Settings Required for Headless Simulation:**
  - Enable *Project Properties → Protection → Support simulation during block compilation*.
  - Set CPU access level to *Full access (no protection)* on disposable simulation templates.
  - Compile **both Hardware (`Device`) and Software (`PlcSoftware`)** before calling `Download()`.
- **Keep Secure PG/PC Communication (TLS) Enabled:**
  - Do NOT disable *"Only allow secure PG/PC and HMI communication"* on modern S7-1500/S7-1200 G2 firmware.
  - Pass `ConfigurationTargetInterface` (NOT `ConfigurationAddress`, which throws `NonRecoverableException`) to the 4-argument `Download(...)` overload.
  - Subscribe to `ConnectionConfiguration.OnlineLegitimation` and select `TlsVerificationConfigurationSelection.Trusted` (avoid naive `"Trust"` substring matching that could match `"NonTrusted"` / `"Untrusted"`).
- **Windows Redirected-Pipe EOF Hang:** `Siemens.Automation.Portal.exe` and Siemens helper child processes inherit redirected `stdout`/`stderr` handles on Windows. Never block indefinitely waiting for pipe EOF after `Download()` — emit an explicit completion sentinel and enforce a bounded dispose timeout (~10 s), killing only the spawned TIA PID if needed.

## 3. S7-PLCSIM Advanced V8.0 API Quirks
- **TCP/IP Single Adapter Setup:** `IInstance.CommunicationInterface` is read-only. Set `SimulationRuntimeManager.NetworkMode = TCPIPSingleAdapter` *(no underscore)* **before** calling `RegisterInstance()` / `PowerOn()`, then call `SetIPSuite(...)` to match the template CPU's `X1` IP (e.g., `192.168.0.1/24` on the `Siemens PLCSIM Virtual Ethernet Adapter` subnet). This preserves TCP sockets, MQTT, OPC UA, and WinCC Unified HMI simulation.
- **Symbolic Tag Naming & `UpdateTagList`:**
  - PLCSIM Advanced expects **unquoted** DB paths (`InstValve.openCmd`, NOT TIA/SCL's `"InstValve".openCmd`).
  - Pass `in_IsHMIVisibleOnly = false` to `UpdateTagList(...)` so non-HMI DB tags are accessible.
  - If a DB filter returns 0 tags, fall back to unfiltered `UpdateTagList(IOMCTDB, false)`.
- **Exact Type Matching on Writes:** Mismatched client write calls (e.g., `WriteInt32` on a `UInt` PLC tag) throw `Error Code: -29, TypeMismatch` — always coerce writes against the synced `TagInfos` type (`UInt` → `WriteUInt16`).
- **Deterministic Scan & Virtual-Time Stepping:**
  - Set `OperatingMode = SingleStep_C` **before** calling `Run()`; otherwise the virtual CPU free-runs hundreds of OB1 scans during `UpdateTagList()` before Step 1 executes.
  - For deterministic virtual time (`TimespanSynchronized_C`, safe under parallel instances), invoke the 1-arg `StartProcessing(Int64 in_MinimalTimeToRun_ns)` / 1-arg `RunToNextSyncPoint(...)` — **never** the 2-arg PROFINET bus-sync `RunToNextSyncPoint(UInt32 in_IoSystemId, UInt64 in_BusTimeStamp_ns)` overload (which fails with `Error Code: -8, WrongArgument`).
- **Testing Standalone FBs / FCs:** PLCSIM Advanced can only read/write Global DBs, Instance DBs, and I/O of blocks actively called in an OB. Wrap isolated library FBs/FCs inside a disposable test-harness OB + Global DB so production/library blocks remain untouched (`PLC-RU003`, `CC026`).
