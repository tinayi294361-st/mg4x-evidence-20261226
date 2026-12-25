# PR #1 / PR #2 / PR #3 独立准入矩阵（E0-05）

- 文档编号：`MG4X-E0-05-PR-ADMISSION`
- 日期：2026-12-26（UTC+8）
- 执行角色：豆包（只读整理）
- 决策角色：DSH 独立审查；ChatGPT 技术决策/验收；Muse 总控；用户批准
- 证据等级：`GOVERNANCE + STATIC_READ_ONLY`（未访问 GitHub 远端/PR 页面；本地仓库 `remote` 数为 0，无法拉取 PR diff、评审记录或 CI 运行日志）
- 机器明细表：`PR_ADMISSION_MATRIX.csv`

## 1. 准入结论

| PR | 当前准入结论 | 当前 P0/审查阻断 | 允许合并？ | 证据等级 |
|---|---|---|---|---|
| **PR #1** | **HOLD / 不批准** | 等待 DSH 独立准入审查；合并后 CI/安全基线复验尚未设计/执行；PR diff/CI 证据在本环境不可得（UNKNOWN） | **否** | GOVERNANCE / UNKNOWN |
| **PR #2** | **HOLD / 禁止合并** | P0-01 **FAIL / OPEN**：47 行台账显示 V1/V2/UI/Settings/KnownTargets/公开 Coordinator/LaunchEngine 旁路；无修复补丁、无回归测试、无独立复核 | **否** | STATIC_READ_ONLY |
| **PR #3** | **HOLD / 禁止合并** | P0-02 **FAIL / OPEN**：legacy ref 保持含 p12 的 commit 与 blob 可达；远端证据缺失（BLOCKED）、差异来源 UNKNOWN、密钥风险 UNKNOWN | **否** | GIT_METADATA_READ_ONLY |

**总判定：当前不批准任何 PR 合并；PR #1 等待独立审查，PR #2/#3 禁止合并；不推送、不创建 tag/release、不操作签名凭据。** 独立审查 PASS 也不等于合并后持续安全：任何 PR 合并后必须重新运行 CI 与安全基线并留存证据。

## 2. PR #1 准入矩阵

| 准入条件 | 当前证据 | 结论 | 证据等级 | 合并前/后要求 |
|---|---|---|---|---|
| DSH 独立准入审查 | 七份独立审查交付物未到；本环境无独立审查结论 | **BLOCKED** | GOVERNANCE | 等 DSH 交付到齐并登记 SHA-256、逐项审查；豆包不代签、不预判 |
| PR #1 diff/元数据/CI 现状 | 未访问 GitHub；本地仓库 `remote` 为空，无 PR diff/评审/CI 日志可核 | **UNKNOWN** | NONE | 由用户/授权方提供 PR 页面只读导出或 CI 日志；在此之前不得假定已通过 |
| P0-01/P0-02 趋势 | P0-01 FAIL/OPEN；P0-02 FAIL/OPEN（见各自台账） | **FAIL** | STATIC_READ_ONLY | PR #1 审查须核对是否受 P0 影响；未关闭前不构成安全准入 |
| 合并后 CI/安全基线复验计划 | 尚未存在已批准计划；尚未合并 | **NOT_TESTED** | GOVERNANCE | 合并前冻结复验清单（CI 构建/单测、`verify_project.mjs`、secret scan、导出组件/Manifest、依赖/许可基线、回滚说明）；合并后立即跑并保存原始日志与 SHA-256 |
| 独立审查 PASS 后持续有效假设 | 禁止把独立 PASS 当永久有效 | **FAIL**（禁止性规则，不可豁免） | GOVERNANCE | 合并后复验不通过则按预案回滚/停止发布 |
| **PR #1 合并准入** | 上列阻断未解除 | **FAIL / HOLD** | GOVERNANCE | 不合并；待 DSH PASS + 用户确认 + 合并后复验方案批准 |

## 3. PR #2 准入矩阵（P0-01）

