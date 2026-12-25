# P0-01 全部 OPEN_APP 入口与旁路证据台账（E0-03 交接件）

- 文档编号：`MG4X-E0-03-P0-01`
- 日期：2026-12-26（UTC+8）
- 执行角色：豆包（只读静态核验与证据整理）
- 独立审查角色：DSH（尚未收到交付物；本文件不是独立审查结论）
- 证据等级：`STATIC_READ_ONLY`（源码、Manifest、Git 元数据只读检查；无动态运行、无 Instrumentation、无真机、无第三方签字）
- 权威明细表：`P0_01_ENTRY_BYPASS_EVIDENCE_LEDGER.csv`（47 行）
- 机器快照：`E0_EVIDENCE_SNAPSHOT.json`

## 1. 结论（按要求的结论分类）

| 结论项 | 判定 | 证据等级 | 说明 |
|---|---|---|---|
| P0-01 门禁 | **FAIL / OPEN** | `STATIC_READ_ONLY` | 三个 legacy 快照均存在未统一到单一安全策略/TaskEngine 的 OPEN_APP 入口或旁路；修复尚未实施，禁止合并 PR #2。 |
| DSH 独立复核 | **BLOCKED** | `WAITING_FOR_DSH_DELIVERABLES` | DSH 七份独立交付物未到；豆包自检不替代独立审查，不预签结论。 |
| 动态/运行时绕过验证 | **NOT_TESTED** | `NONE` | E0 未运行 APK、未发 Intent、未做设备/模拟器测试；不可声称运行时“无旁路”。 |
| 其他未检查分支/远端快照 | **UNKNOWN** | `UNKNOWN` | 本轮只覆盖独立副本当前可见的 3 个 AppBridge 相关快照与活跃源码；远端/仓库外副本不可核验。 |
| 活跃源码（core/adapters/bridges/chains/aidl/android）OPEN_APP 命中 | **PASS（限静态无命中）** | `STATIC_READ_ONLY` | 6 个目录 0 命中；`android/launcher-integration` 的 `startActivity` 仅打开自有 `com.mg4x.instrument` 组件，不属于 OPEN_APP 路径；不能推出整体 P0-01 PASS。 |
| 设计骨架 `appbridge-design-skeleton` | **PASS（限无运行时入口）** | `STATIC_READ_ONLY` | 仅 Java 契约骨架（LaunchCoordinator 为接口、无 Android app/manifest/实现 Activity），不构成运行态入口；未经构建/动态验证。 |

> **一句话：** P0-01 不是“只差 DSH 签字”，而是静态证据显示仍有真实旁路，且原 38 行扫描漏掉了 CrashSentinel 的 5 个直接调用点和 stage4/stage5 的 4 个入口调用点；E0 将台账补全为 **47 行**，全部为 `FAIL` 证据，P0-01 继续 **OPEN**。

## 2. 检查范围与方法

### 2.1 输入与基线

- 独立副本：`MG4X-MASTER-ENGINEERING-002/workspace/repo`，分支 `work/core-v0.2`，HEAD `dcd7d61840556015fdcc20d4a21a8821645d5d24`，工作树干净（E0 开始时）。
- 正式仓库仅用于元数据对照：`MG4X-PHASE22/repo/MG4X-Cockpit`，`refs/heads/main=e5c46de77e8b5d121790d1b9c49f9a15d457348b`；E0 期间观察到外部并发改动（见 `P0_02_GIT_SIGNING_ASSET_LEDGER.md` 与 `EXECUTION_RECORD.md`），本 E0 未写入正式仓库。
- 既有自检输入：`docs/P0_01_OPEN_APP_COVERAGE.csv`（38 行）、`docs/PHASE_6_P0_SECURITY_SELF_AUDIT.md`、`logs/phase6_p0_scan.log`、`engineering/tools/p0_readonly_scan.py`。原 38 行被保留并全部纳入本 CSV；新增 9 行为本轮只读补充（`source_set=E0_2026-12-26_SUPPLEMENT`）。

### 2.2 覆盖方法

