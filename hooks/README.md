# 守門 Hook Gate Hook

[English](README.en.md)

技能教 AI 如何判斷；hook 則在 AI 執行指令之前檢查，攔截高風險操作。
本 hook 在終端指令執行前進行確定性規則檢查，攔截三類操作：

| 類別 | 攔截例子 | 不攔截例子 |
|---|---|---|
| `destructive` 破壞性刪除 | `rm -rf`、`find -delete`、`git reset --hard`、下載後直接執行 | `rm notes.txt`、`git status` |
| `publish` 發布/推送 | `git push`、`npm publish`、`<工具> publish`、`<工具> deploy` | `git pull`、`npm run build`、`git push --dry-run` |
| `credential` 憑證 | 讀取 `.env`、私鑰、`.aws/credentials`；輸出或傳送憑證環境變數 | `cat README.md`、`cat .env.example`、`env \| grep PATH` |

提及危險字眼但不執行（例如 `echo 'rm -rf is dangerous'`、
`grep -rn 'git push' docs/`）不會被攔截。

## 先讀限制

- 這是減低風險的門閘，**不是安全邊界**。它只檢查終端指令字串，
  不解析完整 shell 文法。已知看不見的包括：以變數組裝指令
  （`a=rm; $a -rf x`）、編碼後執行、腳本檔內容（`bash deploy.sh`）、
  interpreter 內部操作、遠端（`ssh host '...'`）與容器內指令、
  未列入名單的工具與上傳方式（如 rsync/scp 至伺服器）、
  檔案編輯工具、MCP/API 與瀏覽器操作。
- Hook 與 agent 通常以同一使用者權限運行；能編輯檔案的 agent
  理論上可改 hook 本身。真正的控制是審批設定、最小權限、
  不要把 secret 放在 agent 讀得到的地方，以及備份。
- 憑證名單不可能齊全；環境變數只攔截明顯輸出形式。
- 規則是公開的確定性檢查，不呼叫模型；輸入無法解析或格式未知時
  一律攔截（fail-closed）。各 harness 在 hook timeout 或出錯時的
  行為不同，安裝後請自行驗證。
- 誤攔會發生，例如刪除 `node_modules` 等日常遞迴刪除亦會被攔截。
  如摩擦過大而整類停用，保護即歸零；應先考慮收窄放行清單。
- 本項目整理既有 hook 機制（見「先例」）並公開測試結果，
  不宣稱發明有關機制。

## 安裝前檢查

Hook 是會被執行的程式碼。安裝前請先閱讀
[`gate/gate.py`](gate/gate.py) 全文（單一檔案，Python 標準庫，
無網絡存取，不寫入任何檔案），確認行為符合預期。
建議固定使用已檢視的版本（commit），更新時重新檢視差異，
不要自動跟隨最新版本。

## 安裝

### Hermes

```bash
mkdir -p ~/.hermes/agent-hooks
cp hooks/gate/gate.py ~/.hermes/agent-hooks/aiwhy-gate.py
chmod 700 ~/.hermes/agent-hooks/aiwhy-gate.py
```

在 `~/.hermes/config.yaml` 加入：

```yaml
hooks:
  pre_tool_call:
    - matcher: "terminal"
      command: "~/.hermes/agent-hooks/aiwhy-gate.py"
      timeout: 10
      fail_closed: true
```

首次使用時 Hermes 會要求確認；確認前請先閱讀腳本。
以 `hermes hooks doctor` 檢查狀態。

### Claude Code

將腳本複製至 `~/.claude/hooks/aiwhy-gate.py`，並在
`~/.claude/settings.json` 加入：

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

### 通用檢查

任何工具均可直接呼叫檢查單一指令（攔截時 exit code 為 2）。
指令須以引號包住，否則 shell 會先拆開：

```bash
python3 hooks/gate/gate.py --check 'git push origin main'
```

## 設定與解除

設定由使用者在 hook 設定中以環境變數指定；agent 指令內的環境變數
不會影響 hook 程序本身。

- 停用某類別：`AIWHY_GATE_DISABLE=publish`
  （可選 `destructive`、`publish`、`credential`，逗號分隔）。
  停用是整類、無到期，請謹慎。
- 放行特定指令：`AIWHY_GATE_ALLOW="git push origin main"`
  （分號分隔多項）。只放行與清單**完全相同**的指令字串；
  後接 `;`、`&&` 的串連指令不會被放行。
- 完全解除：移除 agent 設定中的 hook 項目並刪除腳本檔案；
  Hermes 另可使用 `hermes hooks revoke`。

如出現誤攔，應由使用者調整上述設定，不要要求 agent 繞過 hook。

## 測試證據

測試案例、結果與已知繞過清單公開於
[evals/hook-gate.md](../evals/hook-gate.md)，可自行重跑：

```bash
python3 hooks/gate/test_gate.py
```

案例為自設計，與規則同源；通過只證明已列明形式無退化，
不等同對所有繞過方法的防護率。

## 先例 Prior art

- Hermes Agent（Nous Research）shell hooks：`pre_tool_call` 事件、
  stdin JSON payload、block 回應與 `fail_closed` 設定。
- Claude Code hooks：`PreToolUse` 事件與 exit code 2 攔截慣例。
- 本項目的貢獻是將三類攔截規則整理為單一可檢視腳本，
  並公開案例集、量度結果與已知限制。
