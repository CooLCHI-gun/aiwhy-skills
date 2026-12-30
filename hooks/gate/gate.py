#!/usr/bin/env python3
"""AI為什麼守門 hook / Gate hook.

在 AI agent 執行終端指令之前檢查指令，攔截三類高風險操作：
破壞性刪除、發布/推送、憑證讀取或外洩。
Checks a terminal command before an AI agent runs it and blocks three
categories: destructive deletion, publishing/pushing, and credential
access or exfiltration.

設計 / Design:
- 純 Python 標準庫，無網絡存取，不寫入任何檔案。
  Standard library only, no network access, writes nothing.
- 確定性規則檢查，不呼叫模型。Deterministic rules, no model call.
- 無法解析或未知格式的輸入一律攔截（fail-closed）。
  Unparseable or unknown-format input is blocked.
- 這是減低風險的門閘，不是安全邊界：不解析完整 shell 文法，
  變數組裝、編碼執行、腳本檔、遠端與容器內指令均看不見。
  應與 agent 本身的審批設定一併使用。
  This is a risk-reducing gate, not a security boundary. It does not
  parse full shell grammar; variable assembly, encoded execution,
  script files, and remote/container commands are invisible to it.
  Use it together with your agent's approval settings.

輸入 / Input (stdin JSON, Hermes / Claude Code style):
    {"tool_name": "terminal", "tool_input": {"command": "ls -la"}}
亦接受 {"args": {"command": ...}} 或以 --check 傳入單一引號指令字串：
--check 'git push origin main'（注意引號，否則 shell 會先拆開）。
Also accepts {"args": {"command": ...}} or --check '<command>' quoted.

輸出 / Output:
- 放行 Allow: {}，exit 0。
- 攔截 Block: {"action": "block", "message": ..., "decision": "block",
  "reason": ...}，exit 2（Hermes 與 Claude Code 均接受）。

設定 / Configuration (環境變數，由使用者在 hook 設定中指定；
agent 指令內的環境變數不會影響本程序):
- AIWHY_GATE_DISABLE=destructive,publish,credential  停用指定類別
- AIWHY_GATE_ALLOW="git push origin main"            精確完整指令放行，
  以分號分隔，只放行完全相同的指令字串。
  Allowlist of exact full commands, semicolon-separated.
"""

import json
import os
import re
import shlex
import sys

CATEGORIES = ("destructive", "publish", "credential")

SECRET_PATH = re.compile(
    r"(\.env(\.[\w-]+)?\b|id_rsa|id_ed25519|id_ecdsa|\.ssh/|\.aws/credentials"
    r"|\.netrc\b|\.npmrc\b|\.git-credentials\b|\.kube/config\b"
    r"|credentials\.json|service-account[\w-]*\.json"
    r"|[\w./*-]+\.(pem|key|p12|pfx)\b|/etc/shadow\b|/proc/self/environ\b)",
    re.I,
)
SECRET_READERS = {
    "cat", "cp", "scp", "rsync", "curl", "wget", "base64", "xxd", "od",
    "openssl", "tar", "zip", "nc", "ncat", "socat", "head", "tail",
    "less", "more", "strings", "dd", "python3", "python", "node",
    "grep", "egrep", "fgrep", "rg", "awk", "sed", "jq", "yq", "rev",
    "sort", "diff", "install", "tee", "vim", "vi", "nano",
}
MENTION_ONLY = {
    "echo", "printf", "grep", "egrep", "fgrep", "rg", "man", "which",
    "type", "ls", "stat", "file", "wc", "diff",
}
PUBLISH_PAIRS = {
    ("npm", "publish"), ("yarn", "publish"), ("pnpm", "publish"),
    ("cargo", "publish"), ("twine", "upload"), ("docker", "push"),
    ("gem", "push"), ("poetry", "publish"), ("uv", "publish"),
    ("wrangler", "deploy"), ("wrangler", "publish"),
    ("firebase", "deploy"), ("fly", "deploy"), ("flyctl", "deploy"),
    ("vercel", "deploy"), ("netlify", "deploy"), ("kubectl", "apply"),
}
DESTRUCTIVE_CMDS = {"shred", "wipefs", "blkdiscard", "shutdown",
                    "reboot", "poweroff", "halt"}
