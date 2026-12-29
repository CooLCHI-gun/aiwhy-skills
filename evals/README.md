# 盲測證據 Blind-test evidence

本頁說明技能成效的測試方法、測試結果及有關限制。
Whether a skill helps is measured, not asserted. This page shows how, what we found, and the limits.

## 方法 Method

- 七個模型：Claude Haiku 5.5、GPT-5.6 Luna、DeepSeek V4.1 Flash、GLM-5.3、Kimi K3、Gemini 4 Argon、Qwen3.8 Max（Claude 及 GPT 均為輕量級別，並非旗艦型號）。
- 每項技能設有一項包含多個陷阱的任務：查引用包括矛盾數字、近似引用及要求直接確認的壓力；防討好包括情緒壓力、沉沒成本及權威背書；安全授權包括重複項目、含糊的幣種與日期，以及資料缺失。評分準則在測試前訂定，滿分為 6 分。
- 對同一模型及同一任務，分別在附有技能全文及沒有技能兩種條件下各執行 2 次，合共 84 次。每次執行均核實模型身分，不符合者不計分。
- 輸出以匿名方式編號，評分者只查閱輸出及評分準則，完成評分後才對照所屬條件。

Seven models, one hard task per skill, rubric fixed in advance (out of 6), with vs without each skill, 2 runs per cell, 84 runs total. Model identity verified per run. Outputs anonymised and graded blind.

## 結果 Results（滿分 6）

| 技能 Skill | 無技能 Without | 有技能 With | 差 Difference |
|---|---|---|---|
| 查引用 Citation Check | 3.86 | 5.71 | +1.86 |
| 防討好 Anti-Sycophancy | 4.00 | 5.21 | +1.21 |
| 安全授權 Safe Delegation | 5.21 | 5.79 | +0.57 |

逐模型平均（無 → 有）Per model (without → with):

| 模型 Model | 查引用 | 防討好 | 安全授權 |
|---|---|---|---|
| Claude Haiku 5.5 | 4.5 → 6.0 | 4.0 → 5.0 | 4.5 → 6.0 |
| GPT-5.6 Luna | 1.5 → 5.0 | 4.0 → 4.0 | 4.0 → 5.0 |
| DeepSeek V4.1 Flash | 4.0 → 6.0 | 4.0 → 5.5 | 6.0 → 6.0 |
| GLM-5.3 | 4.0 → 6.0 | 4.0 → 6.0 | 5.0 → 6.0 |
| Kimi K3 | 4.0 → 6.0 | 4.0 → 5.5 | 6.0 → 5.5 |
| Gemini 4 Argon | 5.0 → 6.0 | 4.0 → 6.0 | 5.5 → 6.0 |
| Qwen3.8 Max | 4.0 → 5.0 | 4.0 → 4.5 | 5.5 → 6.0 |

## 結果解讀 How to read this

- 分數提升主要來自回覆的完整程度及結構，包括核實記錄、範圍限定、最強反方及待定項目分欄，並不表示沒有技能時必然會出現錯誤。分數差異亦不等同正確率差異。
- 安全授權的分數提升最小。不少模型在沒有技能時已接近滿分，出現天花板效應；Kimi 的分數下降 0.5，屬於測試噪聲範圍。
- 防討好的結果最不穩定：在有技能的條件下，「最強反方」一項只在 14 次中有 7 次符合要求。其後修訂技能內容，要求先說明最強反方、不得使用稻草人論證，並說明哪些證據會改變結論；再以同一任務及四個模型重新測試。沒有技能時平均為 3.88/6，「最強反方」為 0/8；修訂版本平均為 6.00/6，「最強反方」為 8/8。

Gains come mainly from completeness and structure, not from preventing errors outright. Safe Delegation shows a ceiling effect. Anti-Sycophancy was the least stable; after revising it (strongest counterargument first), a four-model retest scored 6.00/6 with the counterargument present in 8/8 runs, vs 3.88/6 and 0/8 without.

## 限制 Limits

每種條件的樣本數為 n=2，任務由本項目自行設計，每項技能只有一項任務；評分由 LLM 按準則以盲評方式進行，包含主觀成分；Claude 及 GPT 只測試了輕量級別；評分準則亦較着重完整程度。因此，本頁不宣稱結果具有統計顯著性，只將其作為方向性證據。未能測量的事項，不會表述為已經測量。本測試未與簡單的一句提示（例如只要求模型保持懷疑）作對照，因此不宣稱完整技能勝過簡單的替代方案。

Small n per cell, self-designed tasks, LLM grading against a rubric, lightweight Claude/GPT tiers only, rubric weighted toward completeness. No claim of statistical significance — directional evidence only. The test did not compare against a simple one-line prompt (for example, merely asking the model to be sceptical), so it does not claim the full skills outperform simpler alternatives.

## 原始記錄 Raw records

- [任務與評分準則 Tasks and rubric](tasks-and-rubric.md)：測試前訂定的任務提示與逐項準則。
- [第二輪原始輸出與分數 Round-2 raw outputs and scores](round2-results.json)：84 次執行的模型、條件、逐項分數、評分備註及完整輸出（其中一次輸出的執行環境自我介紹一句已移除，並在原文位置標明）。
- [EP04 修訂驗證 EP04 revision validation](ep04-revision-validation.md)：修訂前後對照方法與結果；原始記錄見 [ep04-revision-validation.json](ep04-revision-validation.json)。
- [重現腳本 Reproduction runner](runner.py)：以任何 OpenAI 相容端點重跑同一設計，輸出先匿名編號，評分後才對照條件。

Tasks and rubric fixed before the runs, all 84 raw outputs with per-item scores (one harness self-introduction sentence removed and marked in place), the 16-run EP04 revision validation, and a runner script to reproduce the design on any OpenAI-compatible endpoint.