1. 对 3 个快照的 `app/src/main` 全部 `.kt/.java/.xml/.aidl` 文件做只读检索：文件数 stage5=48、stage4=48、CrashSentinel=55；检索 `OPEN_APP`、`LaunchCoordinator.submit(`、`LaunchEngine(...).launch(`、`startActivity(`、`handleV1(`、`handleV2(`、`handleInternal(`、`KnownTargets.launch`、`ShortcutPublisher`。
2. 逐一阅读 3 个 `AndroidManifest.xml` 的全部 `<activity>`、`<receiver>`、`<provider>` 导出属性；检查所有 `startActivity` 的目标是否为 OPEN_APP 目标应用或仅为自有 UI。
3. 对每个调用点人工核对调用链（入口组件→Verifier/Validator/Permission/Dedup→Coordinator→TaskEngine→LaunchEngine），区分“静态存在检查代码”与“无检查直通”。
4. 只读扫描活跃目录 `core/adapters/bridges/chains/aidl/android` 与 `engineering/` 原型；只记录事实，不修改任何源码。

### 2.3 结论判定口径

- `FAIL`：静态证据显示该处为未统一/可绕过的 OPEN_APP 入口或旁路，或入口仍暴露在统一策略之外；整体 P0-01 因此不能关闭。
- `PASS`：仅用于限定的静态检查项（如活跃源码无 OPEN_APP 命中、某目录无运行时入口），不表示 P0-01 关闭。
- `NOT_TESTED`：需要运行态/设备/注入输入验证但本轮未做。
- `BLOCKED`：依赖 DSH/授权/设备/外部信息而无法推进。
- `UNKNOWN`：证据不足或环境不可核验。

## 3. 入口组件与导出面清单（静态核对）

| 快照 | 组件 | 类型 | `exported` | 是否触达 OPEN_APP 路径 | 当前判定 | 证据等级 |
|---|---|---|---|---|---|---|
| stage5 | `com.mg4x.appbridge.ui.MainActivity` | Activity | `true` | 是：`launchApp`→`BridgePipeline.handleInternal`（跳过外部 CallerVerifier/CapabilityPermissionRegistry）；可发布 V1 快捷方式 | FAIL | STATIC_READ_ONLY |
| stage5 | `com.mg4x.appbridge.ui.SettingsActivity` | Activity | `false` | 是：`launchTarget`→`BridgePipeline.handleInternal`（绕过外部认证/权限注册表） | FAIL | STATIC_READ_ONLY |
| stage5 | `com.mg4x.appbridge.bridge.BridgeLaunchActivity` | Activity | `true` | 是：V1 LAUNCH→`handleV1`；legacy 兼容入口仍导出 | FAIL | STATIC_READ_ONLY |
| stage5 | `com.mg4x.appbridge.bridge.SecureBridgeActivity` | Activity | `true` | 是：V2 LAUNCH_V2→`handleV2`（静态看有验证链，但未独立验证且并存旁路） | FAIL | STATIC_READ_ONLY |
| stage4 | 同上述 4 个 Activity | Activity | 同 stage5 | 同 stage5 结构（行号见 CSV） | FAIL | STATIC_READ_ONLY |
| crashsentinel-v1 | `com.mg4x.appbridge.ui.MainActivity` | Activity | `true` | 是：UI `LaunchCoordinator.submit(requireTrustedCaller=false)`，不走 BridgePipeline/TaskEngine | FAIL | STATIC_READ_ONLY |
| crashsentinel-v1 | `com.mg4x.appbridge.ui.SettingsActivity` | Activity | `false` | 是：`LaunchCoordinator.submit(requireTrustedCaller=false)` | FAIL | STATIC_READ_ONLY |
| crashsentinel-v1 | `com.mg4x.appbridge.bridge.BridgeLaunchActivity` | Activity | `true` | 是：V1 Activity 直接 `LaunchCoordinator.submit(requireTrustedCaller=true)`；无 handleV1/BridgePipeline/TaskEngine | FAIL | STATIC_READ_ONLY |
| crashsentinel-v1 | `com.mg4x.appbridge.bridge.SecureBridgeActivity` | Activity | `true` | 是：V2 Activity 仅校验包名语法后直接 `LaunchCoordinator.submit(...)`；无完整验证/TaskEngine 链 | FAIL | STATIC_READ_ONLY |
| crashsentinel-v1 | `com.mg4x.appbridge.ui.DiagnosticsActivity`、`RecoveryCenterActivity` | Activity | `false` | 否（仅打开自有 UI/系统设置，不调用 OPEN_APP 启动链） | PASS（限本项） | STATIC_READ_ONLY |
| crashsentinel-v1 | `com.mg4x.appbridge.data.BootEventReceiver` | Receiver | `true` | 否：仅处理允许的系统广播并写偏好（静态无 `startActivity`/OPEN_APP 调用） | PASS（限本项） | STATIC_READ_ONLY |
| crashsentinel-v1 | `androidx.core.content.FileProvider` | Provider | `false` | 否 | PASS（限本项） | STATIC_READ_ONLY |
| design-skeleton | 无 Android app/manifest | 设计骨架 | — | 否：`appbridge/appbridge-core` 只有 Java 接口与骨架类，无 Activity/Manifest/运行入口 | PASS（限静态无入口） | STATIC_READ_ONLY |

