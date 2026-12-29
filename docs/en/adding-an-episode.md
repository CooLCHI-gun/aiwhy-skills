# Adding an episode

An episode becomes a skill only if it passes three gates:

1. **Clear trigger**: at what moment does the user need it?
2. **Workflow**: steps that change agent behaviour, not just a knowledge summary.
3. **Testable**: an eval case can tell right from wrong behaviour.

Then:

1. Copy `templates/skill-template/` to `skills/epXX-name/`, edit the frontmatter (`name`, symptom-style `description`), write the steps.
2. Add a case in `evals/` and an eval in `evals/`.
3. Run the generators — the README front door updates itself (skills table + blind-test link), no hand-editing:

   ```bash
   python3 scripts/generate_paste.py
   python3 scripts/generate_readme.py
   python3 scripts/validate_skills.py
   ```

4. Update the CHANGELOG (provenance, evidence version).

The README is only a front door: keep it clean and short. Detail belongs in `docs/` and `evals/`, never back in the README. CI checks freshness with `generate_readme.py --check`.
5. Update `scripts/featured.json` to the latest episode (skill, video link, zh/en copy); the homepage feature rotates via the generator. Keep the homepage positioning general, without listing skill names.
