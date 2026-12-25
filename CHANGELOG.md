# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [v0.2] - 2026-12-25

### Added
- **Optional TIA Portal MCP Companion Plugin (`plugins/simatic-tia-mcp/`):** Adds plug-and-play integration with [`heilingbrunner/tiaportal-mcp`](https://github.com/heilingbrunner/tiaportal-mcp) supporting both **Windows/WSL2 direct Stdio** and **Linux/remote Streamable HTTP** (via `start-tiaportal-mcp-http.ps1` using `supergateway` or `mcp-proxy`), cross-platform installers (`scripts/install-tia-mcp-plugin.sh`, `scripts/install-tia-mcp-plugin.ps1`), MCP safety/approval rules, third-party attribution, and the `tiaportal-mcp-bridge` skill.
- **Dual-Mode Core Skills & SIMATIC SD (`.s7dcl`) Support:** Upgraded core skills to use `simatic-tiaportal` MCP tools when connected while remaining 100% offline-first on local source files; added `.s7dcl` support to `audit_simatic.py`.
- **Clean Code Visuals, Anchors & Formatting Rules:** Added GFM callout banners (`❌`/`✅`), anchored Quick-Reference links, library prefix clarifications (`PLC-NF004`/`HMI-NF004` for UDTs/NVTs/HMI types), and `CC028`/`CC029` SCL conditional formatting rules + auditor checks.

## [v0.1] - 2026-12-25

### Added
- **Always-On Workspace Rules (`AGENTS.md`):** 4-tier conflict precedence (`Safety V1.6` > `PLC/HMI Style Guides` > `Guideline V1.6` > `Clean-Code.md`), core engineering constraints, and mandatory human approval gates.
- **SIMATIC PLC Clean Code Guidelines (`docs/Clean-Code.md`):** Initial V1.0 specification with 27 rules/recommendations (`CC001`–`CC027`) and Incorrect vs. Correct TIA Portal SCL code samples.
- **Distilled Reference Knowledge (`knowledge/`):** Reference summaries for PLC Style Guide V2.1.0, Safety Guideline V1.6, WinCC Unified HMI Style Guide V1.0, S7-1200/1500 architecture, unified naming/prefix matrices, and a `[VERIFY ON WEB]` Siemens SIOS checklist.
- **4 Production Starter Skills (`.agents/skills/`):**
  - `simatic-scl-author` with 4 verified `.scl` templates (`execute`, `enable`, state-machine sequence, pure `ARRAY[*]` FC).
  - `simatic-safety-review` with Safety V1.6 review checklist and Standard-side coupling DB reference example.
  - `wincc-unified-hmi` with event-driven JavaScript template and faceplate design checklist.
  - `simatic-code-audit` with zero-dependency Python 3 CLI auditor (`scripts/audit_simatic.py`) and FAT/SAT report template.
- **Plugin Installer & Validation:** Global Antigravity plugin installer (`scripts/install-plugin.sh`) and repository validation script (`scripts/validate.sh`) verifying templates, skill frontmatter, and Markdown links.
