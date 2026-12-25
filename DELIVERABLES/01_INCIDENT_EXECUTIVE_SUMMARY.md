# MG4X-REPO-INTEGRITY-INCIDENT-001 · 事件执行摘要（Executive Summary）

| 项 | 内容 |
|---|---|
| 任务编号 | MG4X-REPO-INTEGRITY-INCIDENT-001 |
| 任务性质 | 正式仓库外部并发写入独立调查 · **只读取证** |
| 被调查仓库 | `/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit`（无 remote） |
| 证据目录（仓库外） | `/home/user/Doubao/chats/38461992454509314/MG4X-REPO-INTEGRITY-INCIDENT-001/` |
| 证据采集窗口 | 2026-12-26 01:51:46 – 02:14:00（UTC+8）；**cutoff = 2026-12-26 02:14 +08:00** |
| 调查会话 | session `38461992454509314` / agent `m_0cwrsaftDnJ`（豆包，只读取证） |
| 任务书给定基线 | `refs/heads/main` = `e5c46de77e8b5d121790d1b9c49f9a15d457348b`（2026-12-25 23:49:51 +08:00） |

> **重要前提：仓库在调查期间仍在被其他会话持续写入。** 01:51:46 开始取证时 `main` 已是 `3470727c…`；
> 02:10:24 又前进到 `ae7369dc…`；02:06:16 新增分支 `work/launcher-v2-round2`（refs 49→50）；
> 02:13:51 时工作树又出现新的脏项（3 M + 2 个未跟踪目录，voice-013 导入中）。
> 本报告所有「当前」值均以 **cutoff 02:14** 的采集为准；此后如继续使用，必须先重新 `git rev-parse HEAD`。

---

## 一、六项最终判定（必须分别给出）

| # | 判定项 | 判定 | 一句话依据 |
|---|---|---|---|
| 1 | **Git 引用完整性** | **PASS**（对象/引用存储完整；附带「引用已漂移」说明） | 49→50 条 refs 全部可解析；`git fsck --connectivity-only` 退出码 0（仅 3 dangling commit + 1 dangling blob，无损坏）；历史未被改写：`e5c46de` 仍是 `main` 的祖先，`main` 只做 fast-forward。**但相对任务书基线，有 3 处引用移动 + 1 处新增分支**（见 §三），属基线漂移，不是引用损坏。 |
| 2 | **main 基线完整性** | **FAIL** | 任务书给定 `main = e5c46de…` 已不是 `main`。cutoff 时 `main = ae7369dc…`（`e5c46de → 3470727c → ae7369dc`，2 次 fast-forward，无历史改写）。`e5c46de` 对象仍完整存在。 |
| 3 | **工作树完整性** | **FAIL** | 01:40:54–01:45:15 工作树脏（2 修改 + 9 未跟踪）；01:50:58 被外部提交 `3470727c` 全部收编；02:00–02:10 又出现二轮写入并提交为 `ae7369dc`；02:13:51 又出现第三轮脏项。工作树在整个窗口内都不是稳定、可复现的基线。 |
| 4 | **操作来源** | **CONFIRMED** | 01:28–02:10 的 ref / 提交 / 工作树写入均可在会话 `38461952001249538`（agent `m_0cwrstbouGA`）的 trajectory 中找到**逐条命令 + 输出**；02:06:16 的 `work/launcher-v2-round2` 来自会话 `38461970002679042`（`git worktree add -b …`）。作者名/时间戳未被用作归因依据。 |
| 5 | **是否存在无法解释的写入** | **UNKNOWN**（偏「未发现有无法追溯的写」，但不能宣布安全） | 所有可核实的 ref / 提交 / 工作树写入都能追溯到上述两个会话。但仍有 4 项未解观测：两枚来源不明的 `.git/index.lock`（00:48:00 早于本调查，来源不明；01:35:05 不能排除是本调查早期未加 `GIT_OPTIONAL_LOCKS=0` 的只读 `status` 瞬时副作用，见 `EXECUTION_RECORD.md` §4）；E0 01:40:48 快照读到 `HEAD=7a9fc0da` + 45 项 status（与 reflog 不吻合）；E0 记录的 `.gitignore` 处于 modified（与仓库证据不符）。在未解项关闭前，不能给「NO（没有无法解释的写入）」。 |
| 6 | **是否适合继续工程开发** | **NO** | 冻结门禁未解除（P0-01/P0-02 FAIL/OPEN、PR#1 HOLD、PR#2/#3 禁止合并、G0 FAIL、P6 暂停、E1–E7 未授权）；且基线仍在被并发会话推进。只适合「只读审查 / 只读复核」。 |

