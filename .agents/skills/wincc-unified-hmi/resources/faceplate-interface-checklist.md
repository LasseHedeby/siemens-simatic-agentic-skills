# WinCC Unified Faceplate & Screen Design Checklist

**Authority:** Siemens *HMI-Projecting Style Guide based on SIMATIC WinCC Unified* (`81318674`, V1.0, 03/2023).

## 1. Globalization & Library Gate
- [ ] `HMI-ES001` / `HMI-GL002`: Editing and reference language set to `English (United States)`.
- [ ] `HMI-GL003`: All visible labels, tooltips, and alarm texts supplied in every active project language.
- [ ] `HMI-NF004`: Library prefix `L<Name>_` (≤ 8 chars incl. `L`) applied to every library type and master copy.
- [ ] `HMI-RU002` / `HMI-RU003`: Reusable screens/faceplates/scripts versioned in Libraries; **only released types** remain in released projects.
- [ ] `HMI-DA001` / `HMI-DA009`: Grouped cleanly in folders; all unused screens, tags, dead scripts, and commented-out code removed.

## 2. Object, Tag & Interface Naming (`HMI-NF005`–`NF007`)
- [ ] **Objects (`UpperCamelCase`):** Screens, Faceplates, Tag Tables, Text/Graphic Lists, Global Scripts, Logs, Layers, Dynamic SVGs.
- [ ] **Code Elements (`lowerCamelCase`):** Internal tags, DataSet tags, HMI UDTs (`type*`), Faceplate/Graphic containers (`inst*`, `gfxInst*`), screen elements.
- [ ] **System-Wide HMI Tags:** Prefixed with `srv*` (e.g., `srvStationName`); external PLC tags remain unprefixed.
- [ ] **Screen/Faceplate Elements Prefixed:**
  - Basic objects: `txt`, `rec`, `cir`, `ln`, `gfx`, `pg`, `pgln`, ...
  - Elements: `btn`, `io`, `txtio`, `swi`, `cb`, `rb`, `bar`, `gau`, `sld`, `ta`, `lb`, `clk`
  - Controls: `ctlAlarmView`, `ctlSysDiag`, `ctlTrendView`, `ctlParameterSet`, `ctlUserView`, `ctlWatchTable`, `sw`, `grp`, `gfxio`, `dtio`
- [ ] **Faceplate Property Interface Prefixed (Table 5-7):** `color*`, `list*`, `cfgStr*`, `int*`, `auth*`, `bool*`, `real*`, `uint*`.

## 3. Runtime Performance (`HMI-PE017`, `HMI-PE018`)
- [ ] `HMI-PE017`: Every element with dynamized visibility has default `Visible = false` (**except** Alarm Control columns and Function/Toolbar/Status bar items, which must stay `Visible = true`).
- [ ] `HMI-PE018`: **Zero cyclic script triggers** (`setInterval` / cyclic schedule triggers avoided); all scripts are strictly event-driven (tag change or UI event).
- [ ] `HMI-NF003`: Developer header comment block present in every Global Script and Faceplate script.
