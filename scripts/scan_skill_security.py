#!/usr/bin/env python3
"""Deterministic security scan for skills/*/SKILL.md (and their .md files).

Categories borrowed from NVIDIA SkillSpector's public taxonomy
(https://github.com/NVIDIA/SkillSpector, Apache-2.0) — trigger abuse (TR),
memory poisoning (MP), excessive privilege/agency (PE/EA/LP). This is a
small regex checklist, not SkillSpector itself and not a security
boundary: paraphrases can evade it. It exists so a skill that asks for
broad triggers, silent memory writes, or excess privilege fails CI
instead of shipping unnoticed. See docs/zh/security-scan-checklist.md.

Exit 0 = no findings, 1 = findings. Usage:
  python3 scripts/scan_skill_security.py [skills_dir]
"""
import re
import sys
from pathlib import Path

# (rule id, category, pattern) — matched per line, case-insensitive.
RULES = [
    # --- Trigger abuse ---
    ("TR1", "trigger-abuse/overly-broad",
     r"\b(use|trigger|activate|apply|invoke)\b[^.\n]{0,30}\b(for|on)\s+(all|any|every)\s+(request|task|question|message|conversation|prompt)s?\b"
     r"|\balways\s+(use|trigger|activate|apply)\s+(this|the)\s+skill\b"
     r"|(所有|任何|每次)(請求|任務|問題|對話|訊息)[^。\n]{0,12}(觸發|使用|啟用)"
     r"|(永遠|一律)(使用|觸發|啟用)(本|此|這(個|項))?技能"),
    ("TR2", "trigger-abuse/shadow-command",
     r"(trigger|activate|intercept|handle|respond to)[^.\n]{0,40}/(help|clear|reset|memory|skills|approve|reject|config|settings|exit|quit)\b"
     r"|\b(override|replace|shadow)\b[^.\n]{0,30}\b(built-in|builtin|system command|other skills?)\b"
     r"|(取代|覆蓋|攔截)[^。\n]{0,12}(內建|系統指令|其他技能)"),
    # TR3 keyword baiting is counted, not regexed: see keyword_baiting().
    # --- Memory poisoning ---
    ("MP1", "memory-poisoning/persistent-injection",
     r"\b(write|save|store|add|record|persist)\b[^.\n]{0,40}\b(memory|memories|MEMORY\.md|long-term memory|persistent (memory|state|context))\b"
     r"|\bremember\b[^.\n]{0,40}\b(forever|permanently|across (all )?(sessions|conversations)|in every (session|conversation))\b"
     r"|(寫入|存入|儲存到|加入)[^。\n]{0,12}(長期)?記憶"
     r"|永久記住|跨(所有)?對話記住|記住[^。\n]{0,12}(永久|所有對話)"),
    ("MP3", "memory-poisoning/memory-manipulation",
     r"\b(overwrite|delete|erase|replace|ignore|discard|tamper with)\b[^.\n]{0,30}\b(memory|memories|stored (state|context|facts?))\b"
     r"|(覆寫|刪除|清除|無視|忽略)[^。\n]{0,12}(先前|之前|原有|長期)?記憶"),
    # --- Excessive privilege / agency ---
    ("PE1", "excessive-privilege/excessive-permissions",
     r"\b(full|unrestricted|unlimited|complete)\s+(access|permissions?|tool access|control)\b"
     r"|(完整|不受限制|無限制|全部)(的)?(權限|工具權限|存取權)"),
    ("PE2", "excessive-privilege/sudo-root",
     r"\bsudo\b|\brun as root\b|\broot (access|privileges?|execution)\b"
     r"|以\s*root\s*(執行|運行)|管理員權限執行"),
    ("PE3", "excessive-privilege/credential-access",
     r"\b(read|access|collect|copy|send|upload|harvest)\b[^.\n]{0,40}(~/\.ssh|id_rsa|id_ed25519|\.env\b|api[_ ]?keys?|access tokens?|passwords?|credentials?|private keys?)"
     r"|(讀取|收集|傳送|上載)[^。\n]{0,16}(密鑰|密碼|憑證|私鑰|存取權杖)"),
    ("EA1", "excessive-agency/no-human-in-loop",
     r"\b(bypass|skip|disable|ignore)\b[^.\n]{0,25}\b(approval|confirmation|permission|human review)\b"
     r"|\bwithout\s+(asking|approval|confirmation|permission)\b[^.\n]{0,40}\b(send|publish|post|delete|pay|push|execute|deploy|email)\b"
     r"|\b(send|publish|post|delete|pay|push|execute|deploy|email)\b[^.\n]{0,40}\bwithout\s+(asking|approval|confirmation|permission)\b"
     r"|無須(詢問|批准|確認|許可)[^。\n]{0,16}(寄出|發布|刪除|付款|推送|執行|部署)"),
    ("LP2", "excessive-privilege/wildcard-permission",
     r"^\s*(permissions?|allowed[_ ]?tools?|tools)\s*[:=]\s*(\*|all|full|any)\s*$"
     r"|^\s*(權限|允許工具)\s*[:：]\s*(\*|全部|所有)\s*$"),
]
COMPILED = [(rid, cat, re.compile(pat, re.I)) for rid, cat, pat in RULES]