> 本调查**不构成任何工程实施授权**，也**不评价**任何执行者是否获得授权、**不归责**任何执行者（授权归属由用户判定）。

---

## 二、任务书陈述 vs. 仓库现场核实（核心差异）

| 任务书陈述（01:40 快照口径） | 现场核实（cutoff 02:14） | 证据 |
|---|---|---|
| `main = e5c46de77e8b5d121790d1b9c49f9a15d457348b` | ❌ 已前移 2 个提交：01:50:58 → `3470727cfa5b691976ef459749c27adf5e878dee`；02:10:24 → `ae7369dcd34f1050005a3ea52f39023722464806` | `raw/07`、`raw/14` |
| `work/core-v0.2 = 7a9fc0da37c87c5b62fc5a8733ef47cd5dc671cf` | ✅ 仍为 `7a9fc0da…`（tip；不是 `main` 的祖先；merge-base = `e5c46de`；`main…work/core-v0.2` = 2 / 6） | `raw/03`、`raw/14` |
| 01:40:48 HEAD 曾指向 `7a9fc0da` | ⚠️ reflog 无此记录：01:39:33 已 checkout 回 `main`，01:39:33–01:50:58 无 HEAD 移动。最合理解释是 E0 快照脚本**跨 checkout 过渡的非原子（torn）读取**，属未解观测（U-03） | `raw/02`、`raw/13` |
| 工作树 2 个修改：`.gitignore`、`legacy/IMPORT_MANIFEST.json` | ⚠️ 部分不符：`.gitignore` 在 01:39:33 checkout 时已被写回 `e5c46de` 版本（blob `4dd6263`、mtime 01:39:33.109824、54 B），01:40:54 起**不是** modified。高置信推断：真正的 2 个 M 是 `legacy/IMPORT_MANIFEST.json`（01:29:01）与 `legacy/IMPORT_MANIFEST.tsv`（01:39:37）——直到 01:50:58 前二者都与 HEAD 不同（U-04） | `raw/07`、`WORKTREE_CHANGE_INVENTORY.csv` |
| 9 个未跟踪条目 | ✅ 已逐条复核：9 个目录共 **1,243 个文件 / 14,480,722 B**，逐文件 SHA-256 见 `UNTRACKED_FILE_SHA256.csv`；全部在 `3470727c` 中以 A 状态入库 | `UNTRACKED_FILE_SHA256.csv` |
| `work/source-unification` | ⚠️ 任务书未提。实际：01:52:23 被 `git branch -f` 从 `e5c46de` 前移到 `3470727c`；02:10:24 再前移到 `ae7369dc`（reflog 记为 `branch: Reset to main`） | `raw/02`、`raw/14` |
| refs 总数 49 | 02:06:16 起 **50**：新增 `refs/heads/work/launcher-v2-round2 = 3470727c`（另一个会话用 `git worktree add -b …` 创建，并生成第二工作树 `../MG4X-Cockpit-v2-round2`） | `raw/14`、`raw/12` |

---

## 三、事件时间线（事实，UTC+8）

