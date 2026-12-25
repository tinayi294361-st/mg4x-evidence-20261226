# DSH 独立审查交接材料（E0-02）

- 文档编号：`MG4X-E0-02-DSH-HANDOFF`
- 日期：2026-12-26（UTC+8）
- 交接方：豆包（唯一工程执行/证据制备 AI）
- 接收方：DSH（独立只读审查）
- 控制方：用户（授权）、ChatGPT（技术决策/最终验收）、Muse（总控/汇总）
- 当前状态：**WAITING_FOR_DSH_DELIVERABLES（BLOCKED）**；DSH 七份独立审查交付物尚未在会话中出现
- 证据等级：`GOVERNANCE`（本文件为交接说明，不是独立审查结论，也不预判 DSH 结果）

## 1. 交接目的与边界

**目的：** 将 E0-01 执行版基线、既有研究/V0.2 交付、P0-01/P0-02 证据台账、PR 准入矩阵与门禁台账交给 DSH，供其独立只读审查；DSH 的结论由 DSH 自行出具并登记到 `DSH_DELIVERABLE_REGISTER.csv`。

**严格边界：**

1. **不代签、不预判：** 本文件及豆包所有自检/台账均不构成 DSH 结论；在 DSH 七份交付物到齐并完成审查前，P0-01、P0-02 保持 OPEN，PR #1 保持 HOLD，PR #2/#3 禁止合并，P6 暂停，E1–E7 不得启动。
2. **DSH 只读：** DSH 审查不修改代码、不改正式仓库、不提交/推送/合并/建 tag/发布、不操作签名凭据、不读取/输出真实密钥内容、不清理 Git 历史、不安装车机。
3. **不预设交付物文件名：** 七份交付物的实际文件名、格式、作者与结论以 DSH 实际提交为准；登记表仅预留 `DSH-01..DSH-07` 空行，`filename/sha256/conclusion` 均留空待填。
4. **证据分级：** 所有结论必须区分 `PASS` / `FAIL` / `BLOCKED` / `NOT_TESTED` / `UNKNOWN` 并注明证据等级（见第 6 节）。

## 2. 输入材料索引（全部只读）

### 2.1 研究基线（已完成，不再重做；22 份正文 + SHA）

- 目录：`MG4X-MASTER-RESEARCH-001/`，共 23 个文件（22 份研究正文，含 `MG4X_OPEN_SOURCE_CATALOG.csv`；另有 `SHA256SUMS.txt`）。
- E0 复核：`sha256sum -c SHA256SUMS.txt` → **22/22 OK**，0 失败；研究成熟度 TRL 2–3；研究完成 ≠ 工程准入。
- 重点输入：`MG4X_MASTER_PROJECT_OVERVIEW.md`、`MG4X_SECURITY_RISK_REGISTER.md`、`MG4X_BLOCKER_LIST.md`、`MG4X_DECISION_LOG.md`（ADR 001–024）、`MG4X_NEXT_EXECUTION_TASKS.md`、`MG4X_MASTER_ROADMAP.md`、`MG4X_HISTORICAL_ASSET_INVENTORY.md`。

### 2.2 V0.2 既有交付（原型/自检，非独立审查）

- 目录：`MG4X-MASTER-ENGINEERING-002/`（63 项既有交付；`manifests/SHA256SUMS.txt` 64 项，E0 实际复验 `sha256sum -c` → 64/64 OK、0 失败；`manifests/SHA256SUMS.verify.txt` 为既有 64 行校验结果日志，不是可直接 `-c` 的清单）。
- 已有测试/构建证据（均为 JVM/构建级）：V0.2 原型 JVM **23/23**（Core 9、AI/Voice 9、Data 3、Launcher/DP13 2）；既有活跃工程 JVM **29/29**；既有 Android debug 构建成功生成 3 个 APK。**不等于 Android 集成、真机/车机/实车验证或独立审查。**
- 独立副本：`MG4X-MASTER-ENGINEERING-002/workspace/repo`，分支 `work/core-v0.2`，E0 起始 HEAD `dcd7d61840556015fdcc20d4a21a8821645d5d24`，工作树干净；E0 未修改代码。

