# E0-02 ~ E0-06 执行记录

- 记录编号：`MG4X-E0-EXEC-20261226`
- 授权依据：用户 2026-12-26 消息——“正式批准执行 MG4X-MASTER-ENGINEERING-002《执行版 A》。本次仅授权 E0-02 至 E0-06 的只读文档与证据准备工作。”
- 执行者：豆包
- 执行窗口（UTC+8）：约 2026-12-26 01:27 开始（首个命令时间戳 01:27:09），01:45 完成最终只读复核（后续以本目录 SHA-256 生成时间为准）
- 执行模式：只读扫描 + 文档/证据整理 + 哈希校验；全部写操作仅落在 `MG4X-MASTER-ENGINEERING-002/next/E0/`

## 1. 授权范围与禁止事项核对

| 授权/禁止项 | 执行情况 | 结论 |
|---|---|---|
| 仅执行 E0-02..E0-06 的只读文档与证据准备 | 完成 E0-02 交接与登记模板、E0-03 P0-01 台账、E0-04 P0-02 台账、E0-05 PR 准入矩阵、E0-06 门禁/阻塞/未验证能力台账；未进入 E1–E7 | PASS |
| 不重复研究、不修改代码 | 未重跑总体研究；未编辑任何 `.kt/.java/.xml/.gradle/.aidl` 或仓库内文件 | PASS |
| 不修改正式仓库 | 对正式仓库仅执行只读 git 命令；未 commit/checkout/cherry-pick/reset/clean/推送；**但观测到外部并发写入（非本执行）并如实记录，见第 5 节** | PASS（本执行未写）/ FAIL（外部异常） |
| 不修改 main | 未执行任何更新 main 引用的命令；`refs/heads/main` 两次只读核验均为 `e5c46de77e8b5d121790d1b9c49f9a15d457348b` | PASS（本执行） |
| 不提交、不推送、不合并 | 未在正式/独立副本执行 commit/push/merge；独立副本仍 `dcd7d618...` 干净 | PASS |
| 不创建 Tag/Release | 未创建 | PASS |
| 不操作签名凭据、不读密钥内容 | 仅 `cat-file -t/-s`、`ls-tree`、`log --raw` 路径元数据；未读取/打印 `signing/appbridge-release.p12`、`_secrets.json`、`_recovery.json` 的 blob 内容；未执行任何签名/轮换/吊销命令 | PASS |
| 不清理 Git 历史 | 未 filter-repo/force-push/覆盖文件/删除对象 | PASS |
| 不实车安装 | 未连接/安装任何设备/车机；未运行 APK | PASS |
| E1–E7 不得启动 | 未启动任何 E1–E7 任务；未形成任何新补丁或测试代码 | PASS |
| 保持冻结：P0-01/P0-02 OPEN、PR #1 HOLD、PR #2/#3 禁合并、P6 暂停 | 交付物中全部维持；未申请 G0 放行；未代签 DSH 结论 | PASS |

## 2. 输入基线核验（只读）