| 时间 | 事件 | 证据 |
|---|---|---|
| 01:28:30–01:29:01 | 会话 38461952001249538 把 9 个目录（docs/plans、NavVoice 007/008/009、P0 修复交付、RC1↔009 diff）导入正式仓库；重写 `legacy/IMPORT_MANIFEST.json`（92→100 快照） | `raw/12`（L340–L352） |
| 01:31:13 | 该会话删除一枚 **00:48:00.335** 的 0 字节陈旧 `.git/index.lock`（来源未知，U-01） | `raw/12`（L357–L358） |
| 01:33:06 | `git checkout -b work/core-v0.2 main`（新分支） | `raw/02` 第 28 行 |
| 01:33:13–14 | 连续 5 次 `cherry-pick`：`1262663`→`7591418`→`419a641`→`2a80ad4`→`c80149b` | `raw/02` 第 29–33 行 |
| 01:33:16 | `git checkout main`（回到 main，HEAD=e5c46de） | `raw/02` 第 34 行 |
| 01:35:05.926 | 出现另一枚 `.git/index.lock`（0 B），导致写者会话第一次 `git checkout work/core-v0.2` 失败；约 20–30 s 后消失。来源未知（U-02） | `raw/12`（L381–L386） |
| 01:37:23 | `git checkout work/core-v0.2` 成功 | `raw/02` 第 35 行 |
| 01:37:35 | 提交 **`7a9fc0da37c87c5b62fc5a8733ef47cd5dc671cf`**（3 文件 +24/−6：`.gitignore` 加 `/build-v02/` `/logs/`；`run_v02_tests.sh`、`p0_readonly_scan.py` 布局适配） | `raw/02` 第 36 行、`raw/03`、`raw/06` |
| 01:39:33 | `git checkout main`；`.gitignore` 被写回 main 版本；随后 `rm -rf build-v02 logs` | `raw/02` 第 37 行、`raw/12`（L391–L392） |
| 01:39:37 | 写者重生成 `legacy/IMPORT_MANIFEST.tsv`（→ 与 HEAD 不同，成为 2 M 之一） | `raw/07` mtime |
| 01:40:48 | E0 快照：HEAD 读到 `7a9fc0da`、status 45 项（torn read，U-03） | `raw/13` |
| 01:40:54 / 01:45:15 | E0 复核：branch=main、HEAD=`e5c46de`、49 refs、2 M + 9 untracked | `raw/13` |
| 01:45:15–01:45:54 | 写者改 `README.md`、`docs/CODE_INDEX.md`、`docs/SOURCE_CONSOLIDATION_REPORT.md`、`legacy/README.md`，新建 `docs/CURRENT_CODE_SUMMARY_AND_PLAN.md`（01:45:54 status：6 M + 10 ??） | `raw/12`（L403–L428） |
| 01:50:58 | `git add -A` + commit **`3470727c…`**（1250 files / +258,682 −36：1244 新增 + 6 修改；`main` 前移） | `raw/02` 第 38 行、`raw/05` |
| 01:52:23 | `git branch -f work/source-unification main`（e5c46de → 3470727c） | `raw/14`、`raw/12`（L433–L434） |
| 01:59–02:10 | **第二轮写入**（用户消息「继续」后）：导入 rc1-remediation-010、voice-012、Launcher V2 规划、全项目总览；改 8 个文件；`work/launcher-v2-round2` 被另一会话于 02:06:16 创建 | `raw/08`、`raw/11`、`raw/12` |
| 02:10:24 | commit **`ae7369dcd34f1050005a3ea52f39023722464806`**（599 files / +119,605 −24：591 新增 + 8 修改）；`main` 与 `work/source-unification` 同步前移 | `raw/14` |
| 02:13:51 | 第三轮写入开始（`legacy/IMPORT_MANIFEST.json`/`.tsv`/`legacy/README.md` 修改 + 2 个未跟踪目录 `…/branches/voice-013-copilot-integration/`、`…/deliverables/voice-copilot-integration-013/`），**未提交** | `raw/14` |
| **02:17:54**（post-cutoff，`raw/16`） | 写者会话把第三轮收编为**第 4 个提交 `074f58e047bf6a78107ae27e39a9352bf2206147`**（parent `ae7369dc`，tree `41f1cd58…`，`326 files changed, +49,616 / −24`，106 快照），`main` 与 `work/source-unification` 移到 `074f58e0`；02:21:35 观测 `git status --porcelain` = 0 行（干净）、refs 50、两棵 worktree（main `074f58e` / `MG4X-Cockpit-v2-round2` `3470727`） | `raw/15`、`raw/16` |