| 准入条件 | 当前证据 | 结论 | 证据等级 | 说明 |
|---|---|---|---|---|
| 全部 OPEN_APP 入口覆盖、无旁路 | `P0_01_ENTRY_BYPASS_EVIDENCE_LEDGER.csv` 47 行，全部 FAIL；新增 CrashSentinel 5 个直接调用点与 stage4/5 4 个入口调用点 | **FAIL** | STATIC_READ_ONLY | 原 38 行不完整；`P0-01` 仍 OPEN |
| 统一安全策略/TaskEngine | stage5/4 `handleInternal` 跳过外部验证；public `LaunchCoordinator.submit(requireTrustedCaller=...)`；public `LaunchEngine.launch` 直调 `startActivity`；CrashSentinel 路径未接 `BridgePipeline`/`TaskEngine` | **FAIL** | STATIC_READ_ONLY | 不只是修 V2 `SecureBridgeActivity` |
| `verify_project.mjs` 基线存在 | 三快照均有 `tools/verify_project.mjs`（stage4/stage5/CrashSentinel-v1） | **PASS**（仅基线存在） | STATIC_READ_ONLY | 本次 E0 未执行脚本；仅确认文件存在 |
| PR #2 保留 `verify_project.mjs` 并通过 | 无 PR diff、无运行结果；修复未实施 | **NOT_TESTED** | NONE | 必须保留并运行通过，结果入证据包 |
| 回归测试/独立复核 | 无新补丁、无测试、无 DSH 结论 | **BLOCKED** | GOVERNANCE | 修复前无法关闭；修复后须测试+DSH 独立复核 PASS |
| P0-01 独立关闭 | 豆包自检为 FAIL；DSH 未出结论 | **FAIL / OPEN** | STATIC_READ_ONLY | 不允许以自检代替独立关闭 |
| **PR #2 合并准入** | 阻断未解除 | **FAIL / HOLD / 禁止合并** | GOVERNANCE | 不合并、不推送 |

## 4. PR #3 准入矩阵（P0-02）

| 准入条件 | 当前证据 | 结论 | 证据等级 | 说明 |
|---|---|---|---|---|
| 本地 commit/路径/blob SHA 证据链 | commit `91dbd411...`、路径 `signing/appbridge-release.p12`、blob `3507a4f7...`（2702 bytes）、仅 legacy ref 可达 | **PASS**（本地证据可追溯） | GIT_METADATA_READ_ONLY | 仅证据可追溯，不等于风险已解决 |
| 远端 commit/blob 核验 | 无 remote；`fafbad82`、`40b2ddd` 本地不存在 | **BLOCKED** | GIT_METADATA_READ_ONLY | 需所有者提供远端只读证据或书面确认不可得 |
| 本地/远端差异来源 | `UNKNOWN_NOT_VERIFIABLE_IN_THIS_ENVIRONMENT` | **UNKNOWN** | NONE | 不能猜测覆盖/同步/重写原因 |
| 禁止覆盖文件消差 | E0 未覆盖、未重写、未清理，历史对象保留 | **PASS**（E0 行为） | GIT_METADATA_READ_ONLY | 后续任何清理/重写需另立授权且保留证据 |
| 历史密钥风险处置 | blob 真实性/用途/外泄状态 UNKNOWN；轮换/吊销未决定 | **BLOCKED / UNKNOWN** | NO_CONTENT_ACCESS / GOVERNANCE | 需密钥所有者+安全审查决定，不能在 PR 合并中默认忽略 |
| 其他敏感命名文件 | APK-Injector `_secrets.json`/`_recovery.json` 4 个对象在当前 main legacy 树中，内容未读、性质 UNKNOWN | **UNKNOWN** | GIT_METADATA_READ_ONLY | 交所有者/DSH 分类；不得擅自读取/删除 |
| **PR #3 合并准入** | 阻断未解除 | **FAIL / HOLD / 禁止合并** | GOVERNANCE | 不合并、不推送 |

## 5. 合并后复验要求（任何 PR 适用）

1. 合并前记录：PR head/base commit、完整 diff、CI 配置版本、审查结论文件 SHA-256、用户授权记录。
2. 合并后立即（同一合并 commit）执行：完整 CI/单测/静态检查、`verify_project.mjs`、secret scan（仅元数据/规则，不输出密钥）、Manifest 导出组件检查、P0-01 入口回归、P0-02 历史对象/当前树元数据状态复核、依赖/许可基线与构建产物 SHA-256。
3. 复验必须保存原始日志、执行时间、环境、退出码与结果哈希；任一关键项失败则停止后续合并/发布并按回滚方案处理，不得用“独立审查已 PASS”覆盖失败结果。
4. 合并后复验目前状态：**NOT_TESTED**（无合并发生）；不得提前宣称通过。

## 6. 本地证据边界与未决事项

- 本矩阵**未**访问或核验 GitHub PR 页面、PR 评审、CI 运行记录（本地无 remote；按 E0 只读边界不联网操作）；相关项均写 `UNKNOWN`/`NOT_TESTED`，未编造。
- DSH 七份交付物未到；作者、文件名、结论均待登记（见 `DSH_DELIVERABLE_REGISTER.csv`），不预设。
- 正式仓库在 E0 观测窗口出现外部并发写入（详见 `P0_02_GIT_SIGNING_ASSET_LEDGER.md` 第 5 节）；PR/CI 核验应先固定不可变 commit 对象与干净只读 clone，当前脏工作树不得作为审查基线。
- 本文件不批准任何 PR、不授权推送或合并。