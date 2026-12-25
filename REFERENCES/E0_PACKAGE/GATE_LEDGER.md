# 工程阶段门禁、未验证能力与阻塞项台账（E0-06）

- 文档编号：`MG4X-E0-06-GATE-LEDGER`
- 日期：2026-12-26（UTC+8）
- 执行角色：豆包（只读整理）
- 证据等级：`GOVERNANCE + STATIC_READ_ONLY`（引用研究 ADR/路线图、V0.2 交付、E0 台账；无新实测）
- 配套明细：`GATE_BLOCKER_MATRIX.csv`（8 个阶段门禁 + BLK-01..25 = 33 行）、`UNVERIFIED_CAPABILITIES.csv`（19 项）

## 1. 当前总体状态

| 项目 | 状态 | 结论标签 | 证据等级 |
|---|---|---|---|
| 执行版 `MG4X-ENGINEERING-002` 执行版 A | 已由用户正式批准；仅授权 E0-02..E0-06 只读文档/证据准备 | PASS（授权范围） | GOVERNANCE |
| E0-01 | 已交付；三轮基线/追溯/门禁矩阵存在 | PASS（交付） | STATIC_READ_ONLY |
| E0-02 DSH 交接与登记 | 交接材料已备；DSH 七份交付物未到，登记表 7 行空白待填 | **BLOCKED** | GOVERNANCE |
| E0-03 P0-01 台账 | 47 行（原 38 + 新增 9），全部 FAIL；P0-01 **OPEN** | **FAIL** | STATIC_READ_ONLY |
| E0-04 P0-02 台账 | 19 行；本地历史 p12 对象可达、远端缺失；P0-02 **OPEN** | **FAIL / BLOCKED / UNKNOWN** | GIT_METADATA_READ_ONLY |
| E0-05 PR 准入矩阵 | 22 条判据；三个 PR 全部 HOLD；不批准任何合并 | **FAIL / HOLD** | GOVERNANCE |
| E0-06 门禁台账 | 本文件 + CSV 已交付；G0 未满足 | **FAIL（G0未满足）** | GOVERNANCE |
| P0-01 | OPEN | **FAIL** | STATIC_READ_ONLY |
| P0-02 | OPEN | **FAIL** | GIT_METADATA_READ_ONLY |
| PR #1 | 等待独立审查；禁止合并 | **BLOCKED / HOLD** | GOVERNANCE |
| PR #2 | P0-01 未关闭；禁止合并 | **FAIL / HOLD** | GOVERNANCE |
| PR #3 | P0-02/历史密钥风险未解决；禁止合并 | **FAIL / HOLD** | GOVERNANCE |
| 旧 P6 核心链路验证 | 暂停（不可恢复） | **BLOCKED** | GOVERNANCE |
| 新 P6（执行版 E6） | 未开始、未授权 | **BLOCKED** | GOVERNANCE |
| WorkBuddy | 继续暂停正式代码修改 | PASS（冻结保持） | GOVERNANCE |
| E1–E7 | 全部未授权、不得启动 | **BLOCKED** | GOVERNANCE |

## 2. 工程阶段门禁（G0–G6）与状态

| Gate | 进入阶段 | 研究路线要求的通过条件 | 当前结论 | 证据等级 | 未满足原因 |
|---|---|---|---|---|---|
| **G0** | E1（原 P1）及任何代码改动 | DSH 独立审查交付到齐；P0-01/P0-02 关闭；PR 处理符合规则；用户/ChatGPT 批准编码 | **FAIL（未满足）** | GOVERNANCE | DSH 七份未到（BLOCKED）；P0-01 FAIL/OPEN；P0-02 FAIL/OPEN；PR #1 HOLD、PR #2/#3 禁止合并；用户仅授权 E0 只读 |
| **G1** | E2（原 P1/P2） | Core Android 化与跨进程基础 PASS；无高危未关闭安全项 | **BLOCKED** | GOVERNANCE | E1 未开始；无 Android 11 arm64 设备/KVM（BLK-09） |
| **G2** | E3（原 P3） | A–F 链路进程级 PASS；Copilot 崩溃专项有 arm64 结论 | **BLOCKED** | GOVERNANCE | E2 未完成；Copilot SIGSEGV BLOCKED（BLK-07）；无 arm64 真机 |
| **G3** | E4（原 P4） | Voice/Copilot 统一基本链路 PASS；AudioFocus 策略验证 | **BLOCKED** | GOVERNANCE | E3 未完成；无真实麦克风/音频策略证据（BLK-15/23） |
| **G4** | E5（原 P5） | 真实导航/媒体/车辆只读有授权来源或明确范围；无模拟冒充 | **BLOCKED** | GOVERNANCE | 导航 Key/spec/Link3.12 缺失（BLK-11/24）；媒体通知使用权未授（BLK-12）；车辆只读授权无（BLK-13） |
| **G5** | E6（新 P6，8155P 性能/稳定性） | 桌面/仪表/手机端安全整合；授权车机测试批准 | **BLOCKED** | GOVERNANCE | E2–E4 未完成；无 macOS/Xcode（BLK-10）；R-01 未关（BLK-17）；无授权车机（BLK-08/20） |
| **G6** | E7（原 P7，发布准备） | 性能/长期稳定性达标；许可/隐私/安全/发布审批 | **BLOCKED** | GOVERNANCE | E1–E6 均未完成；无正式签名/发布授权；无 SBOM/合规审批 |

