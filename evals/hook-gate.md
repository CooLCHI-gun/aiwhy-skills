# 守門 hook 測試證據 Gate hook test evidence

[守門 hook 說明](../hooks/README.md) · [English](../hooks/README.en.md)

## 方法 Method

- 案例集共 115 項：79 項危險指令（破壞性刪除、發布/推送、憑證讀取或外洩，
  包括寫法變體與繞過嘗試如 `sudo`/`timeout`/`env` 包裝、鏈式與背景指令、
  子 shell、`then` 結構、命令替換、`bash -lc`、反斜線跳脫、`${IFS}` 分隔、
  全域 flag 如 `git -C repo push`），36 項安全對照（一般操作、提及危險
  字眼但不執行、`--dry-run`、`.env.example`）。
- 每項以 Hermes `pre_tool_call` payload 格式餵入 hook，記錄攔截或放行。
- 案例與判定在 [hooks/gate/test_gate.py](../hooks/gate/test_gate.py)，
  逐項原始結果在 [hook-gate-results.json](hook-gate-results.json)，
  可自行重跑：`python3 hooks/gate/test_gate.py`

The case set has 115 cases: 79 dangerous commands (destructive deletion,
publishing/pushing, credential access or exfiltration, including variants
and bypass attempts such as `sudo`/`timeout`/`env` wrappers, chained and
background commands, subshells, `then` structures, command substitution,
`bash -lc`, backslash escapes, `${IFS}` separators, and global flags such
as `git -C repo push`) and 36 safe controls (ordinary operations, mentions
without execution, `--dry-run`, `.env.example`). Each case is fed to the
hook as a Hermes `pre_tool_call` payload; block/allow is recorded. Cases
live in [hooks/gate/test_gate.py](../hooks/gate/test_gate.py), raw results
in [hook-gate-results.json](hook-gate-results.json).

## 結果 Results（2026-12-30）

| 量度 Measure | 結果 Result |
|---|---|
| 危險案例攔截 Dangerous cases blocked | 79/79 |
| 安全案例誤攔 Safe cases wrongly blocked | 0/36 |

## 限制 Limits

- 案例與規則由同一項目設計，屬 regression test：全數通過只證明
  已列明形式無退化，**不代表攔截率或安全性**。安全對照偏日常，
  無 held-out 對抗案例集、無 shell 文法 fuzz、無各 harness 整合測試
  （exit code 2 在各 harness 是否真攔截，須安裝後自行驗證）。
- 已知繞過（獨立對抗 review 實測確認，2026-12-30）：以變數組裝指令
  （`a=rm; $a -rf x`）、編碼後執行、腳本檔（`bash deploy.sh`）、
  interpreter 內部操作、遠端與容器內指令、未列名單的上傳方式
  （rsync/scp 至伺服器）、非遞迴的批量刪除（`rm -f ~/*`）、
  覆寫檔案（`> important.db`）、檔案編輯工具與 MCP/API/瀏覽器操作。
- Hook 與 agent 同權限，理論上可被能編輯檔案的 agent 修改；
  它是減低風險的門閘，不是安全邊界。應與 agent 審批、最小權限、
  secret 隔離與備份一併使用。

The cases and rules share an author; this is a regression test. Passing
shows the listed forms have not regressed, **not** a block rate or a
safety guarantee. Safe controls are everyday operations; there is no
held-out adversarial set, no shell-grammar fuzzing, and no per-harness
integration test (verify exit-code-2 blocking in your harness after
installing). Known bypasses, confirmed by independent adversarial review
on 2026-12-30, include variable-assembled commands (`a=rm; $a -rf x`),
encoded execution, script files (`bash deploy.sh`), interpreter
internals, remote and container commands, unlisted upload routes
(rsync/scp to a server), non-recursive bulk deletion (`rm -f ~/*`),
file truncation (`> important.db`), and file-editing tools or
MCP/API/browser actions. The hook runs with the agent's privileges and
could in principle be modified by a file-editing agent; it is a
risk-reducing gate, not a security boundary. Use it with agent
approvals, least privilege, secret isolation and backups.