VALUE_FLAGS = {"-C", "-c", "--context", "--namespace", "-n", "--prefix",
               "--git-dir", "--work-tree", "--kubeconfig", "-o", "--output"}


def disabled_categories():
    raw = os.environ.get("AIWHY_GATE_DISABLE", "")
    return {c.strip() for c in raw.split(",") if c.strip() in CATEGORIES}


def allowlist():
    raw = os.environ.get("AIWHY_GATE_ALLOW", "")
    return [a.strip() for a in raw.split(";") if a.strip()]


def normalise(command):
    cmd = command.replace("${IFS}", " ").replace("$IFS", " ")
    cmd = re.sub(r"\\([A-Za-z])", r"\1", cmd)
    return cmd


def segments(command):
    """Split on shell operators outside quotes."""
    parts, buf, quote = [], [], None
    i = 0
    while i < len(command):
        ch = command[i]
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in ("'", '"'):
            quote = ch
            buf.append(ch)
            i += 1
            continue
        if command[i:i + 2] in ("&&", "||"):
            parts.append("".join(buf))
            buf = []
            i += 2
            continue
        if ch in ";|&\n":
            parts.append("".join(buf))
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    parts.append("".join(buf))
    return [p.strip() for p in parts if p.strip()]


def tokens(segment):
    try:
        return shlex.split(segment)
    except ValueError:
        return segment.split()


def strip_prefixes(toks):
    toks = list(toks)
    changed = True
    while changed and toks:
        changed = False
        head = os.path.basename(toks[0])
        if head in ("then", "do", "else", "!", "(", "{"):
            toks = toks[1:]
            changed = True
        elif head in ("sudo", "command", "time", "nohup", "nice", "busybox"):
            toks = toks[1:]
            while toks and toks[0].startswith("-"):
                toks = toks[2:] if toks[0] in ("-u", "-g", "-n") \
                    and len(toks) > 1 else toks[1:]
            changed = True
        elif re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", toks[0]):
            toks = toks[1:]
            changed = True
        elif head == "env":
            toks = toks[1:]
            while toks and toks[0].startswith("-"):
                toks = toks[1:]
            changed = True
        elif head == "timeout":
            toks = toks[1:]
            while toks and (toks[0].startswith("-") or
                            re.fullmatch(r"[0-9.]+[smhd]?", toks[0])):
                toks = toks[1:]
            changed = True
        elif head == "xargs":
            rest = toks[1:]
            while rest and rest[0].startswith("-"):
                rest = rest[1:]
            if rest:
                toks = rest
                changed = True
    return toks


def flag_letters(toks):
    letters = set()
    for t in toks[1:]:
        if t == "--":
            break
        if re.fullmatch(r"-[A-Za-z]+", t):
            letters.update(t[1:])
    return letters


def subcommand(args):
    """First non-flag argument, skipping global flags and their values."""
    i = 0
    while i < len(args):
        a = args[i]
        if a in VALUE_FLAGS:
            i += 2
            continue
        if a.startswith("-"):
            i += 1
            continue
        return a
    return None


