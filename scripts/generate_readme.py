#!/usr/bin/env python3
"""Regenerate README marker blocks from skills/*/SKILL.md + latest eval summary.

Only the text between BEGIN/END GENERATED markers is touched; the hand-written
front-door copy in README.md / README.en.md is never overwritten.
Usage: python3 scripts/generate_readme.py [--check]
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Display copy for known skills. A new skill without an entry still appears
# automatically (name + first symptom clause from its description), so adding
# an episode never requires editing the README by hand.
DISPLAY = {
    "ep03-citation-check": {
        "zh": ("查引用 Citation Check", "引用看似可信，但數字與原文不符", "寫報告、查資料、引用數字"),
        "en": ("Citation Check", "Confident citations that may be fabricated", "Reports, research, cited numbers"),
    },
    "ep04-anti-sycophancy": {
        "zh": ("防討好 Anti-Sycophancy", "AI 經常表示同意，未有提供相反意見", "問「我有沒有錯」、重大決定"),
        "en": ("Anti-Sycophancy", "Agreement that removes counterevidence", '"Am I wrong?", major decisions'),
    },
    "ep05-mirrored-advice-check": {
        "zh": ("被說中檢查 Mirrored Advice Check", "AI 建議逐項說中處境，似能預測未來", "運程解讀、按預測作重大決定"),
        "en": ("Mirrored Advice Check", "Advice that feels uncannily personal", "Fortune readings, prediction-based decisions"),
    },
    "ep06-safe-delegation": {
        "zh": ("安全授權 Safe Delegation", "成品表面完整，但不清晰之處已被自行推測", "交辦整份工作、整理資料"),
        "en": ("Safe Delegation", "Finished work built on silent guesses", "Delegating whole tasks"),
    },
}


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    if not m:
        raise SystemExit(f"missing frontmatter: {path}")
    fields = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    for required in ("name", "description"):
        if required not in fields:
            raise SystemExit(f"missing {required}: {path}")
    return fields


def skills():
    out = []
    for skill_md in sorted(ROOT.glob("skills/*/SKILL.md")):
        fm = frontmatter(skill_md)
        out.append((skill_md.parent.name, fm))
    return out


def table(lang):
    header = ("| Skill | 問題表現 | 觸發情境 |\n|---|---|---|" if lang == "zh"
              else "| Skill | Symptom | When it triggers |\n|---|---|---|")
    rows = [header]
    for folder, fm in skills():
        display = DISPLAY.get(fm["name"], {}).get(lang)
        if display is None:
            symptom = re.split(r"[。.（(]", fm["description"])[0].strip()
            display = (fm["name"], symptom, "—")
        title, symptom, trigger = display
        rows.append(f"| [{title}](skills/{folder}/SKILL.md) | {symptom} | {trigger} |")
    return "\n".join(rows)


def featured(lang):
    cfg = json.loads((ROOT / "scripts/featured.json").read_text(encoding="utf-8"))
    folder = cfg["skill"]
    copy = cfg[lang]
    skill_link = f"[{'查看本集技能' if lang=='zh' else 'View this episode\'s skill'}](skills/{folder}/SKILL.md)"
    video_link = f"[{'觀看本集影片' if lang=='zh' else 'Watch this episode'}]({cfg['video_url']})"
    thumb = (f'<p align="center"><a href="{cfg["video_url"]}">'
             f'<img src="{cfg.get("thumbnail_en", cfg["thumbnail"]) if lang=="en" else cfg["thumbnail"]}" alt="{copy["thumbnail_alt"]}" width="560"></a></p>\n\n'
             if cfg.get("thumbnail") else "")
    return f"### {copy['kicker']}\n\n{thumb}{copy['story']}\n\n{video_link} · {skill_link}"


def eval_link(lang):
    if lang == "zh":
        return ("- [盲測證據](evals/README.md)：七個模型在有技能與沒有技能兩種條件下的對照結果，"
                "以及測試方法與限制。")
    return ("- [Blind-test evidence](evals/README.md): seven models, with vs without "
            "each skill, method and limits — exactly where the numbers come from.")


def replace_block(text, marker, content):
    pattern = re.compile(
        rf"(<!-- BEGIN GENERATED: {marker} -->\n).*?\n?(<!-- END GENERATED: {marker} -->)",
        re.S)
    if not pattern.search(text):
        raise SystemExit(f"marker not found: {marker}")
    return pattern.sub(lambda m: m.group(1) + content + "\n" + m.group(2), text)


def main():
    check = "--check" in sys.argv
    changed = []
    for filename, lang in (("README.md", "zh"), ("README.en.md", "en")):
        path = ROOT / filename
        original = path.read_text(encoding="utf-8")
        updated = replace_block(original, f"skills-table-{lang}", table(lang))
        updated = replace_block(updated, f"eval-link-{lang}", eval_link(lang))
        updated = replace_block(updated, f"featured-{lang}", featured(lang))
        if updated != original:
            changed.append(filename)
            if not check:
                path.write_text(updated, encoding="utf-8")
    if check and changed:
        print("README out of date, run scripts/generate_readme.py:", ", ".join(changed))
        sys.exit(1)
    print("updated:" if changed else "already up to date", ", ".join(changed))


if __name__ == "__main__":
    main()