| 输入项 | 核验结果 | 结论 | 证据等级 |
|---|---|---|---|
| `MG4X-MASTER-RESEARCH-001/` 研究正文+SHA 文件 | 23 个文件（22 正文含 1 CSV + `SHA256SUMS.txt`）；`sha256sum -c` **22/22 OK** | PASS | STATIC_READ_ONLY |
| `MG4X-MASTER-ENGINEERING-002/manifests/SHA256SUMS.txt` | `sha256sum -c` **64/64 OK**、0 失败（`SHA256SUMS.verify.txt` 为既有 64 行 OK 结果日志，非可 `-c` 清单） | PASS | STATIC_READ_ONLY |
| `next/SHA256SUMS.txt`（执行版 A 旧 4 文件） | **4/4 OK**；E0 未修改这 4 个文件 | PASS | STATIC_READ_ONLY |
| 独立副本 `workspace/repo` | 分支 `work/core-v0.2`，HEAD `dcd7d61840556015fdcc20d4a21a8821645d5d24`，dirty=0（01:27 与 01:45 两次一致） | PASS | GIT_METADATA_READ_ONLY |
| 正式仓库 `refs/heads/main` | `e5c46de77e8b5d121790d1b9c49f9a15d457348b`（01:27–01:29 初始读取、01:40:54、01:45:15 三次一致） | PASS（引用未变） | GIT_METADATA_READ_ONLY |
| 正式仓库 legacy ref | `refs/legacy-mg4x-appbridge-crashsentinel/feature/mg4x-crash-sentinel-v1` = `91dbd41118e54dc0c3fb706395622184e315c915`（始终未变） | PASS（引用可读） | GIT_METADATA_READ_ONLY |
| 正式仓库工作树 | 上一轮授权前基线核验曾记录 dirty=0；本轮 E0 首次读取（约 01:27–01:29）已见 dirty=9；随后观测到外部并发改动、01:40:48 HEAD 瞬态 `7a9fc0da...`（`work/core-v0.2`）且 status 45 项、01:40:54 回到 `main` HEAD `e5c46de...` 且有 2 M + 9 untracked；01:45:15 分支 `main`、HEAD `e5c46de...` | **FAIL（外部异常）** | GIT_METADATA_READ_ONLY |

## 3. 完成的工作（对应 E0-02..E0-06）

### 3.1 E0-02 DSH 独立审查交接材料

- 生成 `DSH_INDEPENDENT_REVIEW_HANDOFF.md`：交接范围、角色边界、输入材料索引、DSH 六项核心审查问题与当前豆包侧证据、只读复核命令、结论/证据分级约定、基线异常告知。
- 生成 `DSH_DELIVERABLE_REGISTER.csv`：**7 行空白占位** `DSH-01..DSH-07`，均为 `WAITING_FOR_DELIVERY`；未预设文件名、未填 SHA、未填结论，未代签。
- 复核了研究 `MG4X_NEXT_EXECUTION_TASKS.md` 的六项审查问题、DSH 交付边界、`MG4X_BLOCKER_LIST.md` BLK-01..25、`MG4X_DECISION_LOG.md`、`MG4X_MASTER_ROADMAP.md`，用于门禁与交接口径对齐。

### 3.2 E0-03 P0-01 全部 OPEN_APP 入口与旁路证据台账

- 保留既有 `docs/P0_01_OPEN_APP_COVERAGE.csv` 全部 38 行，新增 9 行只读发现（`P0-01-039`..`047`），合计 **47 行**，写入 `P0_01_ENTRY_BYPASS_EVIDENCE_LEDGER.csv`，并生成 `P0_01_ENTRY_BYPASS_EVIDENCE_LEDGER.md`。
- 快照分布：stage5 17、stage4 17、CrashSentinel-v1 13；所有 47 行 `conclusion=FAIL`、`p0_01_gate=OPEN`、`evidence_level=STATIC_READ_ONLY`。
- 新增 9 行的实证来源（均已逐行核对源码行号）：
  - CrashSentinel-v1：`BridgeLaunchActivity.kt:27`、`SecureBridgeActivity.kt:41`、`MainActivity.kt:177`、`SettingsActivity.kt:80`（均直调 `LaunchCoordinator.submit`）；`KnownTargets.kt:73`（直调 `LaunchEngine(context).launch`）——该快照无 `BridgePipeline`/`handleInternal`/`handleV1`/`handleV2` 调用，`TaskEngine` 未接入这些 OPEN_APP 路径。
  - stage5/stage4：`BridgeLaunchActivity.kt:28` 调 `handleV1`；`SecureBridgeActivity.kt:35` 调 `handleV2`（补齐导出组件→处理链连接证据）。