### 2.3 E0-01 执行版任务包（现行工程任务基线）

- `next/ENGINEERING_002_EXECUTABLE_TASK.md`（`MG4X-ENG002-EXEC-A`）：三层基线、原任务书逐节对齐、角色/准入定义（DoA）、E0–E7 任务与验收、增补规则。
- `next/RESEARCH_TO_ENGINEERING_TRACEABILITY.csv`（22 行，研究正文→工程任务追溯）。
- `next/PHASE_GATE_TASK_MATRIX.csv`（25 个任务：E0 6、E1 3、E2 3、E3 3、E4 3、E5 3、E6 3、E7 1）。
- `next/README.md`、`next/SHA256SUMS.txt`（4 个旧文件哈希可复验）。

### 2.4 E0-02~E0-06 本轮新增交付（均已列于 `next/E0/SHA256SUMS.txt`）

| 文件 | 对应任务 | 用途 |
|---|---|---|
| `DSH_INDEPENDENT_REVIEW_HANDOFF.md` | E0-02 | 本交接说明 |
| `DSH_DELIVERABLE_REGISTER.csv` | E0-02 | DSH 七份交付物接收登记表（当前 7 行 `WAITING_FOR_DELIVERY`，空白待填） |
| `P0_01_ENTRY_BYPASS_EVIDENCE_LEDGER.md` / `.csv` | E0-03 | P0-01 全入口与旁路证据台账（47 行：原 38 + 新增 9） |
| `P0_02_GIT_SIGNING_ASSET_LEDGER.md` / `.csv` | E0-04 | P0-02 历史 Git 对象及签名资产证据台账（19 行，仅元数据，未读内容） |
| `PR_ADMISSION_MATRIX.md` / `.csv` | E0-05 | PR #1/#2/#3 准入矩阵（22 条判据，全部 HOLD） |
| `GATE_LEDGER.md` / `GATE_BLOCKER_MATRIX.csv` / `UNVERIFIED_CAPABILITIES.csv` | E0-06 | 工程阶段门禁、未验证能力与阻塞项台账 |
| `E0_EVIDENCE_SNAPSHOT.json` | E0-03/04 | 本轮只读扫描与 Git 元数据快照（含正式仓库外部并发异常记录） |
| `EXECUTION_RECORD.md` / `DELIVERY_MANIFEST.csv` / `README.md` / `SHA256SUMS.txt` | 交付与校验 | 执行记录、清单、总说明与 SHA-256 |

## 3. DSH 七份交付物接收登记规则

1. 每收到一份 DSH 交付物，由豆包（或 Muse 指定人员）在 `DSH_DELIVERABLE_REGISTER.csv` 追加/更新一行：`filename`、`sha256`（对原文件计算）、`received_at`、`scope_summary`、`independent_conclusion`、`evidence_level`、`covers_p0_01`/`covers_p0_02`、`pr_refs`、`residual_risk_or_conditions`、`reviewer_notes`。
2. **不得替 DSH 填写结论、不得推断结论、不得改文件名使其看起来符合预期；** 空白列保持空白。
3. 对每份原文件做只读完整性校验（SHA-256）；若为 PDF/二进制，不因工具限制擅自改写原文件。哈希不一致或缺失时标 `BLOCKED` 并记录原因。
4. 七份到齐后，Muse/用户确认登记完整性；缺一份即保持 `WAITING_FOR_DELIVERABLES`（BLOCKED），不得启动 G0 放行。
5. 登记表位置：`next/E0/DSH_DELIVERABLE_REGISTER.csv`（当前 7 行占位均 `WAITING_FOR_DELIVERY`）。

## 4. 请 DSH 独立审查的六个核心问题（不预判结论）

