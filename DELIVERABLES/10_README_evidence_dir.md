# MG4X-REPO-INTEGRITY-INCIDENT-001 · 证据目录说明（README）

> 正式仓库外部并发写入独立调查 · **只读取证** · 任务编号 `MG4X-REPO-INTEGRITY-INCIDENT-001`
> 执行者：豆包（会话 `38461992454509314` / agent `m_0cwrsaftDnJ`）
> 被调查仓库：`/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit`
> 主证据 cutoff：**2026-12-26 02:14:00 +08:00**；post-cutoff 追加观测：**02:17:54–02:21:35**（`raw/15`、`raw/16`）

---

## 一句话结论

`7a9fc0da…` 与 01:28–02:10 的全部仓库写入**不是 E0 执行的**，而是**会话 38461952001249538（agent `m_0cwrstbouGA`）**在用户消息「那现在所有的项目的源代码写入仓库内部」及「继续」触发下，向正式仓库导入快照、建 `work/core-v0.2`、cherry-pick、提交 `7a9fc0da`/`3470727c`/`ae7369dc`（post-cutoff 又提交 `074f58e0`）、两次 `git branch -f work/source-unification main` 的结果；`work/launcher-v2-round2` 来自会话 38461970002679042 的 `git worktree add`。**仓库仍被该会话持续写入，任务书基线 `main=e5c46de` 已前移 3 个提交。**

| 判定项 | 结果 |
|---|---|
| Git 引用完整性 | **PASS**（对象/引用完整、fsck exit 0、无历史改写；但有 4 个引用发生漂移/新增） |
| main 基线完整性 | **FAIL**（cutoff：`ae7369dc`；post-cutoff：`074f58e0`；任务书基线 `e5c46de` 不再是 main，但仍是其祖先、未被改写） |
| 工作树完整性 | **FAIL**（窗口内反复脏→被提交收编→再脏；02:21 干净只是第 4 次 `add -A` 的结果） |
| 操作来源 | **CONFIRMED**（逐条命令+输出+reflog 对应；作者名/时间戳未用作归因） |
| 是否存在无法解释的写入 | **UNKNOWN**（U-01 00:48 的 index.lock 来源不明；U-02 01:35 的锁不能排除是本调查早期只读 `status` 的瞬时副作用；另有 E0 观测细节不对齐） |
| 是否适合继续工程开发 | **NO**（冻结门禁 + 基线漂移 + 持续并发写入；仅适合只读审查，且必须以完整 SHA 对象身份锚定） |

---

## 目录结构