- 同时核对 3 个快照 `AndroidManifest.xml` 全部组件导出属性；核对活跃目录 `core/adapters/bridges/chains/aidl/android` 的 OPEN_APP 命中为 0；核对 design-skeleton 仅为无 Manifest/Activity 的 Java 骨架（无运行时入口，限静态 PASS）。
- 结论：**P0-01 = FAIL / OPEN**；DSH 独立复核 BLOCKED（等待交付物）；动态运行测试 NOT_TESTED；其他未检查副本 UNKNOWN。PR #2 继续禁止合并。

### 3.3 E0-04 P0-02 历史 Git 对象及签名资产证据台账

- 生成 `P0_02_GIT_SIGNING_ASSET_LEDGER.csv`（19 行）与 `P0_02_GIT_SIGNING_ASSET_LEDGER.md`。
- 只读核验事实：
  - 本地 legacy commit `91dbd41118e54dc0c3fb706395622184e315c915`（size 962；parent `c837813d...`；author_date 2026-12-25T21:51:37+08:00）仍由唯一 legacy ref 引用；无 branch 包含。
  - 其树内 `signing/appbridge-release.p12` 对应 blob `3507a4f72f5decbc835d0aef20e1619e3dc83149`（size 2702，mode 100644）；`git log --all --raw --no-abbrev -- signing/appbridge-release.p12` 只显示该 commit 为新增（A）；无删除记录。
  - 当前 `main` HEAD 树 `.p12/.pfx/.jks/.keystore` 扩展名计数 = 0。
  - `git remote` 数 = 0；`fafbad82`、`40b2ddd` 本地 `cat-file -t` 均 `Not a valid object name` → 远端证据 **BLOCKED**；差异来源 `UNKNOWN_NOT_VERIFIABLE_IN_THIS_ENVIRONMENT`。
  - 额外敏感命名路径（仅元数据，未读内容，结论 UNKNOWN）：APK-Injector legacy 的 android/win `certs/keys/_secrets.json`（blob `b0e7d3f...` 1274 B、`1acc5ed...` 1307 B）与 `_recovery.json`（`5f27411...` 5539 B、`033b7af...` 5682 B），均在当前 main legacy 树中。
- 结论：**P0-02 = FAIL / OPEN**；未覆盖、未重写、未清理、未读取密钥内容；PR #3 继续禁止合并。

### 3.4 E0-05 PR #1/#2/#3 准入矩阵

- 生成 `PR_ADMISSION_MATRIX.csv`（22 条判据）与 `PR_ADMISSION_MATRIX.md`。
- 结论：**PR #1 等待独立审查（BLOCKED/HOLD，不批准合并）**；**PR #2 P0-01 未关闭（FAIL/HOLD，禁止合并）**；**PR #3 P0-02/历史密钥风险未解决（FAIL/HOLD，禁止合并）**。
- 明确合并后复验要求：任何 PR 合并后须在同一合并 commit 重新执行 CI/单测/`verify_project.mjs`/secret scan/Manifest 导出组件检查/P0 入口回归/依赖许可与构建产物 SHA 复验；当前为 `NOT_TESTED`，独立审查 PASS 不等于持续有效。
- 本地无 remote，未联网访问 GitHub PR 页面；PR diff/评审/CI 现状明确标 `UNKNOWN`/`NOT_TESTED`，未编造。

### 3.5 E0-06 工程阶段门禁、未验证能力与阻塞项

- 生成 `GATE_BLOCKER_MATRIX.csv`（8 个阶段门禁 + BLK-01..25 共 33 行）、`UNVERIFIED_CAPABILITIES.csv`（19 项）与 `GATE_LEDGER.md`。
- 门禁状态：G0 **FAIL（未满足）**；G1–G6 **BLOCKED**；E1–E7 全部未授权；旧 P6 暂停、新 P6（E6）未开始。
- 未验证能力涵盖 Core Android/AIDL/跨进程、A–F 进程级、Copilot SIGSEGV、真实麦克风/AudioFocus、豆包 API、导航/媒体/车辆真实数据、Launcher/DP13、iOS、无 ADB 演练、8155P 性能、长稳、P0 运行态验证、P0-02 远端证据、DSH 审查等 19 项。
- BLK-01..25 主结论分布：BLOCKED 17、FAIL 4、NOT_TESTED 2、UNKNOWN 2（详见 CSV）。