| 编号 | 审查问题 | 当前豆包侧证据（非结论） | 当前状态标签 | 证据等级 |
|---|---|---|---|---|
| Q1 | PR #1 是否真正具备合并条件？ | PR 矩阵：DSH 交付未到、PR diff/CI 本地不可得、合并后复验未设计/未执行 | **BLOCKED / UNKNOWN**；当前 HOLD | GOVERNANCE |
| Q2 | PR #2 是否彻底消除安全绕过？ | P0-01 台账 47 行全部 FAIL：CrashSentinel 5 个直调点、stage4/5 4 个入口调用点、public Coordinator/LaunchEngine 旁路、V1 导出等；P0-01 OPEN | **FAIL / OPEN** | STATIC_READ_ONLY |
| Q3 | PR #3 是否存在未清除的历史密钥风险？ | commit `91dbd411...` 经 legacy ref 可达，含 `signing/appbridge-release.p12` blob `3507a4f7...`（2702 bytes）；`fafbad82`/`40b2ddd` 本地缺失、remote=0；差异来源 UNKNOWN；内容未读 | **FAIL / BLOCKED / UNKNOWN；OPEN** | GIT_METADATA_READ_ONLY |
| Q4 | P0 是否全部关闭？ | P0-01 OPEN（FAIL）；P0-02 OPEN（FAIL）；DSH 独立复核未完成 | **FAIL**（两项均未关闭） | STATIC_READ_ONLY |
| Q5 | 是否可以恢复 P6 核心链路验证？ | 用户指令：旧 P6 暂停；E6 新 P6 未开始；G0 未满足 | **BLOCKED**（禁止恢复） | GOVERNANCE |
| Q6 | 是否可进入 E1–E7 / 工程阶段放行？ | 执行版 DoA 未满足；DSH 七份未到；用户仅授权 E0-02..06 只读文档 | **BLOCKED**（不授权） | GOVERNANCE |

**请 DSH 独立核验的具体事项：**

- **P0-01：** 逐行核对 `P0_01_ENTRY_BYPASS_EVIDENCE_LEDGER.csv` 的 `path:line` 与源码；确认 3 个快照全部导出组件、`handleInternal`、公开 `LaunchCoordinator.submit`、public `LaunchEngine.launch`、`KnownTargets.launch`、`ShortcutPublisher` 路径、deep link/extra 入口是否穷尽；评价原 38 行遗漏 9 个调用点是否属实；确认 V2 `SecureBridgeActivity` 静态检查链是否被其他旁路抵消；给出对 P0-01 的独立 PASS/FAIL/补证清单（不得只审 V2）。
- **P0-02：** 只读复核本地 commit/ref/blob 元数据（不要读取 blob 内容），确认 legacy ref 可达性与 main 树无 `.p12` 扩展名事实；核验 `fafbad82`/`40b2ddd` 本地缺失与 remote=0；对差异来源、密钥真实性/用途/外泄风险给出独立判断或补证清单；确认 E0 未覆盖/未清理历史；对 APK-Injector `_secrets.json`/`_recovery.json` 4 个敏感命名对象给出分类要求；确认任何“删除历史/覆盖文件消差”方案不得采用，须另立授权并保证据。
- **PR #1/#2/#3：** 核对 `PR_ADMISSION_MATRIX.csv` 每行判据与结论；特别核对 PR #1 合并后 CI/安全基线复验要求是否充分；PR #2 是否保留并通过 `verify_project.mjs`（本地仅确认三快照存在该脚本，未运行）；PR #3 历史密钥处置是否闭合。
- **基线完整性异常：** 正式仓库在 E0 观测窗口出现了非本 E0 的并发写入（见第 7 节）；请核验 `P0_02_GIT_SIGNING_ASSET_LEDGER.md` 第 5 节记录，并给出审查应固定哪个不可变快照/是否影响 P0-02 证据真实性。

## 5. 证据复核方式（供 DSH 参考，只用只读命令）

