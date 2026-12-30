---
name: simatic-repo-maintainer
description: >-
  Maintains and releases the siemens-simatic-agentic-skills repository: adding or
  revising Clean-Code.md rules (with required visual callouts and anchors), keeping
  cross-referenced rules/skills/templates synchronized, running pre-release secret
  and copyright audits, syncing the global Antigravity plugin, and publishing
  GitHub releases (v0.X). Use when updating Clean-Code.md, adding skills/rules, or
  cutting a repo release. Do NOT use when authoring PLC/HMI code in an end-user
  machine project.
---

# SIMATIC Skills Repository Maintainer

## 1. Authoring Standards for `docs/Clean-Code.md`
- **Never renumber existing rule IDs**; append new rules with the next sequential `CCXXX` ID.
- **Severity Icons:** Use `❗ Rule` (`MUST`) or `💡 Recommendation` (`SHOULD`) consistently in the Quick-Reference Rule Index table and every `### CCXXX` heading.
- **Explicit HTML Anchors:** Place `<a id="ccxxx"></a>` immediately above each `### CCXXX` heading and link both `[`CCXXX`](#ccxxx)` and `[Title](#ccxxx)` in the Quick-Reference Rule Index.
- **Visual Callout Banners for Code Samples:**
  - Incorrect: `> [!CAUTION]` + `> **❌ Incorrect (SCL)** — Avoid this pattern:` followed by a blank line and a **top-level** ` ```scl ` fence.
  - Correct: `> [!TIP]` + `> **✅ Correct (SCL)** — Follow this pattern:` followed by a blank line and a **top-level** ` ```scl ` fence (never blockquote-indent SCL code so 1-click copy-paste into TIA Portal works cleanly).
- **Self-Consistent SCL:** Every `✅ Correct (SCL)` sample must be valid, self-contained TIA Portal SCL complying with all active rules (`CC001`–latest, `PLC-NF004`–`NF008`, `PLC-ES004` 2-space indent, `UInt` step numbers, `CC028`, `CC029`).

## 2. Cross-File Synchronization Checklist
When Clean Code rules or versions change, synchronize:
1. `docs/Clean-Code.md` (version header, index, rule body)
2. `AGENTS.md` (version + rule range + non-negotiable summary; stay < 24,000 bytes)
3. `README.md` (rule range, Clean-Code version, skill descriptions)
4. `.agents/skills/simatic-scl-author/SKILL.md` & `resources/*.scl` templates
5. `.agents/skills/simatic-code-audit/SKILL.md` & `scripts/audit_simatic.py`
6. `plugins/simatic-tia-mcp/skills/tiaportal-mcp-bridge/SKILL.md`

## 3. Pre-Commit & Pre-Release Hygiene Checks
1. Run `./scripts/validate.sh` (`PASS`, `0` findings on all bundled templates, valid JSON/frontmatter/links).
2. Sync the global plugin with `./scripts/install-plugin.sh` (note: `simatic-repo-maintainer` is automatically excluded from the exported global plugin).
3. **Copyright & Binary Check:** Confirm `git diff --cached --name-only` contains zero `.pdf` manuals or proprietary vendor DLLs/binaries (`docs/*.pdf` gitignored). Verify verbatim upstream `LICENSE` and add attribution before integrating any third-party tool.
4. **PoC Sanitization Check:** Scan tracked files for personal hostnames, local LAN IPs (`192.168.*`), OS usernames, or hardcoded test tokens/passwords — replace with neutral placeholders (`*.example.local`, RFC-5737 `192.0.2.x`, `<strong-auth-token>`).
5. **GitHub Actions OAuth Guardrail:** Do not add/edit `.github/workflows/*.yml` unless `gh auth status` lists `workflow` scope; prefer runnable scripts under `scripts/` otherwise.

## 4. Release Checklist (`v0.X`)
1. Add `## [v0.X] - YYYY-MM-DD` section to `CHANGELOG.md`.
2. Update versions in `README.md` badge/URL, `scripts/install-plugin.sh`, and `plugins/simatic-tia-mcp/plugin.json`.
3. Run `./scripts/validate.sh` and `./scripts/install-plugin.sh`.
4. Commit, create annotated tag `v0.X`, push `main` + `v0.X`, and publish via `gh release create v0.X --prerelease`.