### 3.6 快照与一致性工具

- 生成 `E0_EVIDENCE_SNAPSHOT.json`：记录 3 快照扫描统计（stage5/stage4 各 48 个源文件；CrashSentinel 55 个）、活跃源码命中 0、Git 元数据、缺失对象、`secret_content_read_or_printed=false`。
- 生成 `DELIVERY_MANIFEST.csv`、`README.md`、`SHA256SUMS.txt`；所有新增文档哈希见 `SHA256SUMS.txt`（不含清单自身）。

## 4. 本轮交付物清单

| # | 文件（相对 `next/E0/`） | 类型 | 对应任务 | 结论/状态 |
|---|---|---|---|---|
| 1 | `README.md` | 说明 | E0 总说明 | 已生成 |
| 2 | `DSH_INDEPENDENT_REVIEW_HANDOFF.md` | 交接文档 | E0-02 | 已生成；状态 WAITING/BLOCKED |
| 3 | `DSH_DELIVERABLE_REGISTER.csv` | 登记模板 | E0-02 | 7 行空白，WAITING_FOR_DELIVERY |
| 4 | `P0_01_ENTRY_BYPASS_EVIDENCE_LEDGER.md` | 证据台账说明 | E0-03 | 已生成；P0-01 FAIL/OPEN |
| 5 | `P0_01_ENTRY_BYPASS_EVIDENCE_LEDGER.csv` | 证据台账 | E0-03 | 47 行，全部 FAIL |
| 6 | `P0_02_GIT_SIGNING_ASSET_LEDGER.md` | 证据台账说明 | E0-04 | 已生成；P0-02 FAIL/OPEN |
| 7 | `P0_02_GIT_SIGNING_ASSET_LEDGER.csv` | 证据台账 | E0-04 | 19 行 |
| 8 | `PR_ADMISSION_MATRIX.md` | 准入矩阵说明 | E0-05 | 三 PR 全部 HOLD |
| 9 | `PR_ADMISSION_MATRIX.csv` | 准入矩阵 | E0-05 | 22 条判据 |
| 10 | `GATE_LEDGER.md` | 门禁台账 | E0-06 | G0 FAIL；G1–G6 BLOCKED |
| 11 | `GATE_BLOCKER_MATRIX.csv` | 门禁/阻塞矩阵 | E0-06 | 33 行（8 阶段+25 BLK） |
| 12 | `UNVERIFIED_CAPABILITIES.csv` | 未验证能力 | E0-06 | 19 项 |
| 13 | `E0_EVIDENCE_SNAPSHOT.json` | 机器快照 | E0-03/04 | 只读扫描与 Git 元数据 |
| 14 | `EXECUTION_RECORD.md` | 执行记录 | 交付要求 | 本文件 |
| 15 | `DELIVERY_MANIFEST.csv` | 文件清单 | 交付要求 | 全部新增文件与 SHA |
| 16 | `SHA256SUMS.txt` | 哈希清单 | 交付要求 | 覆盖除自身外全部新增文件 |

（准确文件数与哈希以 `SHA256SUMS.txt` / `DELIVERY_MANIFEST.csv` 最终生成结果为准。）

## 5. 观测到的外部并发异常（非本 E0 执行）