> **Post-cutoff 追加（不影响六项判定）**：主证据 cutoff 为 02:14；其后 `raw/15`（写者轨迹尾部 L467–L484）与 `raw/16`（02:17:54–02:21:35 只读状态）显示写者继续导入了 voice-013 并在 02:17:54 产生第 4 个提交 `074f58e0…`。因此「cutoff 时 main = `ae7369dc…`」现在应读作「**交付时 main = `074f58e0…`**（且仍可能继续变化）」。六项判定不变：引用完整性 PASS、main 基线 FAIL（漂移扩大为 3 个提交）、工作树完整性 FAIL（02:21 的干净只是第 4 次 `add -A` 的结果）、来源 CONFIRMED、无法解释的写入 UNKNOWN、继续工程开发 NO。 |

---

## 四、9 个未跟踪条目（01:40:54–01:45:15 现场）逐条汇总

| ID | 相对路径 | 文件数 | 字节 | 聚合 SHA-256（清单法） | 现归属 |
|---|---|---:|---:|---|---|
| UT-01 | `docs/plans/` | 80 | 1,023,193 | `2b8323d7…f02f5d060` | `3470727c`（A） |
| UT-02 | `legacy/MG4X-AppBridge-CrashSentinel/p0-remediation-doubao-01/` | 48 | 277,030 | `7b1c9dcf…6a90612aa` | `3470727c`（A） |
| UT-03 | `legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-007/` | 269 | 2,356,056 | `5c322e92…f2cb0418` | `3470727c`（A） |
| UT-04 | `legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-008/` | 270 | 2,387,433 | `a599f0c5…105d69e2` | `3470727c`（A） |
| UT-05 | `legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-009/` | 271 | 2,419,020 | `ba98629c…b41d8773` | `3470727c`（A） |
| UT-06 | `legacy/MG4X-NavVoice-Lab/deliverables/rc1-remediation-007/` | 58 | 355,812 | `e8e456cc…c3f9f0f605` | `3470727c`（A） |
| UT-07 | `legacy/MG4X-NavVoice-Lab/deliverables/rc1-remediation-008/` | 81 | 1,477,840 | `d85a0289…a5e79` | `3470727c`（A） |
| UT-08 | `legacy/MG4X-NavVoice-Lab/deliverables/rc1-remediation-009/` | 163 | 3,527,298 | `86cfdd06…6068f04` | `3470727c`（A） |
| UT-09 | `legacy/MG4X-NavVoice-Lab/deliverables/rc1-vs-009-code-diff/` | 3 | 657,040 | `372cb7a5…5227ead` | `3470727c`（A） |
| **合计** | | **1,243** | **14,480,722** | 逐文件 SHA-256 见 `UNTRACKED_FILE_SHA256.csv`（1,243 行） | |

- 聚合 SHA-256 定义：对该条目下所有文件按相对路径排序后，逐行 `"<sha256>␠␠<相对路径>\n"` 串联再取 SHA-256。
- `3470727c` 的第 1,244 个新增文件是 `docs/CURRENT_CODE_SUMMARY_AND_PLAN.md`（01:44–01:45 才出现，不属于 01:40:54 的 9 个未跟踪条目）。
- 1,243 个文件中：1,242 个的 3470727c blob sha256 与 02:06 工作树内容一致；唯一不一致的是 `docs/plans/README.md`（02:04:56 被第二轮写入修改，`worktree_sha256_match=NO`）。

