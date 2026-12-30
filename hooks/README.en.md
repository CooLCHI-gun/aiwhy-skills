# Gate Hook 守門 Hook

[繁體中文](README.md)

Skills teach an AI how to judge; a hook checks a command before the AI
runs it and blocks high-risk operations. This hook performs deterministic
rule checks on terminal commands and blocks three categories:

| Category | Blocked examples | Allowed examples |
|---|---|---|
| `destructive` | `rm -rf`, `find -delete`, `git reset --hard`, pipe download to shell | `rm notes.txt`, `git status` |
| `publish` | `git push`, `npm publish`, `<tool> publish`, `<tool> deploy` | `git pull`, `npm run build`, `git push --dry-run` |
| `credential` | reading `.env`, private keys, `.aws/credentials`; printing or sending credential variables | `cat README.md`, `cat .env.example`, `env \| grep PATH` |

Merely mentioning dangerous words without executing them
(e.g. `echo 'rm -rf is dangerous'`, `grep -rn 'git push' docs/`)
is not blocked.

## Limits first

- This is a risk-reducing gate, **not a security boundary**. It only
  checks terminal command strings and does not parse full shell grammar.
  Known blind spots include commands assembled from variables
  (`a=rm; $a -rf x`), encoded execution, script file contents
  (`bash deploy.sh`), interpreter internals, remote (`ssh host '...'`)
  and container commands, unlisted tools and upload routes (such as
  rsync/scp to a server), file-editing tools, MCP/API and browser actions.
- The hook usually runs with the same user privileges as the agent; an
  agent that can edit files could in principle modify the hook itself.
  The real controls are approval settings, least privilege, keeping
  secrets where the agent cannot read them, and backups.
- The credential list cannot be complete; environment variables are only
  blocked in obvious output forms.
- The rules are public and deterministic; no model is called.
  Unparseable or unknown-format input is blocked (fail-closed). Harnesses
  differ in behaviour when a hook times out or errors; verify after
  installing.
- False positives happen: everyday recursive deletes such as removing
  `node_modules` are blocked too. Disabling a whole category removes
  all protection; narrow the allowlist first.
- This project packages existing hook mechanisms (see Prior art) with
  published test results. It does not claim to have invented them.

## Before installing

A hook is code that will run on your machine. Read
[`gate/gate.py`](gate/gate.py) in full first (single file, Python standard
library, no network access, writes nothing) and confirm it does what you
expect. Pin the reviewed version (commit) and re-review diffs on update;
do not auto-follow the latest version.

## Install

### Hermes

```bash
mkdir -p ~/.hermes/agent-hooks
cp hooks/gate/gate.py ~/.hermes/agent-hooks/aiwhy-gate.py
chmod 700 ~/.hermes/agent-hooks/aiwhy-gate.py
```

Add to `~/.hermes/config.yaml`:

```yaml
hooks:
  pre_tool_call:
    - matcher: "terminal"
      command: "~/.hermes/agent-hooks/aiwhy-gate.py"
      timeout: 10
      fail_closed: true
```

Hermes asks for confirmation on first use; read the script before
confirming. Check status with `hermes hooks doctor`.

### Claude Code

Copy the script to `~/.claude/hooks/aiwhy-gate.py` and add to
`~/.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          { "type": "command",
            "command": "python3 ~/.claude/hooks/aiwhy-gate.py" }
        ]
      }
    ]
  }
}
```

### Generic check

Any tool can check a single command directly (exit code 2 when blocked).
Quote the command, or the shell will split it first:

```bash
python3 hooks/gate/gate.py --check 'git push origin main'
```

## Configuration and removal

Configuration is set by the user as environment variables in the hook
configuration; environment variables inside an agent's command do not
affect the hook process itself.

- Disable a category: `AIWHY_GATE_DISABLE=publish`
  (`destructive`, `publish`, `credential`; comma-separated).
  Disabling is whole-category with no expiry; use with care.
- Allow specific commands: `AIWHY_GATE_ALLOW="git push origin main"`
  (semicolon-separated). Only command strings **exactly matching** the
  list are allowed; chained commands with `;` or `&&` are not.
- Remove entirely: delete the hook entry from your agent configuration
  and remove the script file. On Hermes, `hermes hooks revoke` also works.

If a command is wrongly blocked, the user should adjust the configuration
above rather than asking the agent to bypass the hook.

## Test evidence

Cases, results and the known-bypass list are published in
[evals/hook-gate.md](../evals/hook-gate.md) and can be re-run:

```bash
python3 hooks/gate/test_gate.py
```

The cases are self-designed and share an author with the rules; passing
shows the listed forms have not regressed, not protection against every
bypass.

## Prior art

- Hermes Agent (Nous Research) shell hooks: `pre_tool_call` event, stdin
  JSON payload, block response, `fail_closed` setting.
- Claude Code hooks: `PreToolUse` event and exit-code-2 blocking.
- This project's contribution is packaging three blocking categories as
  one reviewable script with a published case set, measured results and
  known limits.
