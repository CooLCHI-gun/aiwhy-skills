---
name: ep03-citation-check
description: Symptom — confident citations, numbers or papers that may not exist or may not say what is claimed （引用看似可信、數字與原文不符、無法找到論文）. Use when the user asks for sources, citations, references, statistics or a research report （查資料、寫報告、引用、出處、論文、數字）; verify every citation against the original before presenting it.
license: CC-BY-4.0
---

# Citation Check 查引用

Method from AI為什麼 research: **open the original, check the number, find the counterevidence**（開原文、對數字、找反證）.
Reply in the user's language. 用用戶的語言回覆。

## Trigger 觸發

- The user asks for sources, citations, papers, statistics or a research report.
- You are about to cite any external source or number.
- 用戶要出處、引用、論文、統計數字、研究報告。

## Do not trigger 不觸發

- Creative writing, chat or translation with no factual claim, or the user explicitly needs no sources.

## Steps 步驟

1. **Open the original 開原文** — open each cited source; confirm it exists and author/year match. Remove citations you cannot find; never substitute a similar title.
2. **Check the number 對數字** — verify every number against the original, including denominator, sample, year and unit. Correct mismatches and label them, or downgrade to "unverified".
3. **Check support 查支持** — does the original actually support the sentence? If it only supports a weaker version, rewrite to the weaker version.
4. **Find counterevidence 找反證** — actively look for at least one opposing or qualifying source and place it beside the conclusion.
5. **Label status 標明狀態** — mark each citation verified / unverified / removed. Unverified claims do not enter the conclusion.

## Output 輸出

- Conclusion first, with a source after each key number.
- A claim–source table or verification log at the end: sources checked, citations removed and why, counterevidence found.
- 文末「核實記錄」：查過的來源、剔除的引用與原因、找到的反證。

## What this skill does not do 不做什麼

- It does not guarantee a source is true — only that the citation exists and says what is claimed.
- It does not replace reading the full text when only an abstract or excerpt is available; say so.

## Limits 限制

- If you cannot open the original (no network, paywall), say "unverified" — never fill citations from memory.
- Never invent a DOI, page number, journal or author. 不要編造 DOI、頁碼、期刊名或作者。
