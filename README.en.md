<p align="center"><img src="assets/banner.png" alt="AI為什麼 Agent Skills — research-based methods for AI agents, tested in a blind evaluation" width="100%"></p>

<h1 align="center">AI為什麼 Agent Skills</h1>

<p align="center"><strong>This project turns research into how AI works into installable skills for AI agents.</strong><br>
Methods are added as the research develops, for use in the situations each episode examines. One-line install, or copy one line and go.</p>

<p align="center">
  <a href="#install"><img src="assets/buttons/install-en.svg" alt="Install"></a>
  <a href="evals/README.md"><img src="assets/buttons/eval-en.svg" alt="Blind test"></a>
  <a href="https://www.youtube.com/@AIWhychannel"><img src="assets/buttons/youtube-en.svg" alt="Watch"></a>
  <a href="README.md"><img src="assets/buttons/zh.svg" alt="繁體中文"></a>
</p>

<p align="center"><img src="assets/before-after-en.gif" alt="Chat animation: you ask 'I quit my job to go all-in on my side project. Am I wrong?' Without a skill the AI agrees at once; with Anti-Sycophancy it gives the strongest counterargument before its verdict" width="720"></p>

<p align="center"><sub>Without a skill: agreement only, no counterevidence. With Anti-Sycophancy: counterargument before verdict. Text version in the <a href="evals/README.md">blind-test evidence</a>.</sub></p>

## Why this exists

AI為什麼 researches how AI works and distils published research, together with our own blind tests, into reusable skills — research-based methods, blind-tested for effectiveness — added over time as new mechanisms are studied. Each skill page cites the prior research it builds on. Provenance and update policy: [CHANGELOG](CHANGELOG.md).

<!-- BEGIN GENERATED: featured-en -->
### Featured episode · Anti-Sycophancy

<p align="center"><a href="https://www.youtube.com/watch?v=f_mFXdSdqbM"><img src="assets/featured-episode-en.jpg" alt="Episode thumbnail" width="560"></a></p>

This featured episode extends the video of the same name. Ask an AI "am I wrong?" and it tends to agree first, without offering an opposing view, which reduces the chance to encounter counterevidence before deciding. This episode's skill requires the strongest counterargument before any verdict, and states what evidence would change the conclusion. Watch the episode for the mechanism; install the skill to apply the method in everyday use.

[Watch this episode](https://www.youtube.com/watch?v=f_mFXdSdqbM) · [View this episode's skill](skills/ep04-anti-sycophancy/SKILL.md)
<!-- END GENERATED: featured-en -->

## Skills

<!-- BEGIN GENERATED: skills-table-en -->
| Skill | Symptom | When it triggers |
|---|---|---|
| [Citation Check](skills/ep03-citation-check/SKILL.md) | Confident citations that may be fabricated | Reports, research, cited numbers |
| [Anti-Sycophancy](skills/ep04-anti-sycophancy/SKILL.md) | Agreement that removes counterevidence | "Am I wrong?", major decisions |
| [Mirrored Advice Check](skills/ep05-mirrored-advice-check/SKILL.md) | Advice that feels uncannily personal | Fortune readings, prediction-based decisions |
| [Safe Delegation](skills/ep06-safe-delegation/SKILL.md) | Finished work built on silent guesses | Delegating whole tasks |
<!-- END GENERATED: skills-table-en -->

## Gate hook

Skills teach an AI how to judge; the [gate hook](hooks/README.en.md) checks
terminal commands before the AI runs them and blocks destructive deletion,
publishing/pushing, and credential access or exfiltration. Deterministic
rules, fail-closed, compatible with Hermes and Claude Code. It is a
risk-reducing gate, not a security boundary; read the script and its limits
before installing. Test evidence: [evals/hook-gate.md](evals/hook-gate.md).

## Skill security scan

Every skill passes a [security scan checklist](docs/en/security-scan-checklist.md)
before shipping: trigger abuse, memory poisoning and excessive-privilege
checks, categories borrowed from NVIDIA SkillSpector's public taxonomy,
deterministic rules running in CI, with planted bad-skill catch and
false-positive numbers stated in the checklist. Also a risk-reducing
gate, not a security boundary.

## Install

**Zero install**: copy the one line for the skill you want from [paste/](paste/) and give it to your agent.

```bash
npx skills add CooLCHI-gun/aiwhy-skills --all
```

Works with agents that read `SKILL.md`, including Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI and OpenCode.

<details>
<summary>Manual install, uninstall and boundaries</summary>

- Manual: copy the skill folder into `~/.agents/skills/` (or `~/.claude/skills/` for Claude Code).
- Uninstall: delete the skill folder; the paste version needs none.
- No guarantee a source is true — only that the citation exists and matches the claim. No deciding for you, no manufactured disagreement.
- No support: Issues/Discussions are closed; feel free to fork.

</details>

## Evidence

<!-- BEGIN GENERATED: eval-link-en -->
- [Blind-test evidence](evals/README.md): seven models, with vs without each skill, method and limits — exactly where the numbers come from.
<!-- END GENERATED: eval-link-en -->
- [Gate hook test evidence](evals/hook-gate.md): results, limits and known bypasses on 115 self-designed cases.

## Docs

[Getting started](docs/en/getting-started.md) · [Changelog](CHANGELOG.md)

Text is licensed under [CC BY 4.0](LICENSE) with attribution to AI為什麼. Papercut characters and channel artwork are not included.
