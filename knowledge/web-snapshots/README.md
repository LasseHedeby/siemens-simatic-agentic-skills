# Dated Web Knowledge Snapshots

This directory stores dated, externally verified snapshots fetched from official Siemens Industry Online Support (SIOS) entries to bridge version gaps between the local `./docs/` archive and current TIA Portal releases.

## Snapshot Naming Convention
`YYYY-MM-<topic-slug>.md` — every file must include:
- Verification date (`YYYY-MM-DD`)
- Official source URL(s) and SIOS Entry-ID(s)
- Exact document/software version verified
- Summary of deltas against `./docs/`

## Pending `[VERIFY ON WEB]` Sources (Checked Against Dec 2026)

| Priority | Topic | Official Siemens Source / URL | Why Needed |
| :---: | :--- | :--- | :--- |
| High | Latest **Programming Guideline**, **PLC Style Guide**, & **HMI Style Guide** | `https://support.industry.siemens.com/cs/ww/en/view/81318674` | Local Programming Guideline is V1.6 (12/2018) and HMI Style Guide is V1.0 (03/2023); check for updates beyond PLC Style Guide V2.1.0 (04/2025). |
| High | Latest **Safety Programming Guideline** | `https://support.industry.siemens.com/cs/ww/en/view/109750255` | Check updates beyond V1.6 (07/2024), TIA V20/V21 Safety Units, and S7-1200 G2 Fail-Safe support. |
| Medium | **TIA Portal V20 / V21** & **S7-1200 G2** SCL/NVT capabilities | SIOS *TIA Portal V20/V21 What's New* & *S7-1200 G2 System Manual* | Verify Named Value Data Type (NVT) support and S7-1200 G2 vs. S7-1500 feature parity. |
| Medium | **Library Guideline** & **LGF** block templates | `https://support.industry.siemens.com/cs/ww/en/view/109747503` & `.../view/109479728` | Referenced by Style Guide V2.1.0 (`NF004`, `DA011`, `DA015`) for official PLCopen templates. |
| Low | **WinCC Unified JS Tips** & **TIA Test Suite Advanced** | `https://support.industry.siemens.com/cs/ww/en/view/109758536` & TIA Test Suite docs | WinCC Unified JavaScript best practices and automated Style Guide Checker rulesets. |