- 研究哈希：`cd MG4X-MASTER-RESEARCH-001 && sha256sum -c SHA256SUMS.txt`（预期 22/22 OK）。
- V0.2 哈希：`cd MG4X-MASTER-ENGINEERING-002 && sha256sum -c manifests/SHA256SUMS.txt`（E0 复验 64/64 OK；`SHA256SUMS.verify.txt` 为既有结果日志；E0 未改动旧交付）。
- E0 哈希：`cd MG4X-MASTER-ENGINEERING-002/next/E0 && sha256sum -c SHA256SUMS.txt`（应 100% OK，清单不覆盖自身）。
- P0-01 扫描（在独立副本只读）：复核 `legacy/MG4X-AppBridge/stage5`、`stage4`、`CrashSentinel/feature-mg4x-crash-sentinel-v1` 的 production `app/src/main` 与 `AndroidManifest.xml`；对照 CSV 的 47 行。
- P0-02 元数据（只读）：`git -C <official-repo> show-ref`、`git cat-file -t/-s 91dbd411...`、`git cat-file -t/-s 3507a4f7...`、`git for-each-ref --contains 91dbd411...`、`git log --raw --no-abbrev -- signing/appbridge-release.p12`；**禁止 `git show`/`cat-file -p` 读取 blob 内容**。
- 不要执行 `git status` 之外的写操作；不要 checkout/clean/reset 正式仓库；以 `refs/heads/main=e5c46de77...` 的 commit 对象而非当前脏工作树作为审查基线。

## 6. 结论标签与证据分级约定

**结论标签（必须区分）：**

- `PASS`：在注明证据等级与范围内满足要求；不得跨范围外推。
- `FAIL`：证据显示要求不满足或存在阻断缺陷。
- `BLOCKED`：依赖外部输入/授权/独立审查/设备/远端证据，当前不能推进；须写阻塞原因与解除条件。
- `NOT_TESTED`：未执行所需测试/运行，不得默认通过。
- `UNKNOWN`：证据不足或环境不可核验，不得编造事实或原因。

**证据等级：** `GOVERNANCE`（治理/授权/政策）→ `STATIC_READ_ONLY`（源码/Manifest 只读静态）→ `GIT_METADATA_READ_ONLY`（Git 对象/引用元数据，未读内容）→ `JVM`（JVM 测试）→ `BUILD`（编译/打包）→ `EMULATOR`（模拟器）→ `DEVICE`（真机）→ `VEHICLE`（实车/车机）→ `INDEPENDENT_REVIEW`（DSH 独立审查结论）。低等级证据不能冒充高等级。

## 7. 基线异常（必须让 DSH 知悉）

E0 只读期间（非本 E0 写入）发现正式仓库 `MG4X-PHASE22/repo/MG4X-Cockpit` 出现外部并发操作：reflog 显示 01:33:06–01:39:33 在 `refs/heads/work/core-v0.2` 上 checkout/cherry-pick 5 个提交并 commit `7a9fc0da...`；01:40:48 快照瞬间 HEAD 为 `7a9fc0da...` 且有 45 项 status；01:40:54 复核当前分支回到 `main`（HEAD=`e5c46de77...`），但工作树含 2 个修改（`.gitignore`、`legacy/IMPORT_MANIFEST.json`）+ 9 个未跟踪目录。`refs/heads/main` 仍 `e5c46de77...`，legacy ref 仍 `91dbd411...`。详见 `P0_02_GIT_SIGNING_ASSET_LEDGER.md` 第 5 节与 `EXECUTION_RECORD.md`。

**处置：** 本 E0 不清理、不回退、不切换、不归因；请用户/Muse/DSH 查明并决定后续快照；P0 审查基于 commit 对象固定基线，当前脏工作树不得作为唯一依据。

## 8. 交接后状态

| 项目 | 状态 |
|---|---|
| DSH 七份交付物 | **WAITING_FOR_DELIVERY**（未到；登记表空白） |
| P0-01 | **OPEN / FAIL**（DSH 独立复核 BLOCKED） |
| P0-02 | **OPEN / FAIL**（远端证据 BLOCKED；差异来源 UNKNOWN） |
| PR #1 | **HOLD**（独立审查未到） |
| PR #2 / #3 | **禁止合并** |
| 旧 P6 核心链路验证 | **暂停**（不可恢复） |
| E1–E7 | **NOT_AUTHORIZED / BLOCKED**（不得启动） |
| WorkBuddy | 继续暂停正式代码修改 |
| 正式仓库代码 | E0 未修改；但观测到外部并发写入异常（待查） |

> 本文件不是独立审查结论，不批准任何 PR、不解除任何冻结、不授权 E1–E7；在 DSH 七份交付物到齐并由 DSH 出具独立结论前，保持等待。