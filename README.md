# Siemens SIMATIC Agentic Skills

[![Version](https://img.shields.io/badge/version-v0.3-blue.svg)](https://github.com/LasseHedeby/siemens-simatic-agentic-skills/releases/tag/v0.3)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)
[![Platform](https://img.shields.io/badge/SIMATIC-S7--1200%20%7C%20S7--1500-009999.svg)](https://support.industry.siemens.com/cs/ww/en/view/81318674)
[![Language](https://img.shields.io/badge/IEC%2061131--3-SCL-005f87.svg)](./docs/Clean-Code.md)
[![HMI](https://img.shields.io/badge/WinCC-Unified-2c7be5.svg)](./knowledge/siemens-hmi-unified-v1.0.md)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab.svg?logo=python&logoColor=white)](./.agents/skills/simatic-code-audit/scripts/audit_simatic.py)

A layered AI agent workspace and reusable **Antigravity** skill set for **Siemens SIMATIC S7-1200 / S7-1500** PLC software engineering, **STEP 7 Safety**, **WinCC Unified HMI**, and **IEC 61131-3 / SCL Clean Code** (`CC001`–`CC032`).

---

## Architecture & Authority Precedence

The workspace uses a three-layer progressive-disclosure design so always-on context stays compact while detailed reference specs and workflows load only when needed:

```mermaid
flowchart TD
    User["Engineering Task"] --> Rules["Layer 1: Always-On Rules\nAGENTS.md"]
    Rules --> Skills["Layer 2: On-Demand Skills\n.agents/skills/*/SKILL.md"]
    Skills --> Knowledge["Layer 3: Reference Knowledge\nknowledge/*.md & docs/Clean-Code.md"]
```

Whenever two standards disagree, the higher tier **always** takes precedence:

| Tier | Authority | Document / Standard |
| :---: | :--- | :--- |
| **1** | **Functional Safety & Statutory** | IEC 61508 / ISO 13849, *SIMATIC Safety – Configuring and Programming*, Siemens Safety Programming Guideline V1.6 (`109750255`) |
| **2** | **Official Siemens Style Guides** | Siemens Programming Style Guide V2.1.0 (`81318674`) & WinCC Unified HMI Style Guide V1.0 (`81318674`) |
| **3** | **Official Architecture Guideline** | Siemens Programming Guideline for S7-1200/1500 V1.6 (`81318674`, where not superseded by Tiers 1–2) |
| **4** | **Clean Code Guidelines** | [SIMATIC PLC Clean Code Guidelines V1.1](./docs/Clean-Code.md) (`CC001`–`CC032`) |

---

## Included Skills & Assets

| Skill | Purpose | Bundled Resources & Scripts |
| :--- | :--- | :--- |
| [`simatic-scl-author`](./.agents/skills/simatic-scl-author/SKILL.md) | Author & refactor TIA Portal SCL FBs, FCs, UDTs, NVTs, and state machines (`PLC-*` + `CC001`–`CC032`). | 4 verified `.scl` templates: [PLCopen `execute`](./.agents/skills/simatic-scl-author/resources/fb-plcopen-execute.scl), [PLCopen `enable`](./.agents/skills/simatic-scl-author/resources/fb-plcopen-enable.scl), [Sequence FB](./.agents/skills/simatic-scl-author/resources/fb-sequence-template.scl), [Pure `ARRAY[*]` FC](./.agents/skills/simatic-scl-author/resources/fc-pure-template.scl) |
| [`simatic-safety-review`](./.agents/skills/simatic-safety-review/SKILL.md) | Design & review F-CPU architectures, Standard↔Safety coupling DBs, passivation/reintegration, and F-CPU STOP risks (`SAF-*`). | [Safety Review Checklist](./.agents/skills/simatic-safety-review/resources/safety-review-checklist.md), [Standard-Side Coupling Example](./.agents/skills/simatic-safety-review/examples/standard-safety-coupling.scl) |
| [`wincc-unified-hmi`](./.agents/skills/wincc-unified-hmi/SKILL.md) | WinCC Unified screen, faceplate, prefix (`HMI-NF007`), library, and event-driven JavaScript guidance (`HMI-*`). | [Event-Driven JS Template](./.agents/skills/wincc-unified-hmi/resources/unified-script-template.js), [Faceplate Checklist](./.agents/skills/wincc-unified-hmi/resources/faceplate-interface-checklist.md) |
| [`simatic-code-audit`](./.agents/skills/simatic-code-audit/SKILL.md) | Pre-FAT / pre-SAT compliance & release-gate auditing (`_TESTING`, `TODO`, dead code, naming, safety, HMI). | [Zero-Dependency Python CLI Auditor](./.agents/skills/simatic-code-audit/scripts/audit_simatic.py), [Audit Report Template](./.agents/skills/simatic-code-audit/resources/audit-report-template.md) |
| [`simatic-unit-test`](./.agents/skills/simatic-unit-test/SKILL.md) | Deterministic S7-1500 / S7-1200 G2 unit testing via [`TiaUnitTest`](https://github.com/LasseHedeby/TiaUnitTest) (`tiaut` YAML & `pytest-tiaut`) on S7-PLCSIM Advanced V8.0. | [TIA V21 Openness & PLCSIM Adv. V8.0 Field Notes](./knowledge/tia-openness-plcsim-v21.md) |

---

## Quick Start

### 1. Use Directly in This Workspace
Open the repository in **Antigravity** (or any `AGENTS.md`-compatible agent environment). [AGENTS.md](./AGENTS.md) is loaded automatically, and skills under `.agents/skills/` activate on demand.

### 2. Install Globally as an Antigravity Plugin
To make the core offline rules, knowledge base, and all 4 skills available across **every** PLC/HMI project on your machine:

```bash
./scripts/install-plugin.sh
```

This packages a self-contained copy into `~/.gemini/config/plugins/simatic-engineering/` with all internal links rewritten to the plugin root.

### 3. Optional: Connect Live TIA Portal via MCP (`simatic-tia-mcp`)
If you want Antigravity to inspect, pull, audit, or (with explicit approval) update live **Siemens TIA Portal** projects via [`heilingbrunner/tiaportal-mcp`](https://github.com/heilingbrunner/tiaportal-mcp), install the optional companion plugin **`simatic-tia-mcp`** (toggled independently in **Customizations → Plugins**):

- **Windows (Direct Stdio):**
  ```powershell
  .\scripts\install-tia-mcp-plugin.ps1 -Mode stdio -ExePath "C:\Tools\tiaportal-mcp\TiaMcpServer.exe" -TiaMajorVersion 21
  ```
- **Linux / Remote (Streamable HTTP Proxy):**
  1. On the Windows TIA Portal host, start the Streamable HTTP bridge:
     ```powershell
     .\plugins\simatic-tia-mcp\scripts\start-tiaportal-mcp-http.ps1 -ExePath "C:\Tools\tiaportal-mcp\TiaMcpServer.exe"
     ```
  2. On Linux, install the companion plugin pointing to the `/mcp` endpoint (e.g., over SSH tunnel or private VM network):
     ```bash
     ./scripts/install-tia-mcp-plugin.sh --mode http --url "http://127.0.0.1:8787/mcp"
     ```

See [plugins/simatic-tia-mcp/README.md](./plugins/simatic-tia-mcp/README.md) for full setup details (`--doctor`, `Siemens TIA Openness` group, WSL2 interop, read-only default vs. `--allow-write`, and `tia.json` formats).

### 4. Run the Automated Pre-FAT / Pre-SAT Compliance Auditor
No third-party Python packages required (Python 3.10+ stdlib only; supports `.scl`, SIMATIC SD `.s7dcl`, `.udt`, `.db`, and `.js`):

```bash
# Audit SCL, UDT, DB, or WinCC Unified JS exports against SAT release gates
python3 .agents/skills/simatic-code-audit/scripts/audit_simatic.py <path-to-exports> --stage SAT

# Machine-readable JSON output for CI pipelines
python3 .agents/skills/simatic-code-audit/scripts/audit_simatic.py <path-to-exports> --stage FAT --format json
```

**Exit codes:** `0` = `PASS` / `PASS WITH RECOMMENDATIONS`, `1` = `Rule Violations`, `2` = `BLOCKED FOR SAT` / `Tier 1 Safety Blocker`.

---

## Safety & Mandatory Human Approval Gates

> [!CAUTION]
> **AI agents cannot certify functional safety (SIL / PL).**
> Every change to fail-safe (F-CPU) logic, F-runtime groups, Standard↔Safety coupling DBs, `_TESTING_SAFETY` overrides, or automatic F-I/O reintegration (`ACK_REI`) requires explicit review and formal sign-off by a qualified human safety engineer.

Additional mandatory confirmation gates enforced by [AGENTS.md](./AGENTS.md):
- Any deviation from a mandatory `Rule` requires documented justification and written approval.
- Deleting `_TESTING` / `_TESTING_SAFETY` DBs, clearing `TODO` overrides, or invoking TIA Openness / live hardware tools requires explicit confirmation.

---

## Official Siemens Source Documents

Copyrighted Siemens PDFs are intentionally excluded from Git via [`.gitignore`](./.gitignore). Download them directly from Siemens Industry Online Support (SIOS) and optionally place them in `./docs/` for local reference:

| Document | SIOS Entry-ID | Reference Version |
| :--- | :---: | :--- |
| Programming Guideline Safety for SIMATIC S7-1200/1500 | [`109750255`](https://support.industry.siemens.com/cs/ww/en/view/109750255) | V1.6 (07/2024) |
| Programming Style Guide for SIMATIC S7-1200/S7-1500 | [`81318674`](https://support.industry.siemens.com/cs/ww/en/view/81318674) | V2.1.0 (04/2025) |
| HMI-Projecting Style Guide (SIMATIC WinCC Unified) | [`81318674`](https://support.industry.siemens.com/cs/ww/en/view/81318674) | V1.0 (03/2023) |
| Programming Guideline for S7-1200/1500 | [`81318674`](https://support.industry.siemens.com/cs/ww/en/view/81318674) | V1.6 (12/2018) |

---

## Repository Structure

```text
.
├── AGENTS.md                           # Always-on workspace rules & approval gates
├── CHANGELOG.md                        # Release history
├── CONTRIBUTING.md                     # Contribution & validation guide
├── LICENSE                             # MIT License
├── README.md                           # Project documentation
├── docs/
│   └── Clean-Code.md                   # SIMATIC PLC Clean Code Guidelines V1.1 (CC001–CC032)
├── knowledge/                          # Distilled on-demand Siemens reference docs
│   ├── naming-and-prefixes.md
│   ├── s7-1500-architecture.md
│   ├── siemens-hmi-unified-v1.0.md
│   ├── siemens-plc-styleguide-v2.1.md
│   ├── siemens-safety-v1.6.md
│   ├── tia-openness-plcsim-v21.md      # Field-verified TIA V21 Openness & PLCSIM Adv. V8.0 notes
│   └── web-snapshots/README.md
├── plugins/
│   └── simatic-tia-mcp/                # Optional companion plugin for heilingbrunner/tiaportal-mcp
│       ├── plugin.json
│       ├── README.md
│       ├── rules/AGENTS.md
│       ├── scripts/start-tiaportal-mcp-http.ps1
│       ├── skills/tiaportal-mcp-bridge/SKILL.md
│       └── templates/                  # Windows Stdio & Linux Streamable HTTP configs
├── scripts/
│   ├── install-plugin.sh               # Packages & installs core global Antigravity plugin
│   ├── install-tia-mcp-plugin.sh       # Installs optional TIA MCP companion plugin (Linux/macOS/WSL2)
│   ├── install-tia-mcp-plugin.ps1      # Installs optional TIA MCP companion plugin (Windows)
│   └── validate.sh                     # Self-audits templates, manifests, frontmatter, and links
└── .agents/skills/                     # Progressive-disclosure agent skills
    ├── simatic-scl-author/
    ├── simatic-safety-review/
    ├── wincc-unified-hmi/
    ├── simatic-code-audit/
    ├── simatic-unit-test/
    └── simatic-repo-maintainer/        # Workspace-only (excluded from exported global plugin)
```

---

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md) for guidelines on proposing Clean Code additions, updating templates, and running the automated validation checks.

## License, Attribution & Trademarks

Released under the [MIT License](./LICENSE).

- **Optional TIA Portal MCP Integration:** Integrates with [`heilingbrunner/tiaportal-mcp`](https://github.com/heilingbrunner/tiaportal-mcp) (*Copyright (c) 2025 J.Heilingbrunner*, MIT License). No third-party binaries or source code are vendored in this repository; users install `tiaportal-mcp` separately on their licensed TIA Portal host.

*Siemens, SIMATIC, S7-1200, S7-1500, STEP 7, TIA Portal, and WinCC Unified are registered trademarks of Siemens AG. This repository is an independent engineering project and is not affiliated with, endorsed by, or sponsored by Siemens AG.*