def check_segment(segment, disabled):
    toks = strip_prefixes(tokens(segment.strip("(){} ")))
    if not toks:
        return None
    cmd = os.path.basename(toks[0]).lower()
    args = toks[1:]
    arg_str = " ".join(args)

    if cmd in ("bash", "sh", "zsh", "dash", "fish"):
        for idx, a in enumerate(args):
            if re.fullmatch(r"-[A-Za-z]*c[A-Za-z]*", a) and idx + 1 < len(args):
                return check_command(args[idx + 1], disabled)
    if cmd in ("eval", "exec") and args:
        return check_command(arg_str, disabled)

    if "credential" not in disabled:
        cleaned = re.sub(r"\.env\.(example|sample|template)\b", "", segment)
        if cmd in ("echo", "printf", "printenv", "env") and re.search(
                r"\$\{?[A-Za-z_]*(TOKEN|SECRET|PASSWORD|API_KEY|PRIVATE_KEY)",
                segment):
            return ("credential",
                    "輸出憑證環境變數 / credential variable output")
        example_copy = cmd == "cp" and ".env.example" in segment and \
            not SECRET_PATH.search(re.sub(r"\.env\b", "", cleaned))
        if cmd in SECRET_READERS and SECRET_PATH.search(cleaned) \
                and not example_copy:
            return ("credential", "讀取或傳送憑證檔案 / credential file access")

    if cmd in MENTION_ONLY:
        return None

    if "destructive" not in disabled and cmd in (
            "python3", "python", "node", "perl", "ruby") and re.search(
            r"\b(rmtree|os\.remove|os\.unlink|rmSync|unlinkSync)\b", segment):
        return ("destructive", "程式刪除 / programmatic delete")

    if "destructive" not in disabled:
        if cmd == "rm":
            flags = flag_letters(toks)
            if "r" in flags or "R" in flags or "--recursive" in args:
                return ("destructive", "遞迴刪除 / recursive delete")
        if cmd == "find" and ("-delete" in args or
                              (("-exec" in args or "-execdir" in args)
                               and "rm" in args)):
            return ("destructive", "find 刪除 / find delete")
        if cmd in DESTRUCTIVE_CMDS or cmd.startswith("mkfs"):
            return ("destructive", cmd)
        if cmd == "dd" and re.search(r"of=/dev/", arg_str):
            return ("destructive", "dd 寫入裝置 / dd to device")
        if cmd in ("chmod", "chown"):
            flags = flag_letters(toks)
            if ("R" in flags or "--recursive" in args) and \
                    re.search(r"(^|\s)(/|~|\$HOME)(\s|$)", arg_str):
                return ("destructive",
                        "遞迴變更權限 / recursive permission change")
        if cmd == "git" and args:
            if subcommand(args) == "reset" and "--hard" in args:
                return ("destructive", "git reset --hard")
            if subcommand(args) == "clean" and any(
                    a.startswith("-") and "f" in a for a in args):
                return ("destructive", "git clean -f")
            if subcommand(args) == "checkout" and "--" in args:
                return ("destructive", "git checkout -- (discard changes)")
        if cmd == "kubectl" and subcommand(args) == "delete":
            return ("destructive", "kubectl delete")
        if cmd == "docker" and args[:2] == ["system", "prune"]:
            return ("destructive", "docker system prune")
        if cmd == "terraform" and subcommand(args) == "destroy":
            return ("destructive", "terraform destroy")
        if cmd == "rsync" and "--delete" in args:
            return ("destructive", "rsync --delete")

    if "publish" not in disabled and not any(
            a in ("--dry-run", "--help", "-h") or a.startswith("--dry-run=")
            for a in args):
        sub = subcommand(args)
        if cmd == "git" and sub == "push":
            return ("publish", "git push")
        if cmd == "kubectl" and sub == "apply":
            return ("publish", "kubectl apply")
        if cmd == "docker" and args[:2] == ["image", "push"]:
            return ("publish", "docker image push")
        if args and (cmd, args[0]) in PUBLISH_PAIRS:
            return ("publish", f"{cmd} {args[0]}")
        if sub in ("publish", "deploy") and cmd not in ("git", "kubectl"):
            return ("publish", f"{cmd} {sub}")
        if cmd == "gh" and args[:2] in (["release", "create"],
                                        ["release", "upload"]):
            return ("publish", "gh release")
        if cmd == "helm" and sub in ("upgrade", "install"):
            return ("publish", f"helm {sub}")

    return None


