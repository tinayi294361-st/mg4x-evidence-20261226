# MG4X 证据档案（2026-12-26）

本仓库是 **MG4X 全项目总览**（2026-12-26 01:40 UTC+8 快照）与最高优先级只读调查 **MG4X-REPO-INTEGRITY-INCIDENT-001** 交付物的公开只读归档，供 ChatGPT / Muse 等外部审查方直接用浏览器打开读取原文。**全部原始证据文件均已在本仓库内**（含 17 / 17 个 raw 原始文件和 5 个大体积文件），不需要登录，也不依赖外部链接。

- 被调查仓库：`MG4X-Cockpit`（本地仓库，无 remote）
- 证据 cutoff：**2026-12-26 02:14:00 +08:00**；post-cutoff 追加观测：**2026-12-26 02:17:54–02:21:35 +08:00**
- 调查性质：**只读取证**；本归档不构成任何工程实施授权
- 调查执行：豆包（会话 `38461992454509314` / agent `m_0cwrsaftDnJ`）

---

## 一、六项最终判定

| 判定项 | 结果 | 依据摘要 |
|---|---|---|
| Git 引用完整性 | **PASS** | 50 条 refs 全部可解析；`git fsck --connectivity-only` 退出码 0；无历史改写（`e5c46de` 仍是 `main` 祖先，全程 fast-forward）；但有 4 个引用漂移/新增 |
| main 基线完整性 | **FAIL** | 任务书给定 `main=e5c46de77e8b5d121790d1b9c49f9a15d457348b` 已不是 main：`e5c46de → 3470727c（01:50:58）→ ae7369dc（02:10:24）→ 074f58e0（02:17:54，post-cutoff）` |
| 工作树完整性 | **FAIL** | 01:40:54–01:45:15 为 2 个修改 + 9 个未跟踪（1,243 文件 / 14,480,722 B）；之后二轮 8 M + 6 ??、三轮 3 M + 2 ??；每次变干净都是被 `git add -A` 收编的结果 |
| 操作来源 | **CONFIRMED** | 全部可核对写入可追到会话 `38461952001249538`（agent `m_0cwrstbouGA`）的逐条命令+输出（trajectory L353–L484）；`work/launcher-v2-round2` 来自会话 `38461970002679042` 的 `git worktree add`。未用作者名/时间戳归因 |
| 是否存在无法解释的写入 | **UNKNOWN** | U-01（00:48 index.lock 来源不明，早于本调查）；U-02（01:35:05.926 index.lock 不能排除是本调查早期只读 `git status` 瞬时副作用）；U-03/U-04/U-05（E0 01:40:48 快照与 reflog 不一致、`.gitignore` 记载与仓库证据不符）未关闭；按“证据不足不得宣布安全”给 UNKNOWN |
| 是否适合继续工程开发 | **NO** | 冻结门禁 + 基线漂移 + 持续并发写入；只适合只读审查，必须以完整 SHA 锚定（`e5c46de…` / `3470727c…` / `ae7369dc…` / `074f58e0…`），**不得用脏工作树代替** |

**关键更正（相对任务书 01:40 口径）**

- `7a9fc0da37c87c5b62fc5a8733ef47cd5dc671cf` 不在 main 中（cutoff 时 `main...work/core-v0.2` 左右计数 `2 6`），它和 5 个 cherry-pick 提交留在 `work/core-v0.2`。
- 01:40:54–01:45:15 的“2 个修改”很可能不是 `.gitignore`：`.gitignore` 在 01:39:33 已随 checkout 写回 main 版（blob `4dd6263`，54 B），两个 M 实为 `legacy/IMPORT_MANIFEST.json` 与 `legacy/IMPORT_MANIFEST.tsv`。
- E0 01:40:48 的 `HEAD=7a9fc0da` 属跨 checkout 的 torn read 推断（列为 UNKNOWN）。

---

## 二、目录与文件（点击即读）

### 总览（导航基线）

| 文件 | 说明 |
|---|---|
| [总览正文](OVERVIEW/MG4X_全项目总览_20261226.md) | MG4X 510 全项目总览：16 个项目条目、92 源码快照、状态与门禁、文件地图、阅读入口、给 Muse / GPT |

### 完整索引

| 文件 | 说明 |
|---|---|
| [MANIFEST.md](MANIFEST.md) | 全文件清单：GitHub 路径、本地字节数、本地 SHA-256、关键 Git 对象身份（含 LARGE 与 raw 全部文件） |
| [raw/README.md](raw/README.md) | 17 / 17 个 raw 原始证据的路径、大小、SHA-256 与入库状态 |

### MG4X-REPO-INTEGRITY-INCIDENT-001 规定交付物（9 份）

