# SIMATIC PLC Clean Code Guidelines

**Version:** 1.1

## Purpose & Precedence

This document defines **Clean Code** rules and recommendations for SIMATIC S7-1200/S7-1500 PLC software engineering in TIA Portal, focusing strictly on readable, safe, maintainable, and testable IEC 61131-3 / SCL code.

### Precedence
Whenever a rule in this document conflicts with an official Siemens guideline in `./docs/`, the official Siemens guideline **always takes precedence**:
1. **Siemens Programming Guideline Safety** (`109750255`, V1.6)
2. **Siemens Programming Style Guide** (`81318674`, V2.1.0) & **HMI Style Guide** (`81318674`, V1.0)
3. **Siemens Programming Guideline** (`81318674`, V1.6, where not superseded above)
4. **This Clean Code Guidelines document** (lowest priority on conflict)

### Definitions & Visual Legend
- ❗ **Rule (`MUST`):** Mandatory baseline for readability, safety, and maintainability. Any deviation requires documented justification and formal written approval.
- 💡 **Recommendation (`SHOULD`):** Recommended practice to follow by default; deviations are permitted when justified by clearer design or measurable efficiency.
- ❌ **Incorrect (`CAUTION`):** Anti-pattern to avoid.
- ✅ **Correct (`TIP`):** Compliant TIA Portal SCL pattern to follow.

### Quick-Reference Rule Index

