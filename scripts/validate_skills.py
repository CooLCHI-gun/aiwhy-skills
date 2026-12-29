#!/usr/bin/env python3
"""Validate every skills/*/SKILL.md frontmatter. 可在本機執行，CI 亦使用同一驗證程序。"""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent
errors = []
skills = sorted((root / "skills").glob("*/SKILL.md"))
if not skills:
    errors.append("no skills found")
for path in skills:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        errors.append(f"{path}: missing YAML frontmatter"); continue
    fm = m.group(1)
    name = re.search(r"^name:\s*(\S+)\s*$", fm, re.M)
    desc = re.search(r"^description:\s*(.+)$", fm, re.M)
    if not name:
        errors.append(f"{path}: missing name")
    elif name.group(1) != path.parent.name:
        errors.append(f"{path}: name '{name.group(1)}' != folder '{path.parent.name}'")
    elif not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name.group(1)):
        errors.append(f"{path}: name format invalid")
    if not desc or len(desc.group(1)) < 20:
        errors.append(f"{path}: description missing or too short")
    else:
        print(f"OK {path.parent.name}: {desc.group(1)[:60]}...")
if errors:
    print("\n".join("FAIL " + e for e in errors)); sys.exit(1)
print(f"\nAll {len(skills)} skills valid.")
