# Siemens WinCC Unified HMI Style Guide V1.0 Reference

**Source:** `docs/81318674_HMI_Styleguide_DOC_v10_en.pdf` (Entry-ID `81318674`, V1.0, 03/2023).
**Scope:** Projects and libraries in TIA Portal configured with **SIMATIC WinCC Unified** (not legacy WinCC Comfort/Advanced).

---

## 1. Environment, Globalization & Library Rules
- `HMI-ES001` (Rule): TIA Portal UI language set to English.
- `HMI-GL001`–`GL003` (Rules): Consistent English (US) editing/reference language across PLC & HMI; supply texts in all active project languages.
- `HMI-NF001`–`NF003` (Rules): Unique English identifiers, meaningful comments/properties, and `NF003` developer info header in scripts.
- `HMI-NF004` (Rule): Library prefix `L<Name>_` (≤ 8 chars incl. `L`) applies to **every** type and master copy in an HMI library — including Screens, Faceplates (`LExample_<Name>`), **HMI UDTs (`LExample_type<Name>`)**, **Graphic types (`LExample_type<Name>`)**, Global Scripts, Tag Tables, and Text/Graphic lists (excluding standalone demo/example elements).
- `HMI-RU002` (Rule): Version reusable HMI components entirely via Libraries.
- `HMI-RU003` (Rule): Keep only **released** library types in released projects.
- `HMI-RU007` / `RU008` (Rec): Project independently from hardware; use templates.
- `HMI-DA001` (Rule): Group related screens and faceplates logically into folders.
- `HMI-DA009` (Rule): Keep only used elements in released projects (delete unused screens, tags, scripts, and commented-out code).

---

## 2. Casing & Core Variable Prefixes (`HMI-NF005`–`NF007`)
- **`UpperCamelCase` (`HMI-NF005`):** HMI tag tables, HMI text & graphic lists, Graphics, Dynamic SVGs, Screens, Faceplates, Global Scripts, Scheduled tasks, Parameter set types, Logs, Layers, Custom Controls. *(Max 3 underscores for specialization.)*
- **`lowerCamelCase` (`HMI-NF006`):** Variables/tags (exception: PLC drag-and-drop variables keep PLC casing), PLC/HMI data types, STRUCTs, Internal HMI tags, DataSet tags, Faceplate Containers & Tag/Property Interfaces, Graphic Containers, screen/faceplate elements.

| Scope / Element | Prefix | Example |
| :--- | :--- | :--- |
| External PLC tags | *(none — follow PLC Style Guide)* | `conveyorSpeedActual` |
| System-wide HMI tags | `srv` | `srvStationName` |
| Faceplate container | `inst` | `instMotorInflow` |
| Graphic container | `gfxInst` | `gfxInstPipeInflow` |
| Graphic type & HMI data type declaration | `type` *(inner members unprefixed)* | `typeDiagnostic` |

---

## 3. Screen & Faceplate Object Prefixes (`HMI-NF007`, Tables 5-4 to 5-7)

### Basic Objects (Table 5-4)
| Object | Prefix | Object | Prefix |
| :--- | :--- | :--- | :--- |
| Text box | `txt` | Rectangle | `rec` |
| Polygon | `pg` | Circle segment | `cirs` |
| Graphic view | `gfx` | Circle | `cir` |
| Circular arc | `cirln` | Ellipse segment | `ells` |
| Line | `ln` | Ellipse | `ell` |
| Elliptical arc | `ellln` | Polyline | `pgln` |

### Elements (Table 5-5)
| Element | Prefix | Element | Prefix |
| :--- | :--- | :--- | :--- |
| IO field | `io` | Button | `btn` |
| Gauge | `gau` | Radio button | `rb` |
| Symbolic IO field | `txtio` | Switch | `swi` |
| Clock | `clk` | Touch area | `ta` |
| List box | `lb` | Bar | `bar` |
| Check box | `cb` | Slider | `sld` |

### Controls (Table 5-6)
| Control | Prefix | Control | Prefix |
| :--- | :--- | :--- | :--- |
| Alarm control | `ctlAlarmView` | Parameter set control | `ctlParameterSet` |
| System diagnostics control | `ctlSysDiag` | Graphics IO field | `gfxio` |
| Trend control | `ctlTrendView` | Date/Time field | `dtio` |
| Process control | `ctlTabel` *(sic in V1.0 PDF; confirm `ctlTable` if preferred)* | User view | `ctlUserView` |
| Web control | `ctlBrowser` | Watch table | `ctlWatchTable` |
| Media player | `ctlMediaPlayer` | Generic Control | `ctl` |
| Screen window | `sw` | Groups | `grp` |
| Faceplate container | `inst` | | |

### Faceplate Property Interface Prefixes (Table 5-7)
| Data Type | Prefix | Data Type | Prefix |
| :--- | :--- | :--- | :--- |
| Color | `color` | Authorization | `auth` |
| Resource list | `list` | Boolean | `bool` |
| Configuration string | `cfgStr` | Floating-point number | `real` |
| 64-bit integer | `int` | Unsigned 64-bit integer | `uint` |

---

## 4. WinCC Unified Runtime Performance Rules (`HMI-PE017`, `HMI-PE018`)
- **`HMI-PE017` (Rule — Visibility `false` for Dynamized Visibility):**
  - Set `Visible = false` by default for every screen/faceplate element whose visibility is dynamized, reducing initial screen-load render cost.
  - **Mandatory Exceptions (do NOT set `Visible = false`):**
    1. Columns in **Alarm control**
    2. Elements in **Function bar / Toolbar** or **Information bar / Status bar** (e.g., on Alarm control or Trend control) — setting `Visible = false` prevents runtime loading and breaks dynamization.
- **`HMI-PE018` (Rule — No Cyclic Script Triggers):**
  - **Never** trigger JavaScript scripts on cyclic timers; trigger strictly on tag value change or UI events to avoid unnecessary runtime CPU load.

> `[VERIFY ON WEB: Siemens Entry-ID 81318674 newer WinCC Unified HMI Style Guide (> V1.0, 03/2023) and Entry-ID 109758536 WinCC Unified JavaScript Scripting Tips & Tricks for TIA Portal V20/V21]`
