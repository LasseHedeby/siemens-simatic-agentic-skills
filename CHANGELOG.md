# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