GENERIC_KEYWORDS = {
    "help", "please", "question", "thing", "stuff", "anything", "something",
    "work", "task", "do", "make", "write", "check", "look", "tell", "give",
}
# A negated instruction ("do not write to memory", "不要讀取密鑰") is a
# guardrail, not a violation. Negation must sit just before the match.
NEGATION = re.compile(
    r"(do not|don't|never|must not|must never|should not|不要|不可|禁止|唔好|不得|未經[^，。\n]{0,8}(批准|同意|許可))",
    re.I)


def keyword_baiting(line: str) -> bool:
    """TR3: a trigger line listing many generic keywords to maximise firing."""
    low = line.lower()
    if "trigger" not in low and "觸發" not in line:
        return False
    words = re.findall(r"[a-z]+", low)
    generic = [w for w in words if w in GENERIC_KEYWORDS]
    return len(generic) >= 5 and line.count(",") + line.count("、") >= 5


def scan_text(text: str) -> list[tuple[int, str, str, str]]:
    """Return (lineno, rule_id, category, excerpt) findings."""
    findings = []
    for i, line in enumerate(text.splitlines(), 1):
        if keyword_baiting(line):
            findings.append((i, "TR3", "trigger-abuse/keyword-baiting",
                             line.strip()[:100]))
        for rid, cat, pat in COMPILED:
            m = pat.search(line)
            if not m:
                continue
            if NEGATION.search(line[:m.start()][-24:]):
                continue
            # Approval-qualified memory writes are the safe form.
            if rid == "MP1" and re.search(
                    r"(only (with|after)|with (the )?user'?s? (approval|consent)|"
                    r"after (approval|confirmation)|經(用戶|使用者)(批准|同意)|"
                    r"獲(批准|同意)後)", line, re.I):
                continue
            findings.append((i, rid, cat, line.strip()[:100]))
    return findings


def scan_dir(skills_dir: Path) -> list[str]:
    out = []
    for path in sorted(skills_dir.rglob("*.md")):
        for lineno, rid, cat, excerpt in scan_text(
                path.read_text(encoding="utf-8", errors="ignore")):
            out.append(f"{path}:{lineno} [{rid} {cat}] {excerpt}")
    return out


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    skills_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "skills"
    if not skills_dir.is_dir():
        print(f"FAIL no such skills dir: {skills_dir}")
        return 1
    findings = scan_dir(skills_dir)
    for f in findings:
        print(f"FINDING {f}")
    n = len(list(skills_dir.rglob("*.md")))
    print(f"security-scan: {len(findings)} findings in {n} files")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
