# E0 观测记录摘录（只读引用，非本调查结论）

来源目录：`/home/user/Doubao/chats/38461911638377730/MG4X-MASTER-ENGINEERING-002/next/E0/`
（读取时间 2026-12-26 02:07 +08:00，只读）

## 1) EXECUTION_RECORD.md 第 5 节（行 108–115 原文要点）

- 「**E0 授权前（上一轮基线核验）:** 工作树为干净（dirty=0）；**本轮 E0 首次读取（约 01:27–01:29）:** 已观测到 dirty=9（修改/未跟踪），早于 01:33 的 reflog 记录。」
- 「**01:28:31–01:29:01:** 未跟踪目录出现：`docs/plans/`、`legacy/MG4X-AppBridge-CrashSentinel/p0-remediation-doubao-01/`、`legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-007/008/009/`、对应 `deliverables/` 三个目录与 `rc1-vs-009-code-diff/`；`legacy/IMPORT_MANIFEST.json`、`.gitignore` 被修改（mtime 01:29:01）。」「
- 「**01:33:06–01:39:33:** 外部 git 操作（reflog）：checkout 至 `work/core-v0.2`；cherry-pick `1262663`、`7591418`、`419a641`、`2a80ad4`、`c80149b`；01:37:35 commit `7a9fc0da37c87c5b62fc5a8733ef47cd5dc671cf`…；随后切回 `main`。」
- 「**01:40:48:** 本 E0 快照瞬间读到 HEAD=`7a9fc0da...`、status 45 项（含 staged `engineering/**`）——系外部进程当时检出 `work/core-v0.2` 的状态，**不是 `main` 被移动**。」
- 「**01:40:54 / 01:45:15:** 复核 `refs/heads/main=e5c46de77...` 未变、legacy ref `91dbd411...` 未变、当前分支 `main`、HEAD=`e5c46de77...`；工作树有 2 个修改（`.gitignore`、`legacy/IMPORT_MANIFEST.json`）+ 9 个未跟踪条目；`refs/heads/work/core-v0.2=7a9fc0da...` 为外部新分支；refs 总数 49。」

## 2) E0_EVIDENCE_SNAPSHOT.json（p0_02 字段）

- generated_at_cst = 2026-12-26T01:40:48+08:00
- official_head_at_snapshot_014048 = 7a9fc0da37c87c5b62fc5a8733ef47cd5dc671cf
- official_status_entries_at_snapshot_014048 = 45 项；前 4 项：`M  .gitignore`、`A  engineering/README.md`、`A  engineering/ai-voice-v02/src/main/java/com/mg4x/cockpit/ai/AiContracts.java`、…
- 其中包含：` M legacy/IMPORT_MANIFEST.json`（第 130 行）与 9 条 `?? ...` 未跟踪条目（第 131–139 行）
- official_main_ref = e5c46de77e8b5d121790d1b9c49f9a15d457348b
- official_branch_at_recheck_014054 = main；official_head_at_recheck_014054 = e5c46de77e8b5d121790d1b9c49f9a15d457348b
- official_work_core_v02_branch_ref = 7a9fc0da37c87c5b62fc5a8733ef47cd5dc671cf
- official_ref_count_at_snapshot = 49
- official_observation_note = "External concurrent git activity detected; E0 did not write official repo. At 01:40:48 snapshot HEAD was transiently 7a9fc0da... on work/core-v0.2 with 45 status entries. Recheck at 01:40:54: branch=main, HEAD=e5c46de77..., status 2 modified + 9 untracked; ..."

## 3) E0 会话轨迹（/home/user/.doubao/agent_mode/workspace/.sessions/38461911638377730/agents/m_0cwrHoBa79O/system/trajectory.jsonl）

- L5431–5432：快照脚本（subprocess `git -C official ...`，含 `rev-parse HEAD`、`status --porcelain` 等，timeout=180）输出上述 JSON。
- L5433–5434：01:40:54 复核输出（HEAD=e5c46de…，branch=main；`status --short | awk '{print $1}' | sort | uniq -c` → `9 ??` / `2 M`）。
- L5452–5462 附近：01:45:15 复核输出（observed_head=e5c46de…；refs_count=49）。
- 说明：E0 的 01:40:54 复核只打印了按首列聚合的计数（2 M / 9 ??），**未保存 2 个 M 的文件名清单**。