| # | 文件 | 内容 |
|---|---|---|
| 1 | [INCIDENT_EXECUTIVE_SUMMARY.md](DELIVERABLES/01_INCIDENT_EXECUTIVE_SUMMARY.md) | 执行摘要：六项判定、任务书陈述 vs 现场、时间线、9 个未跟踪条目汇总 |
| 2 | [GIT_REF_AND_REFLOG_EVIDENCE.md](DELIVERABLES/02_GIT_REF_AND_REFLOG_EVIDENCE.md) | 50 条 refs 全表、引用漂移表、`.git/logs/HEAD` 原文、fsck |
| 3 | [COMMIT_7A9FC0DA_FORENSIC_REPORT.md](DELIVERABLES/03_COMMIT_7A9FC0DA_FORENSIC_REPORT.md) | `7a9fc0da…` 对象元数据、父链（5 个 cherry-pick）、祖先关系、变更清单、会话对账 |
| 4 | [WORKTREE_CHANGE_INVENTORY.csv](DELIVERABLES/04_WORKTREE_CHANGE_INVENTORY.csv) | 17 行工作树变更清单（WT-01…08 + UT-01…09） |
| 5 | [UNTRACKED_FILE_SHA256.csv（说明页）](DELIVERABLES/05_UNTRACKED_FILE_SHA256_说明.md) | 说明页；1,243 行完整 CSV 见 [LARGE/UNTRACKED_FILE_SHA256.csv](LARGE/UNTRACKED_FILE_SHA256.csv) |
| 6 | [EXECUTION_SOURCE_TRACE.md](DELIVERABLES/06_EXECUTION_SOURCE_TRACE.md) | 变更来源追踪：写者会话命令—输出逐条、CONFIRMED / 推测 / UNKNOWN、不归责声明 |
| 7 | [MAIN_BASELINE_INTEGRITY_REPORT.md](DELIVERABLES/07_MAIN_BASELINE_INTEGRITY_REPORT.md) | main 基线完整性：提交链、祖先核验、引用变化、基线可用性结论 |
| 8 | [UNKNOWN_AND_UNRESOLVED_ITEMS.md](DELIVERABLES/08_UNKNOWN_AND_UNRESOLVED_ITEMS.md) | U-01…U-10 未解项：已知证据、影响、关闭条件 |
| 9 | [SHA256SUMS.txt](DELIVERABLES/09_SHA256SUMS.txt) | 证据目录 27 个原始文件的 SHA-256 清单 |

### 辅助记录

| 文件 | 说明 |
|---|---|
| [README.md（证据目录）](DELIVERABLES/10_README_evidence_dir.md) | 证据目录说明、目录结构、复核方法 |
| [EXECUTION_RECORD.md](DELIVERABLES/11_EXECUTION_RECORD.md) | 调查执行记录（含 01:35 `index.lock` 可能自身来源的自我披露） |

### 原始报告与完整交付包（独立复核入口，逐字节原文）

> 完整目录索引见 [REFERENCES/README.md](REFERENCES/README.md)：P0-REVIEW-05 全部 21 个文件、RC1-REMEDIATION-010 全部 32 个文件、RC1-REMEDIATION-005…009 的 65 份报告。

| 文件 | 说明 |
|---|---|
| [P0_REVIEW_05_FINAL_REPORT.md](REFERENCES/P0_REVIEW_05_FINAL_REPORT.md) | `MG4X-APPBRIDGE-P0-REVIEW-05` 最终报告原文：目标 `review-04/integrated @ 25f47b31bd9fa8ae21a36cae78883f4e7b2b09e9`；A PASS / B PASS / C PASS（含追溯限制）/ D PASS（仅静态）/ E BLOCKED / F FAIL（PR#3 与 main 仍跟踪 `signing/appbridge-release.p12`）/ G PASS（可进 ChatGPT 二轮审查，不等于 P0 关闭）。SHA-256 `a249529256011c528dd752d23ee59db83f284776a8baacdd0d0bfd7eb9039c23` |
| [RC1_REMEDIATION_010_FINAL_REPORT.md](REFERENCES/RC1_REMEDIATION_010_FINAL_REPORT.md) | `MG4X-RC1-REMEDIATION-010` 总报告原文：基准 RC1 `v2.0.0-rc1 @ c591455aeb0f6362a4360c93101017e9e83bb735`；状态 AUTH-PREP COMPLETE / STOPPED；总评 D；51/51 SIMULATED；未改现场、不能批准 RC4 / ARM64 / 8155P。SHA-256 `878e2ea1f5278d5441dcbad0a5ace179c7a51c09c3989b12cb936285abe0233c` |

> 两份报告均为原文件逐字节副本（匿名下载后 SHA-256 与本地原件一致），未作任何删改。它们是被审查的原始交付物，正文结论仍待 ChatGPT / Muse 独立复核，本仓库不替其背书。