- **E0 授权前（上一轮基线核验）:** 工作树为干净（dirty=0）；**本轮 E0 首次读取（约 01:27–01:29）:** 已观测到 dirty=9（修改/未跟踪），早于 01:33 的 reflog 记录。
- **01:28:31–01:29:01:** 未跟踪目录出现：`docs/plans/`、`legacy/MG4X-AppBridge-CrashSentinel/p0-remediation-doubao-01/`、`legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-007/008/009/`、对应 `deliverables/` 三个目录与 `rc1-vs-009-code-diff/`；`legacy/IMPORT_MANIFEST.json`、`.gitignore` 被修改（mtime 01:29:01）。
- **01:33:06–01:39:33:** 外部 git 操作（reflog）：checkout 至 `work/core-v0.2`；cherry-pick `1262663`、`7591418`、`419a641`、`2a80ad4`、`c80149b`；01:37:35 commit `7a9fc0da37c87c5b62fc5a8733ef47cd5dc671cf`（`chore(engineering): adapt V0.2 test runner and P0 read-only scanner to unified repo layout`）；随后切回 `main`。
- **01:40:48:** 本 E0 快照瞬间读到 HEAD=`7a9fc0da...`、status 45 项（含 staged `engineering/**`）——系外部进程当时检出 `work/core-v0.2` 的状态，**不是 `main` 被移动**。
- **01:40:54 / 01:45:15:** 复核 `refs/heads/main=e5c46de77...` 未变、legacy ref `91dbd411...` 未变、当前分支 `main`、HEAD=`e5c46de77...`；工作树有 2 个修改（`.gitignore`、`legacy/IMPORT_MANIFEST.json`）+ 9 个未跟踪条目；`refs/heads/work/core-v0.2=7a9fc0da...` 为外部新分支；refs 总数 49。
- **结论/要求：** 本 E0 未执行上述写入，也不清理/回退/归因。该外部并发变更判定为 **FAIL（基线完整性/冻结执行偏差）**，已写入 P0-02 台账（P0-02-18/19）与 DSH 交接。请用户/Muse/DSH 查明来源；后续审查固定 `refs/heads/main=e5c46de...` 的不可变 Git 对象，并在干净只读 clone 中复核；不要以当前脏工作树为唯一依据。

## 6. 未完成项与阻塞原因

| 未完成项 | 状态 | 阻塞原因/解除条件 |
|---|---|---|
| DSH 七份独立审查交付物接收登记 | **BLOCKED / WAITING_FOR_DELIVERY** | DSH 交付物尚未在会话中出现；登记表 7 行为空白占位。到齐后逐份 SHA-256 登记并由 DSH 自行写结论；豆包不代签、不预判。 |
| P0-01 独立关闭 | **BLOCKED（P0-01 FAIL/OPEN）** | 静态 47 行全为 FAIL；需要 E1 授权修复、动态回归、DSH 独立审查 PASS；当前不授权改代码。 |
| P0-02 远端证据与差异来源 | **BLOCKED / UNKNOWN** | 无 remote；`fafbad82`/`40b2ddd` 本地不存在；需仓库所有者提供远端只读证据或书面确认不可得；密钥处置需所有者+安全批准。 |
| PR #1/#2/#3 审查所需 PR diff/CI 数据 | **UNKNOWN / NOT_TESTED** | 本地无 remote、未访问 GitHub；需用户/授权方提供 PR 只读导出或 CI 日志；所有 PR 保持 HOLD。 |
| 正式仓库外部并发写入来源 | **未查明（异常已记录）** | 非本 E0 执行；需用户/Muse/DSH 调查；本 E0 禁止清理/回退。 |
| E1–E7 / G0 放行 | **未启动** | 未获授权；DoA 未满足；用户明确要求 E1–E7 不得启动。 |

## 7. 最终合规声明

本 E0 只生成了 `next/E0/` 下的只读文档/台账/快照与哈希清单；没有修改任何仓库源码、没有在正式/独立仓库执行提交/推送/合并/tag/release、没有读取或输出任何密钥/敏感文件内容、没有清理 Git 历史、没有安装任何 APK/车机应用。P0-01、P0-02 保持 OPEN；PR #1 保持 HOLD；PR #2/#3 禁止合并；旧 P6 暂停；E1–E7 未启动。本记录不构成独立审查或工程放行。