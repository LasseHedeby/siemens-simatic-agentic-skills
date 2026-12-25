# Contributing

Contributions to the Clean Code guidelines, SCL/JS templates, and compliance auditor are welcome!

## Principles
1. **Respect the 4-Tier Precedence:** Never introduce a rule or template that contradicts Siemens Safety Guideline V1.6 (`109750255`) or official Siemens PLC/HMI Style Guides (`81318674`).
2. **Never Commit Copyrighted Manuals:** Official Siemens PDFs are excluded via `.gitignore` (`docs/*.pdf`). Cite official SIOS Entry-IDs and rule numbers instead.
3. **Keep Templates Verified:** Every `.scl` and `.js` template must pass the automated auditor at the strictest `--stage SAT` gate with zero findings.

## Local Validation Before Opening a PR

```bash
# 1. Self-audit all bundled templates and examples
python3 .agents/skills/simatic-code-audit/scripts/audit_simatic.py .agents/skills --stage SAT

# 2. Verify AGENTS.md size (< 24 KB), skill frontmatter, and all Markdown relative links
python3 - <<'EOF'
import pathlib, re
root = pathlib.Path(".")
assert (root / "AGENTS.md").stat().st_size < 24000, "AGENTS.md exceeds 24 KB"
for md in [root / "AGENTS.md", root / "README.md", *root.glob("knowledge/**/*.md"), *root.glob(".agents/**/*.md")]:
    txt = md.read_text(encoding="utf-8")
    if md.name == "SKILL.md":
        m = re.match(r"^---\n(.*?)\n---\n", txt, re.S)
        assert m and "name:" in m.group(1) and "description:" in m.group(1), f"Bad frontmatter: {md}"
    for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", txt):
        if link.startswith(("http", "#", "customization://")):
            continue
        assert (md.parent / link).resolve().exists(), f"Broken link in {md}: {link}"
print("All checks passed!")
EOF
```
