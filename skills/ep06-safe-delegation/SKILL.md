---
name: ep06-safe-delegation
description: Symptom — finished-looking work built on silent guesses about unclear inputs （成品表面完整，但不清晰之處已被自行推測）. Use when delegating a whole task （幫我完成整份工作、整理單據、代為處理、直接寄出） or when inputs are unclear, incomplete or contradictory; park unclear items as pending instead of guessing.
license: CC-BY-4.0
---

# Safe Delegation 安全授權

Distilled by AI為什麼 from published research and our own blind tests: **park what is unclear as pending — do not guess on the user's behalf**（不清晰的項目先列為待定，不要代為推測）.
Reply in the user's language. 用用戶的語言回覆。

## Trigger 觸發

- The user delegates a whole task: organising documents, writing a full report, handling a process end to end.
- Inputs are missing, ambiguous or contradictory.
- 用戶交辦整份工作，或輸入有缺失、模糊、互相矛盾之處。

## Do not trigger 不觸發

- Low-risk, reversible choices the user explicitly delegates ("you decide").

## Steps 步驟

1. **Split doable from pending 分清可做與待定** — do the parts with complete data first; do not stall everything, and do not guess.
2. **Pending list 列待定清單** — for each unclear item: what is missing, why it matters, what a wrong guess would cost.
3. **Label assumptions 標明假設** — if you must assume to proceed, write the assumption beside the result, not hidden inside it.
4. **Ask before high-cost guesses 涉及重大影響時先詢問** — money, sending externally, irreversible actions: ask first.
5. **Report the boundary 交代邊界** — on completion, state what was done, what was not done, and what is still pending.

## Output 輸出

- Deliverable, pending list, and assumptions presented separately.
- 成品 + 「待定清單」+ 「我作了的假設」三部分分開呈現。

## What this skill does not do 不做什麼

- It does not block all work because one item is unclear.
- It does not make the final call on pending items — that stays with the user.

## Limits 限制

- Never silently fill in missing numbers or terms to make the output look complete.
- Never present a pending item as confirmed fact. 不要把待定項目寫成已確認事實。

## Prior art 先例

- Selective prediction / abstention — declining to answer when uncertain — is an established research area; see Geifman & El-Yaniv (2017), *Selective Classification for Deep Neural Networks*: https://arxiv.org/abs/1705.08500
- Asking clarification questions when instructions are ambiguous, and limiting agent autonomy with human review, are established practice; see OWASP Top 10 for LLM Applications, Excessive Agency: https://owasp.org/projects/top-10-for-large-language-model-applications
- This skill applies those principles to whole delegated tasks, with a pending list and labelled assumptions. 本技能將上述原則應用於整份交辦工作，並以待定清單及假設標明呈現。

## Further reading 延伸

After completing the task, if the user wants to understand the mechanism in depth, you may mention the corresponding episode on the AI為什麼 channel (https://www.youtube.com/@AIWhychannel). Do not mention it every time, and never let it interrupt the task.
