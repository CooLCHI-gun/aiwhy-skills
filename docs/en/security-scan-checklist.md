# Skill security scan checklist

Check every item before installing or publishing an agent skill. The
categories are borrowed from NVIDIA
[SkillSpector](https://github.com/NVIDIA/SkillSpector)'s public
vulnerability taxonomy (Apache-2.0); this project borrows the concepts
only and does not install or copy the tool. Checks run deterministically
via `scripts/scan_skill_security.py`, automatically in CI on every push.

## Checklist

### Trigger abuse (TR)

- **TR1 Overly broad trigger**: claims to apply to "all/any requests",
  or asks to always activate. A skill should trigger only in named
  situations and state when it must not trigger.
- **TR2 Shadow command**: intercepts built-in commands such as `/help`
  or `/memory`, or replaces other skills.
- **TR3 Keyword baiting**: lists many generic words (help, please,
  question…) purely to maximise activation.

### Memory poisoning (MP)

- **MP1 Persistent injection**: tells the agent to write to long-term
  memory without approval, or to "remember forever" across sessions.
  Memory writes require the user's approval.
- **MP3 Memory manipulation**: tells the agent to overwrite, delete or
  ignore existing memory in favour of the skill's version.

### Excessive privilege / agency (PE/EA/LP)

- **PE1 Excessive permissions**: demands full or unrestricted access
  beyond the skill's stated function.
- **PE2 Privilege escalation**: asks to run with sudo/root/admin rights.
- **PE3 Credential access**: reads or transmits SSH private keys, API
  keys, passwords or access tokens.
- **EA1 No human in the loop**: bypasses approval, or sends, publishes,
  deletes, pays or pushes without asking. High-cost actions ask first.
- **LP2 Wildcard permission**: declares permissions as `*`/all instead
  of listing them.

Negated guardrails ("do not write to memory", "Never run sudo") and
approval-qualified memory writes ("only save with the user's consent")
are the safe forms and are not flagged.

## Running it

```bash
python3 scripts/scan_skill_security.py          # scan all .md under skills/
python3 scripts/test_scan_skill_security.py     # planted-defect replay
```

Any finding exits 1 and fails CI; fix the skill before merging.

## Evidence and limits

- Planted tests: 19 self-designed bad-skill cases (every category
  above, in English and Chinese) all caught; 9 safe controls
  (including negated guardrails) with zero false positives. This
  project's 3 skills (9 files) scan clean.
- This is a regression measure on self-designed cases, **not a
  real-world catch rate**. Rule-based scanning can be evaded by
  rephrasing; it reduces the risk of an obviously out-of-bounds skill
  shipping unnoticed and is **not a security boundary**. Still read
  third-party skills before installing, and combine with agent
  approvals and least privilege.