### raw 原始证据（17 / 17 已入库）

`raw/` 下 17 个只读采集文件已全部逐字节入库（Git blob SHA 与本地 `git hash-object` 一致）：`00`–`16`（git refs 全表、`.git/logs/HEAD` 原文、`7a9fc0da` 与 `3470727c` 取证、工作树状态、wave-1/wave-2 复核、E0 摘录、02:13/02:17 状态、写者会话证据）。完整清单见 [raw/README.md](raw/README.md)。

### LARGE 大体积文件（全部已入库）

| 文件 | 说明 |
|---|---|
| [UNTRACKED_FILE_SHA256.csv](LARGE/UNTRACKED_FILE_SHA256.csv) | 1,243 行逐文件 SHA-256 全量清单（419,310 B） |
| [MG4X-REPO-INTEGRITY-INCIDENT-001_evidence.zip](LARGE/MG4X-REPO-INTEGRITY-INCIDENT-001_evidence.zip) | 完整证据包 ZIP（含 raw/00–16 + SHA256SUMS，239,147 B） |
| [MG4X_统一证据全文_20261226.md](LARGE/MG4X_统一证据全文_20261226.md) | 合并全文 Markdown（873,701 B） |
| [MG4X_统一证据总览_20261226.html](LARGE/MG4X_统一证据总览_20261226.html) | 统一证据门户单页 HTML（1,439,819 B） |
| [MG4X_全项目总览_20261226.html](LARGE/MG4X_全项目总览_20261226.html) | 全项目总览 HTML（74,442 B） |

> 校验说明：5 个 `LARGE/` 文件由 GitHub Actions 下载、经 `sha256sum -c` 校验后提交，GitHub blob SHA 与本地 `git hash-object` 一致。**字节级完整性校验以 `MANIFEST.md` 所列本地 SHA-256 及完整证据包内的原文件与 `SHA256SUMS.txt` 为准**（`sha256sum -c SHA256SUMS.txt`）。

---

## 三、关键时间线（UTC+8，均出自 `.git/logs/HEAD` 与写者轨迹）

| 时间 | 事件 |
|---|---|
| 01:28:30–01:29:01 | 写者把 9 个目录拷入正式仓库；重写 `legacy/IMPORT_MANIFEST.json` |
| 01:31:13 | 写者删除 00:48:00.335 的陈旧 0 字节 `.git/index.lock`（来源不明，U-01） |
| 01:33:06–01:33:16 | `git checkout -b work/core-v0.2 main` → 5×cherry-pick（1262663→7591418→419a641→2a80ad4→c80149b）→ checkout main |
| 01:35:05.926 | 出现第二枚 `.git/index.lock`（写者遇锁失败；写者仅等待其消失，未删；U-02） |
| 01:37:23 → 01:37:35 | checkout `work/core-v0.2` → commit `7a9fc0da37c87c5b62fc5a8733ef47cd5dc671cf`（3 文件 +24/−6） |
| 01:39:33 → 01:39:37 | checkout main；`.gitignore` 还原；重生成 `legacy/IMPORT_MANIFEST.tsv` |
| 01:45:54 前 | 写 4 篇文档 + 新建 `docs/CURRENT_CODE_SUMMARY_AND_PLAN.md`（6 M + 10 ??） |
| 01:50:58 | commit `3470727cfa5b691976ef459749c27adf5e878dee`（1250 files，+258,682/−36）；01:52:23 `work/source-unification` 前移 |
| 01:59–02:10 | 第二轮：导入 010 / voice-012 / Launcher V2 / 总览 |
| 02:06:16 | 另一会话 `git worktree add -b work/launcher-v2-round2 ../MG4X-Cockpit-v2-round2 3470727` |
| 02:10:24 | commit `ae7369dcd34f1050005a3ea52f39023722464806`（599 files，+119,605/−24）；`work/source-unification` 再前移 |
| **02:14:00** | **本调查主证据 cutoff** |
| **02:17:54** | **post-cutoff：写者落盘第 4 个提交 `074f58e047bf6a78107ae27e39a9352bf2206147`（326 files，+49,616/−24，106 快照）；`main` 与 `work/source-unification` 指向它；02:21:35 观测 status 0 行、refs 50** |

---

## 四、冻结条件（原文，未改动）

- 本调查**不构成任何工程实施授权**。
- **P0-01：FAIL / OPEN；P0-02：FAIL / OPEN；PR #1：HOLD；PR #2/#3：禁止合并；G0：FAIL；P6：暂停；E1–E7：未授权**。
- **DSH 七份独立审查交付物仍须单独完成**，本调查不能代替。
- 调查已停止，等待用户审核。引用任何“当前 HEAD”前，请先 `GIT_OPTIONAL_LOCKS=0 git -C <repo> rev-parse main` 重新核对。