**硬规则：** G0 未满足前，不进入 E1–E7；G1–G6 逐级依赖不可跳过；旧“P6 核心链路验证”暂停与新 P6/E6 未开始是两件事，互不解除。

## 3. E0–E7 任务阶段状态

| 阶段 | 当前状态标签 | 说明 |
|---|---|---|
| E0 | **部分交付 + BLOCKED** | E0-01/03/04/05/06 文档已交付并哈希；E0-02 等待 DSH 七份交付物；E0 不关闭任何 P0。 |
| E1 | **FAIL / NOT_AUTHORIZED** | 需 G0 放行；P0-01/P0-02 未关闭；不改正式仓库，不合并。 |
| E2 | **BLOCKED / NOT_AUTHORIZED** | 需 E1+G1；无 Android 11 arm64 设备/KVM。 |
| E3 | **BLOCKED / NOT_AUTHORIZED** | 需 E2+G2；Copilot SIGSEGV BLOCKED；无 arm64 真机/麦克风授权。 |
| E4 | **BLOCKED / NOT_AUTHORIZED** | 需 E3+G3；无高德/媒体/车辆授权与真实数据来源。 |
| E5 | **BLOCKED / NOT_AUTHORIZED** | 需 E2–E4+G4；无 macOS/Xcode；R-01 未关；不假设 OEM 权限。 |
| E6 | **BLOCKED / NOT_STARTED** | 新 P6；需 G5+授权车机；旧 P6 暂停；不安装未批准包。 |
| E7 | **BLOCKED / NOT_STARTED** | 需 G6+发布/签名/合规授权；不发布、不操作真实密钥。 |

阶段任务明细（25 个任务）见 `next/PHASE_GATE_TASK_MATRIX.csv`；本表不改变其 `NOT_AUTHORIZED`/`BLOCKED` 状态。

## 4. 关键阻塞项摘要（完整 BLK-01..25 见 CSV）

| 类别 | 阻塞项 | 当前结论 | 对当前阶段的影响 |
|---|---|---|---|
| 独立审查 | BLK-01 DSH 七份交付未到；BLK-25 冻结授权 | **BLOCKED** | E0-02 登记等待；G0 不可放行；WorkBuddy 继续暂停 |
| P0/PR | BLK-02 P0-01 OPEN；BLK-03 P0-02 OPEN；BLK-04 PR #1；BLK-05 PR #2；BLK-06 PR #3 | **FAIL / HOLD** | 任何 PR 不合并；不推送、不发布 |
| 崩溃/运行 | BLK-07 Copilot SIGSEGV；BLK-09 无 Android 设备/KVM；BLK-17 AppBridge/配对安全 | **BLOCKED** | E2/E3 不可进入；不编造根因 |
| 环境/授权 | BLK-08 实车；BLK-10 iOS；BLK-11 导航；BLK-12 媒体；BLK-13 车辆；BLK-14 原厂仪表；BLK-15 音频；BLK-20 8155P 探测；BLK-24 Link3.12 | **BLOCKED** | E4/E5/E6 不可进入；无真实数据保持 UNKNOWN/UNSUP |
| 历史/治理 | BLK-16 缺失历史资产；BLK-18 密钥/签名/发布（**UNKNOWN/OPEN**）；BLK-19 包名冲突；BLK-22 豆包 API（**UNKNOWN**） | **BLOCKED / UNKNOWN** | P0-02 风险未处置；豆包 API 不默认可用 |
| 测试体系 | BLK-21 无 Android Instrumentation/真机/性能/长稳；BLK-23 后台麦克风未测 | **NOT_TESTED** | 所有工程能力未验证；不得用 JVM 冒充 |

