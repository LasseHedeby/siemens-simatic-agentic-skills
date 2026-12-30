#!/usr/bin/env bash
set -euo pipefail

# Packages this repository's rules, skills, and knowledge base into a
# self-contained global Antigravity plugin at ~/.gemini/config/plugins/simatic-engineering/

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PLUGIN_DIR="${HOME}/.gemini/config/plugins/simatic-engineering"

mkdir -p "${PLUGIN_DIR}/rules" "${PLUGIN_DIR}/knowledge" "${PLUGIN_DIR}/skills"

cp -r "${REPO_ROOT}/knowledge/." "${PLUGIN_DIR}/knowledge/"
cp "${REPO_ROOT}/docs/Clean-Code.md" "${PLUGIN_DIR}/knowledge/Clean-Code.md"
cp -r "${REPO_ROOT}/.agents/skills/." "${PLUGIN_DIR}/skills/"
rm -rf "${PLUGIN_DIR}/skills/simatic-repo-maintainer"
chmod +x "${PLUGIN_DIR}/skills/simatic-code-audit/scripts/audit_simatic.py"

# Strip optional YAML frontmatter from AGENTS.md for plugin rules/AGENTS.md
python3 - "${REPO_ROOT}/AGENTS.md" "${PLUGIN_DIR}/rules/AGENTS.md" <<'EOF'
import pathlib, re, sys
src = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
src = re.sub(r"^---\n.*?\n---\n+", "", src, count=1, flags=re.S)
pathlib.Path(sys.argv[2]).write_text(src, encoding="utf-8")
EOF

# Rewrite relative links inside plugin SKILL.md files to be self-contained
python3 - "${PLUGIN_DIR}" <<'EOF'
import pathlib, sys
pdir = pathlib.Path(sys.argv[1])
for sk in pdir.glob("skills/*/SKILL.md"):
    txt = sk.read_text(encoding="utf-8")
    txt = txt.replace("../../../knowledge/", "../../knowledge/")
    txt = txt.replace("../../../docs/Clean-Code.md", "../../knowledge/Clean-Code.md")
    txt = txt.replace(
        "python3 .agents/skills/simatic-code-audit/scripts/audit_simatic.py",
        "python3 ~/.gemini/config/plugins/simatic-engineering/skills/simatic-code-audit/scripts/audit_simatic.py",
    )
    sk.write_text(txt, encoding="utf-8")
EOF

cat > "${PLUGIN_DIR}/plugin.json" <<'EOF'
{
  "name": "simatic-engineering",
  "displayName": "SIMATIC Engineering",
  "version": "0.3.1",
  "description": "Siemens SIMATIC S7-1200/1500 SCL authoring, STEP 7 Safety review, WinCC Unified HMI engineering, and pre-FAT/SAT code auditing aligned with official Siemens Style Guides and Clean Code guidelines.",
  "repository": {
    "type": "git",
    "url": "https://github.com/LasseHedeby/siemens-simatic-agentic-skills"
  },
  "suggestedPrompts": [
    "Author a PLCopen execute SCL Function Block with DA014 status codes and diagnostics",
    "Review my STEP 7 Safety coupling DBs and F-I/O reintegration against Safety Guideline V1.6",
    "Run a pre-SAT compliance audit on my exported SCL and WinCC Unified JS files"
  ]
}
EOF

echo "Installed self-contained plugin to: ${PLUGIN_DIR}"