```
MG4X-REPO-INTEGRITY-INCIDENT-001/
├── README.md                          ← 本文件
├── INCIDENT_EXECUTIVE_SUMMARY.md      ← ① 执行摘要（六项判定 + 事实对比 + 时间线）
├── GIT_REF_AND_REFLOG_EVIDENCE.md     ← ② 50 条 refs 全表 + reflog 原文 + 漂移 + fsck
├── COMMIT_7A9FC0DA_FORENSIC_REPORT.md ← ③ 7a9fc0da 对象/父链/变更清单/会话对账
├── WORKTREE_CHANGE_INVENTORY.csv      ← ④ 17 行：2 M（含 .gitignore 澄清）+ 4 M + 1 新文件 + 9 未跟踪
├── UNTRACKED_FILE_SHA256.csv          ← ⑤ 1,243 行逐文件 SHA-256 / blob OID / 比对
├── EXECUTION_SOURCE_TRACE.md          ← ⑥ 来源追踪（CONFIRMED / 推测 / UNKNOWN）
├── MAIN_BASELINE_INTEGRITY_REPORT.md  ← ⑦ main 基线完整性（e5c46de→3470727c→ae7369dc→074f58e0）
├── UNKNOWN_AND_UNRESOLVED_ITEMS.md    ← ⑧ U-01…U-10 未解项与关闭条件
├── SHA256SUMS.txt                     ← ⑨ 本目录全部交付物+raw 的 SHA-256（sha256sum -c 可验）
├── EXECUTION_RECORD.md                ← 调查执行记录 + 自我披露（含 01:35 index.lock 的可能自身来源）
├── MG4X-REPO-INTEGRITY-INCIDENT-001_evidence.zip  ← 上述全部文件（不含 ZIP 自身）打包
├── logs/                              ← 空目录（预留）
└── raw/                               ← 原始采集（只读命令输出逐字保存）
    ├── 00_capture_meta.txt            (01:51:46 起始元数据)
    ├── 01_all_refs_0154.txt           (49 refs @ ~01:51)
    ├── 02_reflog_HEAD_raw.txt         (.git/logs/HEAD 原文)
    ├── 03_commit_7a9fc0da_forensics.txt
    ├── 04_worktree_status_0155.txt    (01:52:07 干净)
    ├── 05_commit_3470727c_forensics.txt
    ├── 06_7a9fc0da_patch_and_chain.txt
    ├── 07_recheck_0205_state.txt      (02:00–02:03 复核、fsck、count-objects)
    ├── 08_wave2_state_0205.txt        (02:05:49：8 M + 6 ??)
    ├── 09_untracked_aggregates.json   (9 条目聚合)
    ├── 10_wave2_untracked_files_sha256.csv
    ├── 11_wave2_inventory.txt
    ├── 12_writer_session_evidence.md  (写者会话轨迹 L1–L466 摘录)
    ├── 13_e0_observation_extract.md   (E0 观测摘录)
    ├── 14_final_state_0213.txt        (02:13:51：50 refs、ae7369dc、numstat)
    ├── 15_writer_session_tail_L467_484.md (post-cutoff：ae7369dc 落盘 + voice-013 在途)
    └── 16_post_cutoff_state_0217.txt  (02:17:54–02:21:35：074f58e0、status 0、2 worktrees)
```

（`①`–`⑨` 对应任务书「五、交付物」的 9 项。）

---

## 复核方法（只读）

```bash
# 0) 先校验证据完整性
cd /home/user/Doubao/chats/38461992454509314/MG4X-REPO-INTEGRITY-INCIDENT-001
sha256sum -c SHA256SUMS.txt

# 1) 核对当前仓库状态（务必带 GIT_OPTIONAL_LOCKS=0；注意仓库可能仍在变化）
export GIT_OPTIONAL_LOCKS=0
REPO=/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
git -C "$REPO" rev-parse HEAD main 'work/core-v0.2^{commit}'
git -C "$REPO" log --format='%H %P %ci %s' -4 main
tail -n 15 "$REPO/.git/logs/HEAD"
```

- CSV 为 UTF-8（无 BOM），`WORKTREE_CHANGE_INVENTORY.csv` 17 行数据 + 表头；`UNTRACKED_FILE_SHA256.csv` 1,243 行数据 + 表头。
- `UNTRACKED_FILE_SHA256.csv` 的聚合规则：按相对路径排序，逐行 `"<sha256>  <relative_path>\n"` 串联后取 SHA-256（与 `raw/09` 对照）。
- 时间一律 UTC+8（+08:00）。epoch 换算已用 Python `datetime.fromtimestamp(...,+08:00)` 核验。

---

## 重要提醒

1. **本调查不构成任何工程实施授权**；冻结条件维持：P0-01 FAIL/OPEN、P0-02 FAIL/OPEN、PR #1 HOLD、PR #2/#3 禁止合并、G0 FAIL、P6 暂停、E1–E7 未授权。
2. **本调查不代替 DSH 七份独立审查交付物**（仍须单独完成）。
3. **不得以工作树作为基线**；只以完整 commit SHA / Git 对象身份为基线（可用：`e5c46de…` 任务书基线、`3470727c…`、`ae7369dc…`、`074f58e0…` post-cutoff）。
4. 本证据目录**不是** E0 的取证目录（E0 的在 `…/38461911638377730/MG4X-REPO-INTEGRITY-INCIDENT-001/`），两者独立。
5. 仓库在 cutoff 后仍继续变化（02:17:54 出现第 4 个提交 `074f58e0`）；引用任何「当前 HEAD」前请重新核对。
6. 调查已停止，等待用户审核。