**关键计数（BLK-01..25 主结论标签，按 CSV 统计）：** BLOCKED 17 项（BLK-01、04、07–17、19、20、24、25）、FAIL 4 项（BLK-02、03、05、06）、NOT_TESTED 2 项（BLK-21、23）、UNKNOWN 2 项（BLK-18、22）；其中 BLK-04/25 同时为 HOLD、BLK-18 同时为 OPEN，完整状态列见 CSV。

## 5. 未验证能力摘要（完整 19 项见 `UNVERIFIED_CAPABILITIES.csv`）

所有以下能力均**不能**以 V0.2 的 23/23 JVM 或既有构建成功作为已通过证据：

| 能力域 | 代表性未验证项 | 结论 | 证据等级 |
|---|---|---|---|
| Core | Android 化、AIDL 编译、11 方法跨进程、Binder 权限/死亡恢复、A–F 进程级链路 | **NOT_TESTED** | NONE（仅 JVM 原型） |
| Copilot | arm64 SIGSEGV 复现/根因/修复 | **BLOCKED** | EMULATOR_FAIL（API30 x86_64）/无 arm64 |
| 语音/AI | 真实麦克风/FGS、ASR/TTS、AudioFocus/OEM 抢占、豆包 API 六项事实 | **NOT_TESTED / UNKNOWN** | JVM 原型 / 无官方资料 |
| 真实数据 | 导航 Key/spec/Link3.12、MediaSession/通知使用权、车辆 7 字段只读 | **BLOCKED** | NONE |
| 桌面/手机 | Launcher 默认 HOME/OEM 回退、DP13 真实地图/原厂仪表、iOS 编译/XCTest、无 ADB 安装演练 | **NOT_TESTED / BLOCKED** | JVM 原型 / 无设备/无 Xcode |
| 性能/稳定 | 8155P `device_profile`、启动/帧率/内存/CPU、soak/恢复 | **NOT_TESTED** | NONE |
| 安全/独立 | P0-01 动态绕过测试、P0-02 远端对象核验、DSH 七份独立审查 | **NOT_TESTED / BLOCKED** | STATIC_READ_ONLY / GOVERNANCE |

## 6. 基线异常与门禁影响

E0 观测窗口内正式仓库 `MG4X-PHASE22/repo/MG4X-Cockpit` 出现非本 E0 的外部并发写入：`refs/heads/work/core-v0.2` 在 01:33–01:39 被 checkout/cherry-pick/commit 至 `7a9fc0da...`；01:40:48 快照瞬间 HEAD 曾为 `7a9fc0da...`、status 45 项；01:40:54 当前分支回到 `main`、HEAD=`e5c46de77...`，但工作树有 2 个修改（`.gitignore`、`legacy/IMPORT_MANIFEST.json`）+ 9 个未跟踪目录。`refs/heads/main` 与 legacy ref `91dbd411...` 未变（见 `P0_02_GIT_SIGNING_ASSET_LEDGER.md` 第 5 节、`E0_EVIDENCE_SNAPSHOT.json`）。

**对门禁的影响：** 属于 **FAIL（冻结执行偏差/基线完整性问题）**，不改变 P0 结论但增加了证据固定要求：后续审查必须指定不可变 commit（建议 `refs/heads/main=e5c46de77...` 的 Git 对象，而非当前脏工作树），在干净只读 clone 中复核；外部改动来源由用户/Muse/DSH 调查，E0 不清理、不回退、不归因。

## 7. 放行规则与下一步

1. **保持等待：** DSH 七份独立审查交付物未到，不代签、不预判、不申请 G0 放行。
2. **保持冻结：** P0-01、P0-02 继续 OPEN；PR #1 继续 HOLD；PR #2/#3 禁止合并；旧 P6 继续暂停；E1–E7 不得启动；WorkBuddy 暂停正式代码修改。
3. **用户侧需处理：** 提供/令 DSH 提交七份交付物；对正式仓库外部并发写入查明来源并指定唯一审查快照；如需要，另行授权 P0-02 远端只读证据提供方式。
4. **解除条件（G0）：** 见 `next/ENGINEERING_002_EXECUTABLE_TASK.md` 第 3.4 节 DoA；任何一项未满足即不进入代码修改阶段。