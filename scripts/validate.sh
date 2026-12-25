#!/usr/bin/env bash
set -euo pipefail

# Validates bundled SCL/JS templates (SAT gate), AGENTS.md size budget,
# skill YAML frontmatter, and all relative Markdown links.

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${REPO_ROOT}"

python3 .agents/skills/simatic-code-audit/scripts/audit_simatic.py .agents/skills --stage SAT

python3 - <<'EOF'
import json, pathlib, re

root = pathlib.Path(".")
size = (root / "AGENTS.md").stat().st_size
assert size < 24000, f"AGENTS.md exceeds 24000 bytes ({size})"

# Validate JSON manifests and MCP config templates
for jf in [*root.glob("plugins/**/plugin.json"), *root.glob("plugins/**/templates/*.json")]:
    json.loads(jf.read_text(encoding="utf-8"))

md_files = [
    root / "AGENTS.md",
    root / "README.md",
    root / "CONTRIBUTING.md",
    root / "CHANGELOG.md",
    *root.glob("knowledge/**/*.md"),
    *root.glob(".agents/**/*.md"),
    *root.glob("plugins/**/*.md"),
]
for md in md_files:
    txt = md.read_text(encoding="utf-8")
    if md.name == "SKILL.md":
        m = re.match(r"^---\n(.*?)\n---\n", txt, re.S)
        assert m and "name:" in m.group(1) and "description:" in m.group(1), f"Invalid frontmatter: {md}"
    for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", txt):
        if link.startswith(("http", "#", "customization://")):
            continue
        target = (md.parent / link).resolve()
        assert target.exists(), f"Broken link in {md}: {link}"

print(f"All validation checks passed! AGENTS.md size: {size} / 24000 bytes")
EOF