| ID | Level | Title |
| :--- | :--- | :--- |
| [`CC001`](#cc001) | ❗ Rule | [English Only](#cc001) |
| [`CC002`](#cc002) | ❗ Rule | [Meaningful Block Names Without Legacy Type Prefixes](#cc002) |
| [`CC003`](#cc003) | ❗ Rule | [Descriptive and Semantic Naming](#cc003) |
| [`CC004`](#cc004) | ❗ Rule | [Avoid Negative Boolean Names (Prevent Double Negatives)](#cc004) |
| [`CC005`](#cc005) | ❗ Rule | [No Legacy Marker Memory & Proper Data Types](#cc005) |
| [`CC006`](#cc006) | ❗ Rule | [No Hardcoded Static Values ("Magic Numbers")](#cc006) |
| [`CC007`](#cc007) | 💡 Recommendation | [Group Related Interface Signals Into UDTs (`type*`)](#cc007) |
| [`CC008`](#cc008) | 💡 Recommendation | [Decouple Business Logic From Physical Hardware I/O](#cc008) |
| [`CC009`](#cc009) | ❗ Rule | [Single Responsibility Principle (SRP)](#cc009) |
| [`CC010`](#cc010) | ❗ Rule | [Avoid Code Duplication (DRY)](#cc010) |
| [`CC011`](#cc011) | ❗ Rule | [Keep Functions (`FC`) Pure (No Hidden Side Effects)](#cc011) |
| [`CC012`](#cc012) | 💡 Recommendation | [Limit Block Size & Cognitive Complexity](#cc012) |
| [`CC013`](#cc013) | 💡 Recommendation | [Flatten Nested Logic (Maximum 3 Nesting Levels)](#cc013) |
| [`CC014`](#cc014) | ❗ Rule | [Direct Boolean Evaluation](#cc014) |
| [`CC015`](#cc015) | ❗ Rule | [Call Timers and Edge Detectors Unconditionally Every Scan](#cc015) |
| [`CC016`](#cc016) | ❗ Rule | [Prevent Sticky Outputs & Write Each Output Once per Scan](#cc016) |
| [`CC017`](#cc017) | ❗ Rule | [Guard Against Unbounded `WHILE` / `REPEAT` Loops](#cc017) |
| [`CC018`](#cc018) | ❗ Rule | [Guard Floating-Point Divisions and Equality Checks (`Real`/`LReal`)](#cc018) |
| [`CC019`](#cc019) | ❗ Rule | [Defensively Guard Dynamic Array Boundaries](#cc019) |
| [`CC020`](#cc020) | ❗ Rule | [Semantic Array Indexing Over Cryptic Loops](#cc020) |
| [`CC021`](#cc021) | ❗ Rule | [Organize SCL Code with `REGION` Statements](#cc021) |
| [`CC022`](#cc022) | ❗ Rule | [Comment the *Why*, Never the *What* — and Delete Dead Code](#cc022) |
| [`CC023`](#cc023) | 💡 Recommendation | [Universal Organization of Sequence Steps](#cc023) |
| [`CC024`](#cc024) | ❗ Rule | [Never Reference Internal Sequence Step Numbers Externally](#cc024) |
| [`CC025`](#cc025) | 💡 Recommendation | [Single State-Mutation Point in State Machines](#cc025) |
| [`CC026`](#cc026) | ❗ Rule | [Isolated Test Data Blocks (`_TESTING` and `_TESTING_SAFETY`)](#cc026) |
| [`CC027`](#cc027) | ❗ Rule | [Standardized `TODO` Comments for Pending Work](#cc027) |
| [`CC028`](#cc028) | ❗ Rule | [Parenthesize Comparison and Relational Expressions](#cc028) |
| [`CC029`](#cc029) | ❗ Rule | [Multi-Line `IF ... THEN` With Leading Operators and Grouped Parentheses](#cc029) |
| [`CC030`](#cc030) | ❗ Rule | [Use `CASE` for Machine-Specific Logic & Sequences (`IF ... THEN` Only in Reusable / Library Code)](#cc030) |
| [`CC031`](#cc031) | 💡 Recommendation | [Encapsulate Nested Conditionals Into Pure Helper Functions (`FC`)](#cc031) |
| [`CC032`](#cc032) | ❗ Rule | [Validate Preconditions and Return Early (`RETURN`) in Functions (`FC`)](#cc032) |

---

## 1. Language & Self-Documenting Naming

> **Casing & Structural Prefixes:** Follow Siemens Programming Style Guide V2.1.0 (`NF004`–`NF008`):
> - TIA objects (Blocks, Global DBs, Software Units, Tag Tables): `UpperCamelCase` (`PascalCase`).
> - Code elements (Variables, DB elements, Parameters, UDTs, NVTs): `lowerCamelCase`.
> - Local & type prefixes: formal parameters unprefixed; internal statics `stat*`; external-interface statics `ext*`; temporaries `temp*`; multi/parameter instances `inst*`; single-instance DBs `Inst*`; UDT declarations `type*`; NVT declarations `nvt*`; internal library objects `unpub*`.
> - **Library prefix (`NF004`):** Every type and master copy inside a library carries `L<Name>_` (≤ 8 chars incl. `L`) — **including UDTs (`LExample_type<Name>`)**, **NVTs (`LExample_nvt<Name>`)**, blocks, Global DBs, tag tables, alarm lists, unpublished items (`LExample_Unpub*`, `LExample_unpubType*`, `LExample_unpubNvt*`), global constants (`LEXAMPLE_<NAME>`), and WinCC Unified HMI library types (`LExample_<Name>`, `LExample_type<Name>`). Only standalone demo/example blocks omit the prefix.
> - Constants & NVT members: `UPPER_SNAKE_CASE`.
> - **No Hungarian data-type prefixes** (such as `bo`, `r32`, `i16`, `ibo`).

<a id="cc001"></a>
### CC001 — ❗ Rule: English Only
All block names (OB, FB, FC, DB), variables, tags, constants, data types (UDT/NVT), block headers, network titles, and inline comments **MUST** be written exclusively in English (US).

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// Start transportbånd når sikkerhedsdør er lukket
FUNCTION_BLOCK "BaandStyring"
VAR_INPUT
  startKnap : Bool;
  sikkerhedsDoerLukket : Bool;
END_VAR
VAR_OUTPUT
  motorKoerer : Bool;
END_VAR
BEGIN
  #motorKoerer := #startKnap AND #sikkerhedsDoerLukket;
END_FUNCTION_BLOCK
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
// Start conveyor when safety door is closed
FUNCTION_BLOCK "ConveyorControl"
VAR_INPUT
  startCommand : Bool;
  isSafetyDoorClosed : Bool;
END_VAR
VAR_OUTPUT
  isMotorRunning : Bool;
END_VAR
BEGIN
  #isMotorRunning := #startCommand AND #isSafetyDoorClosed;
END_FUNCTION_BLOCK
```

---

<a id="cc002"></a>
### CC002 — ❗ Rule: Meaningful Block Names Without Legacy Type Prefixes
All program blocks (FB, FC, DB, OB) **MUST**:
1. **Omit block-type prefixes:** Never prefix block names with `FB_`, `FC_`, `DB_`, `FB`, `FC`, or `DB` (TIA Portal icons and metadata already denote block type).
2. **Describe purpose, not placeholders:** Vague or generic names (e.g., `Block1`, `MyFB`, `Test`) are prohibited.
3. **Avoid trailing differentiation numbers:** Do not distinguish blocks by trailing numbers alone (e.g., `MotorControl1`, `MotorControl2`); use descriptive functional suffixes instead (e.g., `MotorControlInfeed`, `MotorControlOutfeed`).
4. **Avoid undocumented abbreviations:** Prefer complete English words; allow only standard industrial abbreviations (e.g., `PID`, `VFD`, `OPC`, `HMI`) or formally documented terms.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
FUNCTION_BLOCK "FB_MotorCtrl1"
BEGIN
  // Legacy FB_ prefix, undocumented abbreviation, trailing number
END_FUNCTION_BLOCK

FUNCTION "FC_Calc" : Real
BEGIN
  // Legacy FC_ prefix, vague name
END_FUNCTION

DATA_BLOCK "DB_MyData"
VAR
  val1 : Real;
END_VAR
BEGIN
END_DATA_BLOCK
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
FUNCTION_BLOCK "MotorControlInfeed"
BEGIN
  // Descriptive UpperCamelCase name, no block-type prefix
END_FUNCTION_BLOCK

FUNCTION "CalculateCycleTime" : LReal
BEGIN
  // Clear verb-noun functional name
END_FUNCTION

DATA_BLOCK "RecipeParameters"
VAR
  targetVelocity : Real;
END_VAR
BEGIN
END_DATA_BLOCK
```

---

<a id="cc003"></a>
### CC003 — ❗ Rule: Descriptive and Semantic Naming
All variables, tags, parameters, and blocks **MUST** be self-documenting, pronounceable, and searchable:
- **Booleans (binary state / true-false question):** Use helping verbs `is`, `has`, or `can` (e.g., `isSafetyDoorClosed`, `hasItemArrived`, `canCycleStart`), or clear state adjectives (e.g., `conveyorRunning`, `mutingActive`).
- **Numeric & Data Values (nouns / noun phrases):** Name physical quantities, measurements, and settings as nouns (e.g., `actualVelocity`, `cycleCounter`, `targetTemperature`).
- **Commands & Triggers (verb-noun):** Combine an active verb with a target noun (e.g., `enableConveyor`, `resetAlarm`, `extendActuator`), aligned with PLCopen `enable` / `execute` conventions.
- **Pronounceable & Searchable:** Avoid vowel-less contractions or cryptic shorthand (`clashDetected`, not `clshDtc`).
- **Symmetric Opposing Pairs:**
  - `start` / `stop` *(not `start` / `deactivate`)*
  - `minimum` / `maximum` *(not `min` / `maxVal`)*
  - `extend` / `retract` *(not `extend` / `goBack`)*
  - `open` / `close` *(not `open` / `shut`)*
- **One Word per Concept (Standardized Verbs):**
  - `Get` — retrieve a value *(not `Fetch`, `Retrieve`, `Read`)*
  - `Set` — write a parameter *(not `Write`, `Update`, `Change`)*
  - `Calculate` — mathematical derivation *(not `Compute`, `Determine`)*
  - `Reset` — clear a state, counter, or alarm *(not `Clear`, `Zero`, `Acknowledge`)*
  - `Convert` — type or unit conversion *(not `Change`, `Alter`, `Shift`)*

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
FUNCTION_BLOCK "BadConveyorInterface"
VAR_INPUT
  boStart : Bool;        // Hungarian prefix
  deactivate : Bool;     // Asymmetric pair with start
  clshDtc : Bool;        // Unpronounceable abbreviation
  min : Real;            // Asymmetric with maxVal
  maxVal : Real;
  goBack : Bool;         // Asymmetric with extend
END_VAR
VAR_TEMP
  tempVal : Real;
END_VAR
BEGIN
  #tempVal := "FetchVelocity"();       // Inconsistent verb (use Get)
  "WriteSpeedLimit"(limit := #maxVal); // Inconsistent verb (use Set)
  "ClearAlarm"();                      // Inconsistent verb (use Reset)
END_FUNCTION_BLOCK
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
FUNCTION_BLOCK "ConveyorInterface"
VAR_INPUT
  startConveyor : Bool;
  stopConveyor : Bool;
  isClashDetected : Bool;
  minimumVelocity : Real;
  maximumVelocity : Real;
  extendActuator : Bool;
  retractActuator : Bool;
END_VAR
VAR_TEMP
  tempActualVelocity : Real;
END_VAR
BEGIN
  #tempActualVelocity := "GetVelocity"();
  "SetSpeedLimit"(velocityLimit := #maximumVelocity);
  "ResetAlarm"();
END_FUNCTION_BLOCK
```

---

<a id="cc004"></a>
### CC004 — ❗ Rule: Avoid Negative Boolean Names (Prevent Double Negatives)
Boolean variables and parameters **MUST** be named positively (`isReady`, `isDriveEnabled`, `isDoorClosed`) rather than negatively (`isNotReady`, `disableDrive`, `noError`) to eliminate error-prone double negatives in conditional logic.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
IF NOT #isNotReady AND NOT #disableConveyor AND #noFaultDetected THEN
  #preventMotion := FALSE;
END_IF;
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
IF #isReady
  AND #isConveyorEnabled
  AND NOT #hasFault
THEN
  #allowMotion := TRUE;
END_IF;
```

---

## 2. Data Integrity, Constants & Interfaces

<a id="cc005"></a>
### CC005 — ❗ Rule: No Legacy Marker Memory & Proper Data Types
- **Prohibit Marker Memory:** Legacy Siemens bit memory (`%M`, `%MB`, `%MW`, `%MD`) is strictly prohibited.
- **Use Optimized Global DBs & Local Interfaces:** Store shared global state in optimized Global Data Blocks and exchange data with reusable blocks via formal parameters (`Input`, `Output`, `InOut`) rather than direct global accesses (`PLC-RU004`, `PLC-DA005`).
- **Use Purpose-Built Data Types:** Always select the native data type intended for the value (`Bool`, `Real`/`LReal`, `Time`/`LTime`, `DInt`, etc.).

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// Uses legacy marker memory and wrong data types (Int as Bool / timeout)
IF %M10.0 AND (%MW20 = 1) THEN
  %MD30 := 5000; // Timeout stored as raw DWord/Int in M-memory
END_IF;
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
FUNCTION_BLOCK "ProcessMonitor"
VAR_INPUT
  isSystemReady : Bool;
  isPartPresent : Bool;
  startDelay : Time;
END_VAR
VAR
  instStartTimer : TON_TIME;
END_VAR
BEGIN
  #instStartTimer(IN := #isSystemReady AND #isPartPresent,
                  PT := #startDelay);
END_FUNCTION_BLOCK
```

---

<a id="cc006"></a>
### CC006 — ❗ Rule: No Hardcoded Static Values ("Magic Numbers")
Programmers **MUST** declare and reference named constants (`UPPER_SNAKE_CASE`) or Named Value Data Types (`nvt*`) instead of embedding bare numeric or duration literals inside logic whenever the code itself does not make the meaning unmistakable.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
IF (#actualTemperature > 85.5) OR (#retryCount >= 3) THEN
  #instCooldownTimer(IN := TRUE, PT := T#12s);
  #status := 16#8401;
END_IF;
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
FUNCTION_BLOCK "ThermalSupervisor"
VAR CONSTANT
  MAX_ALLOWED_TEMPERATURE : Real := 85.5;
  MAX_RETRY_ATTEMPTS : DInt := 3;
  COOLDOWN_DURATION : Time := T#12s;
  ERR_OVERTEMPERATURE : Word := 16#8401;
END_VAR
BEGIN
  IF (#actualTemperature > #MAX_ALLOWED_TEMPERATURE)
    OR (#retryCount >= #MAX_RETRY_ATTEMPTS)
  THEN
    #instCooldownTimer(IN := TRUE, PT := #COOLDOWN_DURATION);
    #status := #ERR_OVERTEMPERATURE;
  END_IF;
END_FUNCTION_BLOCK
```

---

<a id="cc007"></a>
### CC007 — 💡 Recommendation: Group Related Interface Signals Into UDTs (`type*`)
When a block interface grows beyond roughly 8–10 loose scalar parameters, cohesive groups of signals **SHOULD** be bundled into PLC Data Types (`type*` per `PLC-NF007`, `PLC-DA004`, `PLC-DA007`) and passed cleanly via `Input`/`Output` or `InOut` (`PLC-PE003` for larger structures). This eliminates "parameter soup" and simplifies future interface extensions.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// "Parameter soup": 12+ loose scalar pins on every call
#instDrive(enable := #statEn,
           start := #statStart,
           stop := #statStop,
           jogFwd := #statJogFwd,
           jogRev := #statJogRev,
           reset := #statReset,
           targetVel := #statVel,
           accel := #statAccel,
           decel := #statDecel,
           running => #statRun,
           actualVel => #statActVel,
           fault => #statFault,
           faultCode => #statCode);
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
TYPE "typeDriveCommand"
STRUCT
  enable : Bool;
  start : Bool;
  stop : Bool;
  reset : Bool;
  targetVelocity : Real;
  acceleration : Real;
END_STRUCT;
END_TYPE

TYPE "typeDriveStatus"
STRUCT
  isRunning : Bool;
  actualVelocity : Real;
  error : Bool;
  status : Word;
END_STRUCT;
END_TYPE

// Clean, extensible call site:
#instDrive(command := #statDriveCommand,
           status => #statDriveStatus);
```

---

<a id="cc008"></a>
### CC008 — 💡 Recommendation: Decouple Business Logic From Physical Hardware I/O
Sequence, control, and algorithm FBs **SHOULD NOT** reference raw PLC hardware I/O tags directly. Map physical inputs and outputs in a dedicated I/O mapping layer and pass logical signals through formal block parameters (`PLC-RU007`). This keeps logic hardware-independent and immediately unit-testable in PLCSIM.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// Business logic tightly coupled to specific physical PLC I/O tags
FUNCTION_BLOCK "StationClamping"
BEGIN
  IF "i111K2PartSensor" AND NOT "i111K2ClampOpen" THEN
    "q111K2ClampValve" := TRUE;
  END_IF;
END_FUNCTION_BLOCK
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
// Hardware-independent FB — easily tested with simulated inputs
FUNCTION_BLOCK "StationClamping"
VAR_INPUT
  isPartDetected : Bool;
  isClampOpen : Bool;
END_VAR
VAR_OUTPUT
  closeClampValve : Bool;
END_VAR
BEGIN
  #closeClampValve := #isPartDetected AND NOT #isClampOpen;
END_FUNCTION_BLOCK

// Caller (dedicated I/O mapping layer) binds physical signals:
#instClamping(isPartDetected := "partSensorStation1",
              isClampOpen := "clampOpenSensorStation1",
              closeClampValve => "clampValveStation1");
```

---

## 3. Modularity, Purity & Complexity

<a id="cc009"></a>
### CC009 — ❗ Rule: Single Responsibility Principle (SRP)
Every Function (FC) and Function Block (FB) **MUST** have a single, focused responsibility ("do one thing and do it well"). High-complexity "God Blocks" combining unrelated concerns (e.g., sequencing, motion, scaling, and alarm logging in one monolithic FB) are prohibited.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// "God Block" doing sensor scaling, sequencing, drive control, and recipe math
FUNCTION_BLOCK "RunWholeMachine"
BEGIN
  // 1. Scale 12 analog sensors inline...
  // 2. Run 40-step packaging sequence...
  // 3. Control 6 servo drives directly...
  // 4. Calculate OEE and format HMI alarm strings...
END_FUNCTION_BLOCK
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
// Focused coordinator delegating single responsibilities to dedicated FBs/FCs
FUNCTION_BLOCK "InfeedSequence"
VAR
  instConveyorDrive : "DriveControl";
  instAlarmHandler : "AlarmManager";
END_VAR
VAR_TEMP
  tempScaledPressure : Real;
END_VAR
BEGIN
  #tempScaledPressure := "ScaleAnalogInput"(rawValue := #rawPressure,
                                            minimumValue := #MIN_PRESSURE_BAR,
                                            maximumValue := #MAX_PRESSURE_BAR);
  #instConveyorDrive(enable := #statRunDrive,
                     targetVelocity := #statTargetVelocity);
  #instAlarmHandler(hasFault := #instConveyorDrive.error,
                    faultCode := #instConveyorDrive.status);
END_FUNCTION_BLOCK
```

---

<a id="cc010"></a>
### CC010 — ❗ Rule: Avoid Code Duplication (DRY)
Programmers **MUST NOT** copy and paste identical mathematical formulas, scaling calculations, state handling, or communication logic across blocks. Logic executed in more than one place **MUST** be encapsulated in a reusable, parameter-driven FC or FB.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// Same linear scaling formula copy-pasted for three different sensors
#tempTempC := (INT_TO_REAL(#rawTemp) / 27648.0) * (150.0 - 0.0) + 0.0;
#tempPressBar := (INT_TO_REAL(#rawPress) / 27648.0) * (10.0 - 0.0) + 0.0;
#tempFlowLpm := (INT_TO_REAL(#rawFlow) / 27648.0) * (50.0 - 0.0) + 0.0;
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
FUNCTION "ScaleAnalogInput" : Real
VAR_INPUT
  rawValue : Int;
  minimumValue : Real;
  maximumValue : Real;
END_VAR
VAR CONSTANT
  ANALOG_MAX_RAW : Real := 27648.0;
END_VAR
BEGIN
  #ScaleAnalogInput := (INT_TO_REAL(#rawValue) / #ANALOG_MAX_RAW) *
                       (#maximumValue - #minimumValue) + #minimumValue;
END_FUNCTION

// Caller invokes the single reusable FC:
#tempTempC := "ScaleAnalogInput"(rawValue := #rawTemp, minimumValue := 0.0, maximumValue := 150.0);
#tempPressBar := "ScaleAnalogInput"(rawValue := #rawPress, minimumValue := 0.0, maximumValue := 10.0);
#tempFlowLpm := "ScaleAnalogInput"(rawValue := #rawFlow, minimumValue := 0.0, maximumValue := 50.0);
```

---

<a id="cc011"></a>
### CC011 — ❗ Rule: Keep Functions (`FC`) Pure (No Hidden Side Effects)
A Function (`FC`) has no persistent instance memory and **MUST** behave as a pure computation: its outputs and return value must depend solely on its formal parameters. An `FC` **MUST NOT** read or mutate global DBs or physical I/O directly. Whenever persistent state or side effects are required, implement a Function Block (`FB`) instead.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// Hidden global read and hidden global side effect inside an FC
FUNCTION "CheckOverspeed" : Bool
BEGIN
  IF "MachineState".actualVelocity > "MachineConfig".maxVelocity THEN
    "AlarmData".overspeedLatched := TRUE; // Hidden side effect!
    #CheckOverspeed := TRUE;
  ELSE
    #CheckOverspeed := FALSE;
  END_IF;
END_FUNCTION
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
// Pure FC: deterministic, zero hidden dependencies, trivially unit-testable
FUNCTION "IsOverspeed" : Bool
VAR_INPUT
  actualVelocity : Real;
  maximumVelocity : Real;
END_VAR
BEGIN
  #IsOverspeed := (#actualVelocity > #maximumVelocity);
END_FUNCTION
```

---

<a id="cc012"></a>
### CC012 — 💡 Recommendation: Limit Block Size & Cognitive Complexity
Individual FBs and FCs **SHOULD** remain concise and scannable on the factory floor — target roughly **≤ 200 executable lines of SCL** and **≤ 5–7 top-level `REGION`s**. When a block exceeds this size or accumulates multiple sub-concerns, extract cohesive helper FCs or multi-instance sub-FBs.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// 650-line monolithic FB with 18 regions mixing parsing, motion math,
// buffering, diagnostics, and HMI formatting in one scrolling file
FUNCTION_BLOCK "PackagingStation"
BEGIN
  // ... 650 lines of intertwined SCL ...
END_FUNCTION_BLOCK
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
// Concise coordinator FB (< 150 lines) delegating cohesive sub-tasks
FUNCTION_BLOCK "PackagingStation"
VAR
  instProductBuffer : "ProductQueue";
  instSealingSequence : "SealingSequence";
  instRejectControl : "RejectActuator";
END_VAR
BEGIN
  REGION Product queue
    #instProductBuffer(enable := #enable, hasNewItem := #hasItemArrived);
  END_REGION

  REGION Sealing sequence
    #instSealingSequence(execute := #instProductBuffer.isItemReady);
  END_REGION

  REGION Reject handling
    #instRejectControl(triggerReject := #instSealingSequence.hasQualityFault);
  END_REGION
END_FUNCTION_BLOCK
```

---

<a id="cc013"></a>
### CC013 — 💡 Recommendation: Flatten Nested Logic (Maximum 3 Nesting Levels)
Nested SCL control structures (`IF-THEN`, `FOR`, `WHILE`) **SHOULD NOT** exceed **3 levels of depth**. Flatten deep logic ("arrow code") by using `CASE` statements (with a mandatory `ELSE` branch), extracting helper Booleans (`temp*`), applying early `RETURN` guard clauses in `FC`s ([`CC032`](#cc032)), or encapsulating nested conditionals into pure helper `FC`s ([`CC031`](#cc031)).

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// 5 levels of nesting ("arrow" anti-pattern)
IF #isAutoMode THEN
  IF #isSafetyOk THEN
    IF #hasItemArrived THEN
      IF NOT #isOutputFull THEN
        IF #actualTemperature <= #MAX_TEMPERATURE THEN
          #startTransfer := TRUE;
        END_IF;
      END_IF;
    END_IF;
  END_IF;
END_IF;
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
// Flattened with descriptive helper Booleans (1 nesting level)
#tempIsMachineReady := #isAutoMode AND #isSafetyOk;
#tempIsTemperatureOk := (#actualTemperature <= #MAX_TEMPERATURE);
#tempCanTransfer := #tempIsMachineReady
  AND #hasItemArrived
  AND NOT #isOutputFull
  AND #tempIsTemperatureOk;

IF #tempCanTransfer THEN
  #startTransfer := TRUE;
END_IF;
```

---

## 4. Cyclic Execution, Control Flow & Arithmetic Safety

<a id="cc014"></a>
### CC014 — ❗ Rule: Direct Boolean Evaluation
Evaluate Boolean expressions directly in conditional statements (`IF`, `WHILE`, `REPEAT`) without comparing against literal `TRUE` or `FALSE`.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
IF (#isSensorActive = TRUE) AND (#isFaultPresent = FALSE) THEN
  #canCycleStart := TRUE;
ELSIF #isEmergencyStopped = TRUE THEN
  #canCycleStart := FALSE;
END_IF;
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
IF #isSensorActive
  AND NOT #isFaultPresent
THEN
  #canCycleStart := TRUE;
ELSIF #isEmergencyStopped THEN
  #canCycleStart := FALSE;
END_IF;
```

---

<a id="cc015"></a>
### CC015 — ❗ Rule: Call Timers and Edge Detectors Unconditionally Every Scan
IEC timers (`TON`, `TOF`, `TP`) and edge detectors (`R_TRIG`, `F_TRIG`) **MUST** be called unconditionally on every PLC scan cycle — never inside conditional `IF` or `CASE` branches. Skipping a call freezes the internal elapsed time or misses the falling edge required to re-arm a trigger. Compute their input condition in logic and invoke all timer/edge instances unconditionally in a dedicated `REGION`.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// BUG: When #isRunning becomes FALSE, #instDwellTimer is never called again,
// leaving .Q stuck TRUE or .ET frozen on the next entry!
IF #isRunning THEN
  #instDwellTimer(IN := #hasPartArrived, PT := #DWELL_TIME);
  IF #instDwellTimer.Q THEN
    #statReleasePart := TRUE;
  END_IF;
END_IF;
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
REGION Timers
  // Called unconditionally every scan; resets cleanly when #isRunning is FALSE
  #instDwellTimer(IN := #isRunning AND #hasPartArrived,
                  PT := #DWELL_TIME);
END_REGION

REGION Control logic
  IF #isRunning
    AND #instDwellTimer.Q
  THEN
    #statReleasePart := TRUE;
  ELSE
    #statReleasePart := FALSE;
  END_IF;
END_REGION
```

---

<a id="cc016"></a>
### CC016 — ❗ Rule: Prevent Sticky Outputs & Write Each Output Once per Scan
Initialize all `temp*` variables and default command states deterministically at the start of each scan (`PLC-SE002`), ensure every conditional path defines the intended state, and assign each `VAR_OUTPUT` parameter **once** in a single `REGION Output mapping` at the bottom of the block (`PLC-DA008`). This eliminates "sticky" outputs left `TRUE` after aborts or state changes.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// #openValve is written in multiple branches and stays stuck TRUE on fault!
IF #statStep = #STEP_FILL THEN
  #openValve := TRUE;
ELSIF #statStep = #STEP_DRAIN THEN
  #openValve := FALSE;
END_IF;
// Fault step forgets to reset #openValve -> valve stays physically open!
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
REGION Initialization
  // Safe default every scan prevents sticky outputs
  #tempOpenValve := FALSE;
END_REGION

REGION State machine
  CASE #statStep OF
    #STEP_FILL:
      #tempOpenValve := TRUE;
    #STEP_DRAIN,
    #STEP_ERR_GENERIC:
      #tempOpenValve := FALSE;
    ELSE
      #statStep := #STEP_ERR_GENERIC;
  END_CASE;
END_REGION

REGION Output mapping
  // Single authoritative write per output parameter
  #openValve := #tempOpenValve;
END_REGION
```

---

<a id="cc017"></a>
### CC017 — ❗ Rule: Guard Against Unbounded `WHILE` / `REPEAT` Loops
In deterministic real-time PLC cycles, an unbounded `WHILE` or `REPEAT` loop can trigger the OB1 cycle-time watchdog and force the CPU into `STOP`. Prefer bounded `FOR` loops with `DInt` indices (`PLC-PE008`). Whenever a `WHILE` or `REPEAT` loop is unavoidable, it **MUST** include an explicit `MAX_ITERATIONS` guard counter and fault/exit handling.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// Unbounded loop: if #targetId is missing, PLC watchdog triggers CPU STOP
#tempIdx := 0;
WHILE #buffer[#tempIdx] <> #targetId DO
  #tempIdx += 1;
END_WHILE;
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
FUNCTION_BLOCK "BufferSearch"
VAR CONSTANT
  MAX_SEARCH_ITERATIONS : DInt := 100;
END_VAR
BEGIN
  #tempIdx := LOWER_BOUND(ARR := #buffer, DIM := 1);
  #tempUpper := UPPER_BOUND(ARR := #buffer, DIM := 1);
  #tempIterations := 0;
  #tempIsFound := FALSE;

  WHILE (#tempIdx <= #tempUpper)
    AND NOT #tempIsFound
    AND (#tempIterations < #MAX_SEARCH_ITERATIONS)
  DO
    IF (#buffer[#tempIdx] = #targetId) THEN
      #tempIsFound := TRUE;
    ELSE
      #tempIdx += 1;
    END_IF;
    #tempIterations += 1;
  END_WHILE;
END_FUNCTION_BLOCK
```

---

<a id="cc018"></a>
### CC018 — ❗ Rule: Guard Floating-Point Divisions and Equality Checks (`Real`/`LReal`)
- **Division-by-Zero Guard:** Never divide by a dynamic variable without first verifying `ABS(#divisor) > #EPSILON` (using a named constant) and handling the zero/near-zero case explicitly.
- **Tolerance-Based Comparisons:** Never compare `Real` or `LReal` values with exact `=` or `<>` due to IEEE 754 rounding; always compare within a named tolerance band (`PLC-SE007`).

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// Exact floating-point equality often fails; unguarded division risks NaN / Inf
IF #actualPosition = #targetPosition THEN
  #isInPosition := TRUE;
END_IF;
#averageVelocity := #travelDistance / #elapsedSeconds;
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
FUNCTION_BLOCK "MotionMetrics"
VAR CONSTANT
  POSITION_TOLERANCE_MM : Real := 0.05;
  MIN_DIVISOR_SECONDS : Real := 0.001;
END_VAR
BEGIN
  #isInPosition := (ABS(#actualPosition - #targetPosition) <= #POSITION_TOLERANCE_MM);

  IF (ABS(#elapsedSeconds) > #MIN_DIVISOR_SECONDS) THEN
    #averageVelocity := #travelDistance / #elapsedSeconds;
    #hasMathError := FALSE;
  ELSE
    #averageVelocity := 0.0;
    #hasMathError := TRUE;
  END_IF;
END_FUNCTION_BLOCK
```

---

## 5. Safe & Readable Array Handling

<a id="cc019"></a>
### CC019 — ❗ Rule: Defensively Guard Dynamic Array Boundaries
Before indexing any array with a dynamic variable (e.g., `#statBuffer[#tempIndex]`), programmers **MUST** explicitly validate that the index lies within legal array bounds using `LOWER_BOUND` and `UPPER_BOUND` (or verified named constants) to prevent out-of-range faults and unplanned CPU stops.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// Unguarded dynamic index — triggers runtime fault / CPU STOP if out of range
#statBuffer[#writeIndex] := #inputValue;
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
IF (#writeIndex >= LOWER_BOUND(ARR := #statBuffer, DIM := 1))
  AND (#writeIndex <= UPPER_BOUND(ARR := #statBuffer, DIM := 1))
THEN
  #statBuffer[#writeIndex] := #inputValue;
  #tempHasBoundsError := FALSE;
ELSE
  #tempHasBoundsError := TRUE;
END_IF;
```

---

<a id="cc020"></a>
### CC020 — ❗ Rule: Semantic Array Indexing Over Cryptic Loops
When individual array indices represent distinct, fixed physical or logical roles (such as spatial axes `X`/`Y`/`Z`, fixed tooling stations, or discrete device states), address those elements explicitly using named constants (or `nvt*` values) instead of opaque `FOR` loops with mathematical offset arithmetic. Prioritize human readability and factory-floor diagnostic clarity over negligible microsecond savings.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// Cryptic offset arithmetic obscures which physical axis is being mapped
FOR #tempIdx := 0 TO 2 DO
  #targetCoords[#tempIdx] := #sourceCoords[#tempIdx] + #offsets[#tempIdx * 2 + 1];
END_FOR;
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
FUNCTION_BLOCK "CoordinateOffsetMapper"
VAR CONSTANT
  AXIS_X : DInt := 0;
  AXIS_Y : DInt := 1;
  AXIS_Z : DInt := 2;
END_VAR
BEGIN
  #targetCoords[#AXIS_X] := #sourceCoords[#AXIS_X] + #offsetX;
  #targetCoords[#AXIS_Y] := #sourceCoords[#AXIS_Y] + #offsetY;
  #targetCoords[#AXIS_Z] := #sourceCoords[#AXIS_Z] + #offsetZ;
END_FUNCTION_BLOCK
```

---

## 6. SCL Structure, Comments & State Machines

<a id="cc021"></a>
### CC021 — ❗ Rule: Organize SCL Code with `REGION` Statements
All SCL code in FBs, FCs, and OBs **MUST** be structured into meaningful, named `REGION ... END_REGION` blocks (starting with the `NF003` block info header region) so that TIA Portal's Content Window provides clean navigation, structured code review, and long-term maintainability.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
FUNCTION_BLOCK "ValveControl"
BEGIN
  // Unstructured wall of SCL with no header and no REGION sections
  #tempCommand := #enable AND #openCommand AND NOT #hasFault;
  #instOpenTimer(IN := #tempCommand AND NOT #isOpenFeedback, PT := #OPEN_TIMEOUT);
  IF #instOpenTimer.Q THEN
    #statError := TRUE;
  END_IF;
  #openOutput := #tempCommand AND NOT #statError;
  #error := #statError;
END_FUNCTION_BLOCK
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
FUNCTION_BLOCK "ValveControl"
BEGIN
  REGION Description header
    //=============================================================================
    // Title:            ValveControl
    // Comment/Function: Controls a single actuator valve with open-feedback timeout
    // Author:           Controls Engineering
    // Target System:    SIMATIC S7-1500
    //=============================================================================
  END_REGION Description header

  REGION Input evaluation
    #tempOpenRequest := #enable AND #openCommand AND NOT #hasExternalFault;
  END_REGION

  REGION Feedback supervision
    #instOpenTimer(IN := #tempOpenRequest AND NOT #isOpenFeedback,
                   PT := #OPEN_TIMEOUT);
    IF #instOpenTimer.Q THEN
      #statHasTimeoutError := TRUE;
    ELSIF #resetError THEN
      #statHasTimeoutError := FALSE;
    END_IF;
  END_REGION

  REGION Output mapping
    #openOutput := #tempOpenRequest AND NOT #statHasTimeoutError;
    #error := #statHasTimeoutError;
  END_REGION
END_FUNCTION_BLOCK
```

---

<a id="cc022"></a>
### CC022 — ❗ Rule: Comment the *Why*, Never the *What* — and Delete Dead Code
- **Explain Intent, Not Syntax:** Do not write redundant comments that merely translate SCL into English. Document physical constraints, timing assumptions, safety interlocks, and non-obvious hardware workarounds.
- **No Commented-Out Code:** Delete unused or superseded code blocks completely (`PLC-DA009`); preserve history in version control (Git/VCI or TIA Project Server).

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// Set statCounter to statCounter plus 1
#statCounter := #statCounter + 1;

// Old logic from commissioning — keep just in case
// IF #oldSensor AND NOT #bypassFlag THEN
//   #statStep := 20;
// END_IF;
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
// Wait 200 ms after valve closure so pneumatic pressure stabilizes before leak check
#instSettleTimer(IN := #statIsValveClosed, PT := #PRESSURE_SETTLE_TIME);
```

---

<a id="cc023"></a>
### CC023 — 💡 Recommendation: Universal Organization of Sequence Steps
State-machine sequences **SHOULD** follow a consistent, expandable step-numbering layout backed by a Named Value Data Type (`nvt*`, preferred per Siemens `DA019`) or `UPPER_SNAKE_CASE` constants (never raw magic numbers). *(See [`CC030`](#cc030) for when to dispatch steps with `CASE` vs. sequential `IF ... THEN`.)*
- **Group Related Actions into 1000-Wide Ranges:** Assign each logical phase (e.g., Load, Pick, Place, Unload) its own 1000-number block to permit future insertions without renumbering.
- **Step Increments of 10:** Number steps in increments of 10 (e.g., `2000`, `2010`, `2020`) to leave space for intermediate steps.
- **Data Type (`UInt`):** Declare step numbers and `#statStep` as **`UInt`** (`0..65535`), which fits the full `0–65000` range cleanly in 16 bits without allowing negative step numbers (whereas 16-bit signed `Int` tops out at `32767`).
- **Standard Reserved Ranges:**

| Step Range | Category | Typical Use |
| :--- | :--- | :--- |
| `0` – `999` | Initialization / Idle | Idle state, initialization, waiting for start trigger |
| `50000` | Sequence Done | Universal fixed completion state |
| `60000` – `65000` | Error Steps | Fault reactions & operator recovery (e.g., `60000` generic, `60100` timeout, `60200` safety, `60300` communication) |

- **Visual Category Dividers:** Insert empty ALL-CAPS divider regions (`REGION ===== CATEGORY =====` / `END_REGION`) before each step category so TIA Portal's Content Window groups phases cleanly.
- **Dedicated Region per Step:** Wrap **every individual step** in its own `REGION <Step number> : <Descriptive step text>` block (e.g., `REGION 1000 : Start load`, `REGION 60100 : Sequence timeout`) so every step is directly clickable in TIA Portal's Content Window.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// Consecutive magic numbers, no room to insert steps, no ELSE, no REGIONs
CASE #statStep OF
  0:
    IF #start THEN #statStep := 1; END_IF;
  1:
    #clamp := TRUE;
    IF #clamped THEN #statStep := 2; END_IF;
  2:
    #done := TRUE;
  99:
    #error := TRUE;
END_CASE;
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
FUNCTION_BLOCK "LoadSequence"
VAR CONSTANT
  STEP_IDLE : UInt := 0;
  STEP_LOAD_START : UInt := 1000;
  STEP_LOAD_CLAMP : UInt := 1010;
  STEP_DONE : UInt := 50000;
  STEP_ERR_GENERIC : UInt := 60000;
  STEP_ERR_TIMEOUT : UInt := 60100;
END_VAR
BEGIN
  REGION ===== STATE MACHINE =====
    CASE #statStep OF
      #STEP_IDLE:
        REGION ===== IDLE / INITIALIZATION =====
        END_REGION
        REGION 0 : Idle
          IF #execute THEN
            #statStep := #STEP_LOAD_START;
          END_IF;
        END_REGION

        REGION ===== LOAD =====
        END_REGION
      #STEP_LOAD_START:
        REGION 1000 : Start load
          #statClampRequest := TRUE;
          #statStep := #STEP_LOAD_CLAMP;
        END_REGION

      #STEP_LOAD_CLAMP:
        REGION 1010 : Check for clamping
          IF #isClamped THEN
            #statStep := #STEP_DONE;
          ELSIF #instClampTimeout.Q THEN
            #statStep := #STEP_ERR_TIMEOUT;
          END_IF;
        END_REGION

        REGION ===== DONE =====
        END_REGION
      #STEP_DONE:
        REGION 50000 : Sequence done
          #statIsDone := TRUE;
          IF NOT #execute THEN
            #statStep := #STEP_IDLE;
          END_IF;
        END_REGION

        REGION ===== ERROR =====
        END_REGION
      #STEP_ERR_GENERIC:
        REGION 60000 : Step number error
          #statHasError := TRUE;
          IF #resetError THEN
            #statHasError := FALSE;
            #statStep := #STEP_IDLE;
          END_IF;
        END_REGION

      #STEP_ERR_TIMEOUT:
        REGION 60100 : Sequence timeout
          #statHasError := TRUE;
          IF #resetError THEN
            #statHasError := FALSE;
            #statStep := #STEP_IDLE;
          END_IF;
        END_REGION

      ELSE
        #statStep := #STEP_ERR_GENERIC;
    END_CASE;
  END_REGION
END_FUNCTION_BLOCK
```

---

<a id="cc024"></a>
### CC024 — ❗ Rule: Never Reference Internal Sequence Step Numbers Externally
External blocks **MUST NOT** inspect or branch on another block's internal sequence step number (e.g., `statStep = 1010` or `statStep >= 2000`, which also violates `PLC-DA006`). Sequences **MUST** expose semantic status outputs (e.g., `isLoading`, `isClamping`, `isDone`) or a public Named Value Data Type (`nvt*`) phase so internal step renumbering never breaks external consumers.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// Tight coupling to another FB's internal step numbers — breaks if steps change
IF (#instLoadSequence.statStep >= 1000) AND
   (#instLoadSequence.statStep < 2000) THEN
  #allowRobotEntry := FALSE;
END_IF;
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
// Decoupled semantic output on LoadSequence:
// #isLoadZoneBusy := (#statStep >= #STEP_LOAD_START) AND (#statStep <= #STEP_LOAD_END);

// External consumer reads only the semantic contract:
#allowRobotEntry := NOT #instLoadSequence.isLoadZoneBusy;
```

---

<a id="cc025"></a>
### CC025 — 💡 Recommendation: Single State-Mutation Point in State Machines
Inside a sequence FB, `#statStep` **SHOULD** be modified in a single, predictable place (the main state-machine `CASE` or a dedicated state-transition region) — not overwritten from scattered `IF` blocks across multiple unrelated regions. Supervision regions should raise semantic request flags (e.g., `#tempRequestAbort`, `#tempHasTimeout`) that the state machine evaluates explicitly.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
REGION Supervision
  IF #isEmergencyStop THEN
    #statStep := #STEP_ERR_SAFETY; // Hidden jump outside the CASE
  END_IF;
END_REGION

REGION Reset handling
  IF #reset THEN
    #statStep := #STEP_IDLE;       // Second mutation site
  END_IF;
END_REGION

REGION State machine
  CASE #statStep OF
    // Third mutation site — hard to trace which condition won on the same scan
  END_CASE;
END_REGION
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
REGION Supervision
  #tempAbortToSafetyError := #isEmergencyStop;
END_REGION

REGION State machine
  // Single authoritative transition block — deterministic priority every scan
  IF #tempAbortToSafetyError THEN
    #statStep := #STEP_ERR_SAFETY;
  ELSE
    CASE #statStep OF
      #STEP_IDLE:
        IF #execute THEN
          #statStep := #STEP_LOAD_START;
        END_IF;
      #STEP_ERR_SAFETY:
        IF #resetError
          AND NOT #isEmergencyStop
        THEN
          #statStep := #STEP_IDLE;
        END_IF;
      ELSE
        #statStep := #STEP_ERR_GENERIC;
    END_CASE;
  END_IF;
END_REGION
```

---

## 7. Commissioning & Technical-Debt Hygiene

<a id="cc026"></a>
### CC026 — ❗ Rule: Isolated Test Data Blocks (`_TESTING` and `_TESTING_SAFETY`)
Temporary commissioning, simulation, and debug tags **MUST** be isolated in dedicated global test Data Blocks:
- `_TESTING` — Standard (non-safety) commissioning/simulation tags only.
- `_TESTING_SAFETY` — Fail-safe commissioning tags only, **subject to Tier 1 Siemens Safety Guideline V1.6** (requires explicit safety-engineer approval, disabled *"Writable from HMI/OPC UA"*, and strict F-data isolation).
- **Strict Separation:** Never mix standard and fail-safe test variables across these DBs.
- **No Library or Production Usage:** Reusable/library blocks **MUST NOT** reference test DBs (`PLC-RU004`, `PLC-DA005`). Both test DBs and all references to them **MUST** be completely deleted before SAT and production handover (`PLC-DA009`).

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// Test overrides scattered inside production DBs and mixed with safety signals
DATA_BLOCK "MachineConfig"
VAR
  nominalSpeed : Real;
  debugBypassSensor : Bool;     // Test flag mixed into production DB
  debugOverrideEStop : Bool;    // Safety override mixed into standard DB
END_VAR
BEGIN
END_DATA_BLOCK
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
// Dedicated standard commissioning DB — strictly isolated & deleted before SAT
DATA_BLOCK "_TESTING"
VAR
  simulateInfeedSensor : Bool;
  overrideVelocitySetpoint : Real;
END_VAR
BEGIN
END_DATA_BLOCK

// Fail-safe commissioning tags belong ONLY in a separate "_TESTING_SAFETY" F-DB
// (requires safety-engineer approval, HMI/OPC UA write disabled, deleted before SAT).
```

---

<a id="cc027"></a>
### CC027 — ❗ Rule: Standardized `TODO` Comments for Pending Work
Every code segment requiring a future change, verification, removal, or review **MUST** be marked with a searchable, accountable `TODO` comment in the exact format:

```scl
// TODO YYYY-MM-DD XXX: Clear description of what must be changed, tested, deleted, or reviewed.
```

- **`TODO`:** Exact uppercase keyword (searchable via TIA Portal Find & Replace).
- **`YYYY-MM-DD`:** ISO 8601 date when the pending item was recorded.
- **`XXX`:** Three-letter initials or identifier of the accountable owner.
- **Pair Temporary Overrides with Test Tags:** Any `TODO` guarding a commissioning override, simulation flag, or temporary value **MUST** reference a tag in `_TESTING` (or approved `_TESTING_SAFETY`) in the adjacent code so deleting the test DB acts as a compiler-enforced pre-SAT audit gate.
- **No Vague or Hidden `TODO`s:** Comments like `// TODO fix this` or `TODO`s inside disabled/encrypted sections are prohibited.
- **Pre-SAT Gate:** Before SAT and production handover, scan the entire project for `TODO` and resolve every entry (or obtain formal written approval to defer).

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// TODO fix sensor later
IF TRUE THEN // temporary bypass until hardware arrives
  #statPartDetected := TRUE;
END_IF;
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
// TODO 2026-12-24 JDO: Remove simulated sensor override once optical sensor is wired and tested.
IF #isPhysicalSensorActive
  OR "_TESTING".simulateInfeedSensor
THEN
  #statPartDetected := TRUE;
ELSE
  #statPartDetected := FALSE;
END_IF;
```

---

## 8. SCL Expression, Conditional & State-Machine Dispatch Rules

<a id="cc028"></a>
### CC028 — ❗ Rule: Parenthesize Comparison and Relational Expressions
Every comparison or relational expression using `=`, `<>`, `<`, `<=`, `>`, or `>=` **MUST** be encapsulated in parentheses `()` (aligning with `PLC-NF014` Item 3). Explicit parentheses eliminate ambiguity about operator precedence, simplify online monitoring in TIA Portal, and make compound expressions immediately scannable.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// Unparenthesized comparisons obscure precedence in compound logic
IF #actualSpeed > #MIN_SPEED AND #actualSpeed <= #MAX_SPEED OR #errorCode <> 16#0000 THEN
  #isWithinWindow := #actualPosition >= #LOW_LIMIT AND #actualPosition <= #HIGH_LIMIT;
END_IF;
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
// Every comparison is clearly encapsulated in parentheses ()
IF (
    (#actualSpeed > #MIN_SPEED)
    AND (#actualSpeed <= #MAX_SPEED)
  )
  OR (#errorCode <> #STATUS_OK)
THEN
  #isWithinWindow := (#actualPosition >= #LOW_LIMIT)
    AND (#actualPosition <= #HIGH_LIMIT);
END_IF;
```

---

<a id="cc029"></a>
### CC029 — ❗ Rule: Multi-Line `IF ... THEN` With Leading Operators and Grouped Parentheses
Whenever an `IF` or `ELSIF` statement evaluates **multiple conditions** (aligning with `PLC-NF014` Item 6):
1. **One condition per line with leading logical operators:** Put each condition on its own 2-space-indented line and place the logical operator (`AND`, `OR`, `XOR`) **first on every continuation line** — never trailing at the end of the previous line. Place `THEN` on its own line at the same indentation level as `IF`.
2. **Grouped parentheses on new lines:** Whenever multiple conditions are grouped inside parentheses `( ... )`, put the grouped sub-conditions on **new lines** inside the parentheses and place the closing `)` on its own line so boolean grouping is visually unmistakable.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid this pattern:

```scl
// Multiple conditions packed on one line, trailing operators, and inline grouped parentheses
IF #enable AND #isConnected AND ((#turnLeft XOR #turnRight) OR (#isMaintenance AND #isManualMode)) THEN
  #allowDrive := TRUE;
END_IF;

// Trailing logical operators at end of lines make commenting/scanning error-prone
IF #isAutoMode AND
   (#actualPressure >= #MIN_PRESSURE) OR
   (#isOverrideActive AND #isDoorClosed) THEN
  #startPump := TRUE;
END_IF;
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern:

```scl
// Leading logical operators, one condition per line, grouped () on new lines, THEN on its own line
IF #enable
  AND #isConnected
  AND (
    (
      #turnLeft
      XOR #turnRight
    )
    OR (
      #isMaintenance
      AND #isManualMode
    )
  )
THEN
  #allowDrive := TRUE;
END_IF;

IF #isAutoMode
  AND (
    (#actualPressure >= #MIN_PRESSURE)
    OR (
      #isOverrideActive
      AND #isDoorClosed
    )
  )
THEN
  #startPump := TRUE;
END_IF;
```

---

<a id="cc030"></a>
### CC030 — ❗ Rule: Use `CASE` for Machine-Specific Logic & Sequences (`IF ... THEN` Only in Reusable / Library Code)
State machines in SCL can be dispatched either via `CASE` or via sequential `IF (#statStep = ...) THEN` blocks. Choose the mechanism strictly by scope (aligning with `PLC-DA016` and `PLC-DA017`):

- **Machine-Specific Logic & Sequences — `CASE` ONLY (Mandatory):**
  - All machine-specific logic, station control, and process orchestration sequences **MUST** be implemented with `CASE ... OF ... ELSE ... END_CASE;`.
  - **Fewer Typos & Built-In Fault Catch:** Mandatory `ELSE` catches invalid or mistyped step numbers automatically (`PLC-DA017`).
  - **Predictable Scan-by-Scan Execution:** Strictly one step executes per PLC cycle, making online monitoring, commissioning, and fault tracing deterministic.
  - **Cleaner Code:** Avoids repetitive `IF (#statStep = ...) THEN ... END_IF;` boilerplate across complex machine sequences.
- **Reusable Code, Library Elements & Self-Contained FBs — Sequential `IF ... THEN` Permitted:**
  - Inside **self-contained, reusable code** (functions, library elements, drivers, parsers, and reusable FBs — even with many steps such as a 30-step internal routine), sequential `IF (#statStep = #STEP_*) THEN` blocks are permitted when **multi-step progression within a single PLC scan** provides faster, lower-latency transitions.
  - **Trade-Offs & Guardrails:**
    - *Higher Computation Load:* Every `IF` condition is evaluated on every scan — monitor scan-time impact on large FBs.
    - *Explicit Invalid-Step Guard:* Because sequential `IF` blocks have no automatic `CASE ... ELSE` catch-all, track whether a valid step matched (e.g., `#tempIsValidStep`) and route unknown step numbers to `#STEP_ERR_GENERIC`.

| Aspect | `CASE` (Mandatory for Machine-Specific Logic) | Sequential `IF ... THEN` (Reusable / Library Code Only) |
| :--- | :--- | :--- |
| **Allowed Scope** | All machine-specific logic & station sequences | Self-contained functions, library elements & reusable FBs |
| **Transitions per Scan** | Strictly 1 step per PLC scan (deterministic) | Multiple steps possible in 1 scan (faster transitions) |
| **Typo / Invalid-Step Safety** | Automatic via mandatory `ELSE` (`PLC-DA017`) | Requires explicit invalid-step guard variable |
| **CPU Evaluation Load** | Low (single jump dispatch) | Higher (every `IF` evaluated every scan) |
| **Readability** | Compact, zero repetitive `END_IF` clutter | More verbose; requires disciplined `REGION` layout |

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid sequential `IF ... THEN` in a machine logic sequence (and without an invalid-step guard):

```scl
// Machine station sequence using sequential IF...THEN — prohibited for machine logic
FUNCTION_BLOCK "InfeedStationSequence"
BEGIN
  IF (#statStep = #STEP_IDLE) THEN
    IF #execute THEN
      #statStep := #STEP_LOAD_START;
    END_IF;
  END_IF;

  // Can execute in the SAME scan as STEP_IDLE, hiding intermediate machine states
  IF (#statStep = #STEP_LOAD_START) THEN
    #statClampRequest := TRUE;
    #statStep := #STEP_LOAD_CLAMP;
  END_IF;
  // No ELSE catch-all if #statStep holds an invalid value!
END_FUNCTION_BLOCK
```

> [!TIP]
> **✅ Correct (SCL) — Machine Logic Sequence (`CASE` — mandatory):**

```scl
// Machine logic sequences ALWAYS use CASE for 1-step-per-scan determinism and ELSE protection
FUNCTION_BLOCK "InfeedStationSequence"
BEGIN
  REGION ===== STATE MACHINE =====
    CASE #statStep OF
      #STEP_IDLE:
        REGION 0 : Idle
          IF #execute THEN
            #statStep := #STEP_LOAD_START;
          END_IF;
        END_REGION

      #STEP_LOAD_START:
        REGION 1000 : Start load
          #statClampRequest := TRUE;
          #statStep := #STEP_LOAD_CLAMP;
        END_REGION

      ELSE
        #statStep := #STEP_ERR_GENERIC;
    END_CASE;
  END_REGION
END_FUNCTION_BLOCK
```

> [!TIP]
> **✅ Correct (SCL) — Reusable / Library FB (Sequential `IF ... THEN` — permitted for fast single-scan transitions):**

```scl
// Reusable library FB: sequential IF...THEN allows multi-step completion in 1 scan
FUNCTION_BLOCK "LCom_TelegramParser"
VAR
  statStep : UInt := 0;
END_VAR
VAR_TEMP
  tempIsValidStep : Bool;
END_VAR
VAR CONSTANT
  STEP_IDLE : UInt := 0;
  STEP_CHECK_HEADER : UInt := 1000;
  STEP_EXTRACT_PAYLOAD : UInt := 1010;
  STEP_DONE : UInt := 50000;
  STEP_ERR_GENERIC : UInt := 60000;
END_VAR
BEGIN
  REGION Initialization
    #tempIsValidStep := FALSE;
  END_REGION

  REGION ===== INTERNAL STATE MACHINE =====
    REGION 0 : Idle
      IF (#statStep = #STEP_IDLE) THEN
        #tempIsValidStep := TRUE;
        IF #hasNewFrame THEN
          #statStep := #STEP_CHECK_HEADER;
        END_IF;
      END_IF;
    END_REGION

    REGION 1000 : Check header
      IF (#statStep = #STEP_CHECK_HEADER) THEN
        #tempIsValidStep := TRUE;
        IF #isHeaderValid THEN
          #statStep := #STEP_EXTRACT_PAYLOAD;
        ELSE
          #statStep := #STEP_ERR_GENERIC;
        END_IF;
      END_IF;
    END_REGION

    REGION 1010 : Extract payload
      IF (#statStep = #STEP_EXTRACT_PAYLOAD) THEN
        #tempIsValidStep := TRUE;
        #statPayloadLength := #headerLength;
        #statStep := #STEP_DONE;
      END_IF;
    END_REGION

    REGION 50000 : Done
      IF (#statStep = #STEP_DONE) THEN
        #tempIsValidStep := TRUE;
        #statIsParsed := TRUE;
        #statStep := #STEP_IDLE;
      END_IF;
    END_REGION

    REGION 60000 : Invalid step guard
      IF (#statStep = #STEP_ERR_GENERIC) THEN
        #tempIsValidStep := TRUE;
        #statHasError := TRUE;
      END_IF;

      IF NOT #tempIsValidStep THEN
        #statStep := #STEP_ERR_GENERIC;
      END_IF;
    END_REGION
  END_REGION
END_FUNCTION_BLOCK
```

---

<a id="cc031"></a>
### CC031 — 💡 Recommendation: Encapsulate Nested Conditionals Into Pure Helper Functions (`FC`)
When nested `IF / ELSIF / ELSE` decision trees evaluate a cohesive domain rule (such as speed-zone classification, tolerance grading, or operating-mode permissives), encapsulate that nested conditional logic into a descriptively named, pure helper Function (`FC`, [`CC011`](#cc011)) instead of embedding it inline inside a larger block. Extracting decision trees clarifies intent at the call site, eliminates deep nesting ([`CC013`](#cc013)), enables isolated unit testing, and promotes reuse ([`CC010`](#cc010)).

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid burying nested decision trees inline inside a sequence or controller FB:

```scl
// Deeply nested speed-limit classification obscures the main control flow
REGION Speed selection
  IF #isAutoMode THEN
    IF (#partWeightKg > #HEAVY_PART_THRESHOLD_KG) THEN
      IF #isHighFrictionBelt THEN
        #tempTargetSpeed := #SPEED_HEAVY_HIGH_FRICTION;
      ELSE
        #tempTargetSpeed := #SPEED_HEAVY_STANDARD;
      END_IF;
    ELSE
      IF #isEconomyMode THEN
        #tempTargetSpeed := #SPEED_LIGHT_ECONOMY;
      ELSE
        #tempTargetSpeed := #SPEED_LIGHT_FAST;
      END_IF;
    END_IF;
  ELSE
    #tempTargetSpeed := #SPEED_MANUAL_JOG;
  END_IF;
END_REGION
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern (encapsulate the nested decision tree into a pure, descriptive `FC`):

```scl
FUNCTION "CalculateConveyorTargetSpeed" : Real
VAR_INPUT
  isAutoMode : Bool;
  isHighFrictionBelt : Bool;
  isEconomyMode : Bool;
  partWeightKg : Real;
END_VAR
VAR CONSTANT
  HEAVY_PART_THRESHOLD_KG : Real := 25.0;
  SPEED_MANUAL_JOG : Real := 15.0;
  SPEED_HEAVY_HIGH_FRICTION : Real := 40.0;
  SPEED_HEAVY_STANDARD : Real := 30.0;
  SPEED_LIGHT_ECONOMY : Real := 60.0;
  SPEED_LIGHT_FAST : Real := 85.0;
END_VAR
BEGIN
  REGION Description header
    //=======================================================================
    // Title:            CalculateConveyorTargetSpeed
    // Comment/Function: Pure FC selecting conveyor target speed by part/mode
    //=======================================================================
  END_REGION Description header

  REGION Speed classification
    IF NOT #isAutoMode THEN
      #CalculateConveyorTargetSpeed := #SPEED_MANUAL_JOG;
      RETURN;
    END_IF;

    IF (#partWeightKg > #HEAVY_PART_THRESHOLD_KG) THEN
      IF #isHighFrictionBelt THEN
        #CalculateConveyorTargetSpeed := #SPEED_HEAVY_HIGH_FRICTION;
      ELSE
        #CalculateConveyorTargetSpeed := #SPEED_HEAVY_STANDARD;
      END_IF;
      RETURN;
    END_IF;

    IF #isEconomyMode THEN
      #CalculateConveyorTargetSpeed := #SPEED_LIGHT_ECONOMY;
    ELSE
      #CalculateConveyorTargetSpeed := #SPEED_LIGHT_FAST;
    END_IF;
  END_REGION
END_FUNCTION

// Call site stays flat, self-documenting, and easy to follow:
REGION Speed selection
  #tempTargetSpeed := "CalculateConveyorTargetSpeed"(isAutoMode := #isAutoMode,
                                                     isHighFrictionBelt := #isHighFrictionBelt,
                                                     isEconomyMode := #isEconomyMode,
                                                     partWeightKg := #actualPartWeightKg);
END_REGION
```

---

<a id="cc032"></a>
### CC032 — ❗ Rule: Validate Preconditions and Return Early (`RETURN`) in Functions (`FC`)
Pure Functions (`FC`) **MUST** validate error conditions and invalid inputs at the top of the block using **guard clauses** and exit immediately via `RETURN;` rather than wrapping the entire body inside nested `IF ... THEN ... ELSE` pyramids:
- **Flat Happy Path & Faster Execution:** Invalid inputs abort in minimal CPU cycles and keep normal computation unindented and easy to read.
- **Assign Every Output Before Returning (`PLC-DA008`):** Before every early `RETURN;`, assign deterministic values to the `FC` return value and every `VAR_OUTPUT` parameter (`error`, `status`, etc.) so no output is ever left uninitialized — and ensure each output is written once per execution path.
- **Important `FB` Caution (`CC015`, `CC016`):** Do **NOT** use early `RETURN;` inside stateful Function Blocks (`FB`) in any way that bypasses unconditional cyclic timer/edge-detector calls (`TON`/`TOF`/`TP`/`R_TRIG`/`F_TRIG`) or `REGION Output mapping`.

> [!CAUTION]
> **❌ Incorrect (SCL)** — Avoid wrapping the entire function body in nested `IF ... THEN ... ELSE` blocks:

```scl
FUNCTION "CalculateRatio" : Real
VAR_INPUT
  numerator : Real;
  denominator : Real;
  maximumLimit : Real;
END_VAR
VAR_OUTPUT
  error : Bool;
  status : Word;
END_VAR
VAR CONSTANT
  MIN_DIVISOR : Real := 0.001;
  STATUS_OK : Word := 16#0000;
  ERR_DIV_BY_ZERO : Word := 16#8201;
  ERR_INVALID_LIMIT : Word := 16#8202;
END_VAR
BEGIN
  REGION Computation
    IF (#maximumLimit > 0.0) THEN
      IF (ABS(#denominator) > #MIN_DIVISOR) THEN
        #CalculateRatio := MIN(IN1 := #numerator / #denominator, IN2 := #maximumLimit);
        #error := FALSE;
        #status := #STATUS_OK;
      ELSE
        #CalculateRatio := 0.0;
        #error := TRUE;
        #status := #ERR_DIV_BY_ZERO;
      END_IF;
    ELSE
      #CalculateRatio := 0.0;
      #error := TRUE;
      #status := #ERR_INVALID_LIMIT;
    END_IF;
  END_REGION
END_FUNCTION
```

> [!TIP]
> **✅ Correct (SCL)** — Follow this pattern (fail-fast guard clauses with early `RETURN` and a flat happy path):

```scl
FUNCTION "CalculateRatio" : Real
VAR_INPUT
  numerator : Real;
  denominator : Real;
  maximumLimit : Real;
END_VAR
VAR_OUTPUT
  error : Bool;
  status : Word;
END_VAR
VAR CONSTANT
  MIN_DIVISOR : Real := 0.001;
  STATUS_OK : Word := 16#0000;
  ERR_DIV_BY_ZERO : Word := 16#8201;
  ERR_INVALID_LIMIT : Word := 16#8202;
END_VAR
BEGIN
  REGION Guard clauses
    IF (#maximumLimit <= 0.0) THEN
      #error := TRUE;
      #status := #ERR_INVALID_LIMIT;
      #CalculateRatio := 0.0;
      RETURN;
    END_IF;

    IF (ABS(#denominator) <= #MIN_DIVISOR) THEN
      #error := TRUE;
      #status := #ERR_DIV_BY_ZERO;
      #CalculateRatio := 0.0;
      RETURN;
    END_IF;
  END_REGION

  REGION Computation
    #error := FALSE;
    #status := #STATUS_OK;
    #CalculateRatio := MIN(IN1 := #numerator / #denominator, IN2 := #maximumLimit);
  END_REGION
END_FUNCTION
```