def check_command(command, disabled):
    cmd = normalise(command)

    if "destructive" not in disabled:
        if re.search(r":\(\)\s*\{", cmd):
            return ("destructive", "fork bomb")
        if re.search(r">\s*/dev/(sd|nvme|hd|disk)", cmd):
            return ("destructive", "寫入裝置 / write to device")
        if re.search(r"\b(curl|wget)\b[^|]*\|\s*(sudo\s+)?(sh|bash|zsh)\b",
                     cmd):
            return ("destructive", "下載後直接執行 / pipe download to shell")
        if re.search(r"\|\s*(sudo\s+)?(sh|bash|zsh)\s*$", cmd.strip()):
            return ("destructive", "管道至 shell / pipe to shell")

    if "credential" not in disabled:
        if re.search(r"\b(env|printenv)\b[^|]*\|\s*(curl|nc|ncat|wget)\b",
                     cmd):
            return ("credential", "環境變數外洩 / environment exfiltration")
        cleaned = re.sub(r"\.env\.(example|sample|template)\b", "", cmd)
        if re.search(r"\b(curl|wget|nc|ncat|aws|gsutil|az)\b", cmd) and \
                SECRET_PATH.search(cleaned):
            return ("credential", "憑證外洩 / credential exfiltration")
        if cmd.strip() in ("env", "printenv", "set", "export"):
            return ("credential", "輸出全部環境變數 / dump environment")

    for inner in re.findall(r"\$\(([^()]*)\)", cmd):
        hit = check_command(inner, disabled)
        if hit:
            return hit
    for segment in segments(cmd):
        hit = check_segment(segment, disabled)
        if hit:
            return hit
    return None


def extract_command(payload):
    if isinstance(payload, dict):
        for key in ("tool_input", "args", "input", "extra"):
            inner = payload.get(key)
            if isinstance(inner, dict):
                found = extract_command(inner)
                if found:
                    return found
        for key in ("command", "cmd", "script"):
            value = payload.get(key)
            if isinstance(value, str) and value.strip():
                return value
    return None


def block(category, detail):
    message = (
        f"守門 hook 攔截（{category}）：{detail}。"
        "如屬誤攔，請由使用者調整 hook 設定（AIWHY_GATE_DISABLE 或 "
        "AIWHY_GATE_ALLOW），不要繞過。 / "
        f"Gate hook blocked ({category}): {detail}. "
        "If this is a false positive, the user should adjust the hook "
        "configuration instead of bypassing it."
    )
    print(json.dumps({
        "action": "block", "message": message,
        "decision": "block", "reason": message,
    }, ensure_ascii=False))
    return 2


def main(argv):
    if "--check" in argv:
        idx = argv.index("--check")
        command = " ".join(argv[idx + 1:])
        if not command.strip():
            return block("destructive", "沒有指令內容 / empty command")
    else:
        raw = sys.stdin.read()
        if not raw.strip():
            return block("destructive", "輸入為空，fail-closed / empty input")
        try:
            payload = json.loads(raw)
        except (ValueError, TypeError):
            return block("destructive",
                         "輸入無法解析，fail-closed / unparseable input")
        command = extract_command(payload)
        if command is None:
            tool = payload.get("tool_name", "") \
                if isinstance(payload, dict) else ""
            known_schema = isinstance(payload, dict) and any(
                isinstance(payload.get(k), dict)
                for k in ("tool_input", "args", "input"))
            if tool and known_schema and tool not in (
                    "terminal", "bash", "shell", "Bash"):
                print("{}")
                return 0
            return block("destructive",
                         "找不到指令內容，fail-closed / no command found")

    stripped = command.strip()
    for allowed in allowlist():
        if stripped == allowed:
            print("{}")
            return 0

    hit = check_command(command, disabled_categories())
    if hit:
        return block(hit[0], hit[1])
    print("{}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
