# 新增一集

將一集內容整理為技能之前，須先符合以下三項條件：

1. **有明確觸發情境**：用戶在甚麼情況下需要使用它？
2. **有工作流**：步驟能改變 agent 行為，不只是知識摘要。
3. **可以評測**：能設計評測案例，以分辨正確與錯誤的處理方式。

符合條件後：

1. 複製 `templates/skill-template/` 到 `skills/epXX-名稱/`，修改 frontmatter（`name` 及 `description`，後者須說明觸發情境），並撰寫處理步驟。
2. 在 `evals/` 新增評測案例，包括任務及評分準則。
3. 執行生成器，README 的技能表格及盲測連結會自動更新，無須手動修改 README：

   ```bash
   python3 scripts/generate_paste.py
   python3 scripts/generate_readme.py
   python3 scripts/validate_skills.py
   ```

4. 更新 CHANGELOG（方法出處、證據版本）。

README 為項目首頁，應保持簡潔；詳細內容應存放於 `docs/` 及 `evals/`，不應加入 README。CI 會執行 `generate_readme.py --check`，以核實 README 是否已更新至最新版本。
5. 將 `scripts/featured.json` 更新為最新一集（技能、影片連結及中英文簡介），首頁精選會隨生成器輪換；首頁定位保持通用，不列舉技能名稱。