说明：`MainActivity` 等自有 UI 的 `startActivity` 仅指向自有 Activity、系统设置或分享选择器者，不按 OPEN_APP 目标入口计入；其真正触达 OPEN_APP 的代码路径是上表 `LaunchCoordinator`/`BridgePipeline` 调用，已列入台账。

## 4. 核心旁路发现（E0 新增/强化）

### 4.1 CrashSentinel：整个启动链绕过统一网关（5 个新增调用点）

CrashSentinel 快照没有 stage5/4 的 `BridgePipeline`/`handleInternal`/`handleV1`/`handleV2` 调用；`TaskEngine` 类虽然存在于该快照，但以下 OPEN_APP 路径未接入它，而是直接调用公开的 `LaunchCoordinator.submit` 或 `LaunchEngine.launch`：

| 新台账 ID | 位置 | 代码调用 | 问题 |
|---|---|---|---|
| `P0-01-039` | `.../crashsentinel-v1/.../bridge/BridgeLaunchActivity.kt:27` | `LaunchCoordinator.submit(...)` | 导出的 V1 Activity 直接进公开 Coordinator；无统一策略/TaskEngine/审计链 |
| `P0-01-040` | `.../crashsentinel-v1/.../bridge/SecureBridgeActivity.kt:41` | `LaunchCoordinator.submit(...)` | 导出的 V2 Activity 仅包名语法检查后直调 Coordinator；无 RequestValidator/权限注册表/去重/TaskEngine |
| `P0-01-041` | `.../crashsentinel-v1/.../ui/MainActivity.kt:177` | `LaunchCoordinator.submit(requireTrustedCaller=false)` | 导出 UI 以 `false` 跳过可信调用方校验，直接到 Coordinator |
| `P0-01-042` | `.../crashsentinel-v1/.../ui/SettingsActivity.kt:80` | `LaunchCoordinator.submit(requireTrustedCaller=false)` | 设置页同样以 `false` 直调 Coordinator |
| `P0-01-043` | `.../crashsentinel-v1/.../data/KnownTargets.kt:73` | `LaunchEngine(context).launch(pkg, source)` | 直接调用公开 `LaunchEngine.launch`，完全跳过 Coordinator/策略/TaskEngine |

### 4.2 stage5 / stage4：统一网关之外仍有 public 旁路与原导出面

已有 38 行与新增 4 行共同显示：

