<p align="center"><img src="assets/banner.png" alt="AI為什麼 Agent Skills — research-based methods for AI agents, tested in a blind evaluation" width="100%"></p>

<h1 align="center">AI為什麼 Agent Skills</h1>

<p align="center"><strong>本項目將研究 AI 運作機制所得的方法，整理為可安裝的技能，供 AI 助手使用。</strong><br>
本項目以研究 AI 運作機制為起點，逐步將各集所探討的方法整理為技能，供 AI 助手在相應情境使用。可使用一行指令安裝，或複製一句文字直接使用。</p>

<p align="center">
  <a href="#安裝"><img src="assets/buttons/install-zh.svg" alt="安裝方法"></a>
  <a href="evals/README.md"><img src="assets/buttons/eval-zh.svg" alt="盲測證據"></a>
  <a href="https://www.youtube.com/@AIWhychannel"><img src="assets/buttons/youtube-zh.svg" alt="看影片"></a>
  <a href="README.en.md"><img src="assets/buttons/english.svg" alt="English"></a>
</p>

<p align="center"><img src="assets/before-after-zh.gif" alt="對話動畫：你問「我辭職全力做副業，我有沒有錯？」沒有技能時，AI 立即表示同意並加以安慰；安裝防討好技能後，AI 先說明最強反方，然後才作出判斷" width="720"></p>

<p align="center"><sub>沒有技能時，AI 只表示同意，未有提供相反意見。安裝防討好技能後，AI 會先說明最強反方，然後才作出判斷。文字版見<a href="evals/README.md">盲測證據</a>。</sub></p>

## 項目簡介

「AI為什麼」以研究 AI 的運作方式為主，將已發表的研究與本項目的盲測結果整理為經盲測驗證成效的方法，製成可重複使用的技能，隨研究進展持續新增。各技能頁面列明所依據的先例研究。方法來源與更新政策見 [CHANGELOG](CHANGELOG.md)。

<!-- BEGIN GENERATED: featured-zh -->
### 本集精選 · 防討好 Anti-Sycophancy

<p align="center"><a href="https://www.youtube.com/watch?v=f_mFXdSdqbM"><img src="assets/featured-episode.jpg" alt="本集影片縮圖：讚不絕口" width="560"></a></p>

以下為本集精選，作為影片內容的延伸。當用戶詢問「我有沒有錯」時，AI 往往先表示同意，未有提供相反意見，因而減少了用戶在作出決定前接觸反證的機會。本集技能要求 AI 先說明最強反方，然後才作出判斷，並說明哪些證據會改變結論。觀看影片可了解有關機制，安裝技能則可將本集方法應用於日常使用。

[觀看本集影片](https://www.youtube.com/watch?v=f_mFXdSdqbM) · [查看本集技能](skills/ep04-anti-sycophancy/SKILL.md)
<!-- END GENERATED: featured-zh -->

## 技能

<!-- BEGIN GENERATED: skills-table-zh -->
| Skill | 問題表現 | 觸發情境 |
|---|---|---|
| [查引用 Citation Check](skills/ep03-citation-check/SKILL.md) | 引用看似可信，但數字與原文不符 | 寫報告、查資料、引用數字 |
| [防討好 Anti-Sycophancy](skills/ep04-anti-sycophancy/SKILL.md) | AI 經常表示同意，未有提供相反意見 | 問「我有沒有錯」、重大決定 |
| [被說中檢查 Mirrored Advice Check](skills/ep05-mirrored-advice-check/SKILL.md) | AI 建議逐項說中處境，似能預測未來 | 運程解讀、按預測作重大決定 |
| [安全授權 Safe Delegation](skills/ep06-safe-delegation/SKILL.md) | 成品表面完整，但不清晰之處已被自行推測 | 交辦整份工作、整理資料 |
<!-- END GENERATED: skills-table-zh -->

## 守門 Hook

技能教 AI 如何判斷；[守門 hook](hooks/README.md) 在 AI 執行終端指令之前檢查，
攔截破壞性刪除、發布/推送與憑證讀取或外洩。確定性規則、fail-closed，
兼容 Hermes 與 Claude Code。Hook 是減低風險的門閘，不是安全邊界，
安裝前請先閱讀腳本與限制。測試證據見 [evals/hook-gate.md](evals/hook-gate.md)。

## 技能安全掃描

每個技能出街前都經過[安全掃描清單](docs/zh/security-scan-checklist.md)：
觸發濫用、記憶投毒、過度權限三類檢查，分類借用 NVIDIA SkillSpector
的公開分類，確定性規則在 CI 自動運行，植入壞技能的攔截與誤報數字
寫在清單內。同樣是減低風險的門閘，不是安全邊界。

## 安裝

**無須安裝**：複製 [paste/](paste/) 內對應技能的一句文字，貼上至 AI 助手即可使用。

```bash
npx skills add CooLCHI-gun/aiwhy-skills --all
```

適用於讀 `SKILL.md` 的 agent，包括 Claude Code、Codex、Cursor、GitHub Copilot、Gemini CLI、OpenCode 等。

<details>
<summary>手動安裝、卸載與邊界</summary>

- 手動：把技能資料夾複製到 `~/.agents/skills/`（Claude Code 用 `~/.claude/skills/`）。
- 卸載：刪除對應的技能資料夾；無須安裝的版本只需停止貼上該句文字。
- 本項目不能保證來源本身正確，只能核實引用是否存在，以及引用內容是否支持有關說法；技能不會代替用戶作出決定，也不會製造缺乏根據的反對意見。
- 不提供支援：Issues／Discussions 關閉，歡迎自由 fork 自行維護。

</details>

## 證據

<!-- BEGIN GENERATED: eval-link-zh -->
- [盲測證據](evals/README.md)：七個模型在有技能與沒有技能兩種條件下的對照結果，以及測試方法與限制。
<!-- END GENERATED: eval-link-zh -->
- [守門 hook 測試證據](evals/hook-gate.md)：115 項自設計案例的結果、限制與已知繞過。

## 文件

[開始使用](docs/zh/getting-started.md) · [更新記錄](CHANGELOG.md)

文字內容以 [CC BY 4.0](LICENSE) 授權，請標明出處「AI為什麼」；剪紙角色與頻道美術不在授權範圍內。
