---
name: wincc-unified-hmi
description: >-
  Guides SIMATIC WinCC Unified HMI screen, faceplate, tag, library, and JavaScript
  engineering in accordance with Siemens WinCC Unified HMI Style Guide V1.0
  (81318674, Tier 2 authority). Use when naming HMI screens/faceplates/objects,
  structuring HMI libraries, or writing/reviewing WinCC Unified JavaScript scripts.
  Do NOT use for PLC SCL/LAD programming, F-CPU safety logic, or legacy WinCC
  Comfort/Advanced VBScript projects.
---

# WinCC Unified HMI Engineering

## Prerequisites
Read [siemens-hmi-unified-v1.0.md](../../../knowledge/siemens-hmi-unified-v1.0.md) and [naming-and-prefixes.md](../../../knowledge/naming-and-prefixes.md).

## Resources & Templates (`./resources/`)
- Event-driven WinCC Unified JavaScript template: [unified-script-template.js](./resources/unified-script-template.js)
- Faceplate & Screen Design Checklist: [faceplate-interface-checklist.md](./resources/faceplate-interface-checklist.md)

## Note on Optional TIA Portal MCP
`tiaportal-mcp` targets PLC software/hardware; WinCC Unified HMI screen and JavaScript workflows remain file- and checklist-driven. If `simatic-tiaportal` MCP tools are connected, you may optionally use read-only PLC tools (`GetSoftwareTree`, `GetSourceType`) to verify external PLC tag/UDT names bound to HMI faceplates.

## Workflow
1. **Verify Environment & Globalization (`HMI-ES001`, `HMI-GL001`–`GL003`):**
   - Enforce English (US) editing and reference language; supply visible texts in every active project language.
2. **Apply WinCC Unified Casing & Prefixes (`HMI-NF001`–`NF011`):**
   - HMI objects (`UpperCamelCase`, `HMI-NF005`): Screens, Faceplates, HMI tag tables, Text/Graphic lists, Graphics, Dynamic SVGs, Global Scripts, Scheduled tasks, Parameter set types, Logs, Layers, Custom Controls.
   - Code elements & tags (`lowerCamelCase`, `HMI-NF006`): Internal/DataSet/HMI tags, HMI data types, Faceplate/Graphic containers & interfaces, screen elements.
   - Apply exact `HMI-NF007` prefixes from [siemens-hmi-unified-v1.0.md](../../../knowledge/siemens-hmi-unified-v1.0.md):
     - System-wide HMI tags `srv*`, faceplate containers `inst*`, graphic containers `gfxInst*`, graphic types & HMI UDTs `type*`, external PLC tags unprefixed.
     - Basic objects (`txt`, `pg`, `gfx`, `rec`, `cir`, `ln`, ...), Elements (`io`, `btn`, `swi`, `cb`, `rb`, `sld`, ...), Controls (`ctlAlarmView`, `ctlTrendView`, `ctlSysDiag`, `sw`, `grp`, ...), Faceplate Property Interfaces (`color`, `list`, `cfgStr`, `int`, `auth`, `bool`, `real`, `uint`).
   - Include `HMI-NF003` developer info headers in Global Scripts and Faceplate scripts; prefix **every** library type and master copy with `L<Name>_` (≤ 8 chars incl. `L`, `HMI-NF004`) — including Screens, Faceplates, **HMI UDTs (`L<Name>_type*`)**, **Graphic types (`L<Name>_type*`)**, Global Scripts, Tag Tables, and Text/Graphic lists.
3. **Enforce Reusability, Architecture & Runtime Performance:**
   - Version reusable components via Libraries (`HMI-RU002`) and keep only released types in released projects (`HMI-RU003`).
   - Group related screens/faceplates into folders (`HMI-DA001`) and remove all unused screens, tags, and dead scripts (`HMI-DA009`).
   - Set `Visible = false` by default on all elements with dynamized visibility (`HMI-PE017`) — **except** Alarm Control columns and Function/Toolbar/Status bar elements.
   - **Never use cyclic script triggers** (`HMI-PE018`); trigger scripts strictly on tag-change or UI events.
   - `[VERIFY ON WEB: Siemens Entry-ID 81318674 newer HMI Style Guide (> V1.0, 03/2023) and Entry-ID 109758536 WinCC Unified JavaScript Scripting Tips & Tricks for TIA Portal V20/V21]`

## Output Format
Provide:
1. Screen/Faceplate Object & Interface Naming Table (`Object Type`, `Identifier`, `Prefix Rule`, `Binding/Notes`).
2. Event-driven WinCC Unified JavaScript snippet (with `NF003` header and zero cyclic triggers) when scripting is requested.
3. Compliance Checklist Summary.

## Validation Checklist
- [ ] All HMI objects `UpperCamelCase`, all elements/tags/interfaces `lowerCamelCase` with exact `HMI-NF007` prefixes.
- [ ] Dynamized-visibility elements default to `Visible = false` (respecting `HMI-PE017` toolbar/alarm exceptions).
- [ ] Zero cyclic triggers (`HMI-PE018`), zero unused elements (`HMI-DA009`), only released library types (`HMI-RU003`).