- `LaunchEngine.launch` 是 public 且直接 `context.startActivity(check.intent)`（stage5/4 各 `LaunchEngine.kt:141`；CrashSentinel `LaunchEngine.kt:131`）；调用者无需经过 Coordinator 或 TaskEngine。
- `LaunchCoordinator.submit` 为 public，`requireTrustedCaller` 是调用方可传入的 Boolean；只有传 `true` 才触发 `CallerVerifier.verifyLaunchCaller`（stage5/4 `LaunchCoordinator.kt:73–77`；CrashSentinel `LaunchCoordinator.kt:38–44`）。
- `BridgePipeline.handleInternal` 跳过外部 CallerVerifier 与 CapabilityPermissionRegistry（stage5/4 `BridgePipeline.kt:381–393`）；`MainActivity`、`SettingsActivity`、`KnownTargets` 走此入口，接受 UID=0 或 own UID（`isTrustedInternalCaller` 实现）。
- 导出 `BridgeLaunchActivity` 仍接受 V1 `LAUNCH`，`handleV1` 不校验 capability 与启动参数（仅包名/调用方）；`ShortcutPublisher` 发布的快捷方式仍指向 V1 `BridgeLaunchActivity`（`ShortcutPublisher.kt:25`），构成持续可达入口。
- 导出 `SecureBridgeActivity` 静态路径委托 `BridgePipeline.handleV2`（`RequestValidator→CapabilityPermissionRegistry→LaunchRequestDeduplicator→TaskEngine`），但这是 legacy 自有链，不是统一 Core 网关；且同快照的其他 FAIL 路径并存，未做运行态/独立复验，因此不能据此给 P0-01 PASS。
- 新增调用点行：stage5 `BridgeLaunchActivity.kt:28` 调 `handleV1`；`SecureBridgeActivity.kt:35` 调 `handleV2`；stage4 同样两处（`P0-01-044`–`047`），补齐入口组件到后端处理函数的连接证据。

### 4.3 活跃源码与原型边界

- `core/adapters/bridges/chains/aidl/android` 六个目录：`OPEN_APP|open_app|openApp` 命中 **0**（`STATIC_READ_ONLY` PASS，仅表示这些目录未包含 OPEN_APP 启动逻辑，不代表 legacy 已安全）。
- `engineering/` 下 V0.2 原型中的 `OpenAppGateway` 是独立原型组件，未接入 legacy 的三个快照，且没有在正式仓库形成可执行入口；其 JVM 测试通过不等于 legacy 入口已统一（集成状态 `NOT_TESTED`，P0-01 仍 `FAIL`）。

## 5. 修复方向（仅供 E1 授权后审查，不构成当前执行授权）

1. 把 OPEN_APP 收敛到唯一入口和唯一策略链（Core/TaskEngine）；对 `LaunchCoordinator`、`LaunchEngine` 等绕过面取消 public 可达或强制内部校验，禁止调用方通过 Boolean 关闭调用方认证。
2. 关闭或严格门禁 legacy V1 `BridgeLaunchActivity` 导出及 `ShortcutPublisher` 旧快捷方式；对 `MainActivity/SettingsActivity/KnownTargets` 及 CrashSentinel UI/V1/V2/KnownTargets 全部改走统一网关。
3. 为每一条入口建立回归测试（导出组件、deep link/extra、快捷方式、UI/Settings、直接公开方法调用、旧版本兼容）；测试必须覆盖“拒绝/允许/审计/幂等/无 bypass”，并保留 `verify_project.mjs` 等检查。
4. 修复完成后由 DSH 独立只读复核并签字；合并 PR #2 前不得以豆包自检替代独立 PASS；合并后仍需 CI/安全基线复验。

## 6. 关联文件与复核方式

- 明细：`P0_01_ENTRY_BYPASS_EVIDENCE_LEDGER.csv`（`finding_id`、`source_set`、`snapshot`、`kind`、`path`、`line`、`symbol_or_code`、`assessment`、`conclusion`、`p0_01_gate`、`evidence_level`、`required_action`）。
- 可复现只读命令示例（在独立副本执行，不写文件）：
  - `rg -n 'OPEN_APP|LaunchCoordinator\.submit|LaunchEngine\(' legacy/MG4X-AppBridge/stage5/app/src/main legacy/MG4X-AppBridge/stage4/app/src/main legacy/MG4X-AppBridge-CrashSentinel/feature-mg4x-crash-sentinel-v1/app/src/main`
  - 逐行对照 CSV 的 `path:line` 与 Manifest 导出属性。
- 本文件不修改任何代码；不包含任何真实密钥内容；不作为 PR #2 合并或 E1 启动授权。