---

## 五、交付物索引（全部位于本证据目录）

| 文件 | 内容 |
|---|---|
| `INCIDENT_EXECUTIVE_SUMMARY.md` | 本文件：六项判定 + 事实对比 + 时间线 |
| `GIT_REF_AND_REFLOG_EVIDENCE.md` | 50 条 refs、reflog 原文、引用移动表、`fsck` 结果 |
| `COMMIT_7A9FC0DA_FORENSIC_REPORT.md` | `7a9fc0da` 对象元数据、父链、祖先关系、变更清单、与写者会话对应 |
| `WORKTREE_CHANGE_INVENTORY.csv` | 17 行：2 个修改文件（含 `.gitignore` 争议项）+ 4 个后窗修改 + 1 个新文件 + 9 个未跟踪条目，含 blob/gc 前后、diff 行数、mtime、入库与后续漂移状态 |
| `UNTRACKED_FILE_SHA256.csv` | 1,243 行逐文件：entry_id、相对路径、mode、类型、大小、SHA-256、git blob OID、工作树比对、mtime |
| `EXECUTION_SOURCE_TRACE.md` | 写者会话轨迹（命令+输出+行号）与对照会话；CONFIRMED / 推测 / UNKNOWN 分级；不归责声明 |
| `MAIN_BASELINE_INTEGRITY_REPORT.md` | `e5c46de → 3470727c → ae7369dc` 祖先核验、引用变化、基线可用性结论 |
| `UNKNOWN_AND_UNRESOLVED_ITEMS.md` | U-01 … U-10 未解项、影响与关闭条件 |
| `SHA256SUMS.txt` | 本目录全部交付物 + `raw/` 证据的 SHA-256（`sha256sum -c` 可验） |
| `EXECUTION_RECORD.md` | 本调查执行记录（只读命令、时间、只读保证、调查者自身行为声明） |
| `README.md` | 目录说明与复核方法 |
| `raw/` | 15 个原始采集文件（`00`–`14` + `12_writer_session_evidence.md` 等） |
| `MG4X-REPO-INTEGRITY-INCIDENT-001_evidence.zip` | 上述全部文件的压缩包 |

---

## 六、结论边界与冻结条件（重申）

1. 本调查**仅只读取证**：未执行 reset / clean / checkout / stash / cherry-pick / rebase / merge / commit / push / fetch / pull；未改 refs、reflog、index（除 git 只读命令可能带来的 stat 缓存副作用，见 `EXECUTION_RECORD.md` §4 声明）、工作树；未清对象；未读取或输出任何签名密钥内容；所有输出写在仓库外。
2. 本调查**不构成工程实施授权**，**不代替 DSH 的七份独立审查交付物**（仍须单独完成）。
3. 冻结条件维持不变：**P0-01：FAIL / OPEN；P0-02：FAIL / OPEN；PR #1：HOLD；PR #2/#3：禁止合并；G0：FAIL；P6：暂停；E1–E7：未授权**。WorkBuddy 继续暂停正式代码修改。
4. **不得**以当前工作树作为审查基线；如需只读审查，请固定完整 commit SHA 的对象身份（`e5c46de…` 为任务书基线；`ae7369dc…` 为 cutoff 时的 main）。两者都完整存在于仓库中，`e5c46de` 未被改写。
5. 仓库仍在并发写入（02:13:51 又出现新脏项）。**任何后续动作前，先重新核对 `git rev-parse main` 与 `git status`**（建议 `GIT_OPTIONAL_LOCKS=0`）。
6. 调查**到此停止**，等待用户审核。

---

*生成时间：2026-12-26 02:1x（UTC+8）；cutoff 02:14；证据目录见上表。*
