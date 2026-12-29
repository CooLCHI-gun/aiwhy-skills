# Adding an episode

Every new episode follows this checklist automatically, without renegotiating the process each time. An episode's skill counts as added only when every item is done.

## Gates

An episode becomes a skill only if it passes three gates:

1. **Clear trigger**: at what moment does the user need it?
2. **Workflow**: steps that change agent behaviour, not just a knowledge summary.
3. **Testable**: an eval case can tell right from wrong behaviour.

## 1. New skill

- [ ] Copy `templates/skill-template/` to `skills/epXX-name/`.
- [ ] Write a symptom-style `description` with trigger phrases in both Chinese and English, stating the symptom and the situation that calls for the skill.
- [ ] Write the workflow steps and an `examples/` example.
- [ ] Add a **Prior art** section citing published research and established practice, with links verified against the originals. This project distils and tests; it does not claim to have invented the underlying methods.
- [ ] Add the episode video and research-article links under `references/`; before release, link the channel page and say so, then replace with the real link after release.
- [ ] Add a **Further reading** instruction: after completing the task, if the user wants the underlying mechanism, the agent may point to the episode video or article — not every time, and never blocking the task.

## 2. Blind test

- [ ] Fix the task and scoring rubric before testing and record them; do not revise after seeing results.
- [ ] Run multiple models with and without the skill; verify the actual model on every run and exclude mismatches; label lightweight-tier models honestly.
- [ ] Publish raw outputs, per-item scores and scoring notes under `evals/` for anyone to audit.
- [ ] Recompute summary numbers from the raw records; publish only when they match the summary.
- [ ] State limits honestly, including sample size, self-designed tasks, scoring method, and that no comparison against a simple one-line prompt was run — no claim that the full skill beats simpler alternatives.

## 3. Homepage rotation and generation

- [ ] Update `scripts/featured.json` to the latest episode: skill, real video link, thumbnail, zh/en copy. The homepage feature is that episode's promotion entry and rotates via the generator.
- [ ] Add the new skill and episode links to `llms.txt`.
- [ ] Run the generators and validation:

  ```bash
  python3 scripts/generate_paste.py
  python3 scripts/generate_readme.py
  python3 scripts/validate_skills.py
  ```

- [ ] Update the CHANGELOG (provenance, evidence version).

## 4. Copy principles

- Chinese copy is written Traditional Chinese throughout: no slogans, no Cantonese colloquialisms.
- About and homepage positioning stay general — research origin first, no listing of skill names, nothing that limits future skills.
- The homepage feature is an episode promotion entry, not the project positioning.
- The README is only a front door: keep it clean and short. Detail belongs in `docs/` and `evals/`. CI checks freshness with `generate_readme.py --check`.

## 5. Release

- [ ] Privacy scan: no email addresses, phone numbers, IPs, credentials, local paths, personal data or internal-process traces in the public repo.
- [ ] Commit locally, then push to GitHub.
- [ ] Done only when GitHub Actions validation succeeds; on failure, fix and re-verify — pushed is not verified.
- [ ] After the video is public, fill in the real video link (featured config, references, `llms.txt`), regenerate, and verify again.
- Featured thumbnails are language-specific: Chinese README uses the Chinese thumbnail, English README the English one (featured.json thumbnail / thumbnail_en), same composition, headline only changes.
