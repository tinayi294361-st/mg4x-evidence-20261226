# P0_REVIEW_05_OPEN_APP_CALL_GRAPH

- 核验对象：`review-04/integrated` @ `25f47b31bd9fa8ae21a36cae78883f4e7b2b09e9`
- 核验方式：只读 `git show` / `git grep` / `git ls-tree`（未 checkout，未修改仓库）
- 原始扫描输出：`P0-REVIEW-05/logs/code_evidence_scan.txt`、`code_evidence_snippets.txt`、`code_evidence_snippets_2.txt`、`code_evidence_ci.txt`、`independent_static_crosschecks.txt`
- 说明：本文件是**静态代码证据整理**，不是动态运行验证；REVIEW-05 未启动模拟器/实车。

## 1. 四个 OPEN_APP 入口

`AndroidManifest.xml` 中对外导出桥接入口只有 `BridgeLaunchActivity`（action `com.mg4x.appbridge.action.LAUNCH`，V1）与 `SecureBridgeActivity`（action `com.mg4x.appbridge.action.LAUNCH_V2`，V2）；`MainActivity` 为应用内桌面（LAUNCHER），`SettingsActivity` 为 `exported="false"` 内部设置页。

| # | 入口 | 文件:方法（行号） | 调用链 | 核验 |
|---:|---|---|---|---|
| 1 | V1 外部统一入口（含快捷方式落点） | `app/src/main/kotlin/com/mg4x/appbridge/bridge/BridgeLaunchActivity.kt:onCreate`（L18–L42） | L23 `caller = callingActivity?.packageName ?: callingPackage` → L25–L29 `OpenAppGateRuntime.get(applicationContext).request(targetPackage=pkg, source=source, callingPackage=caller)` → `OpenAppGate.request` | 唯一动作是调用统一门禁；无 `startActivity`/`LaunchEngine` 直接调用 |
| 2 | V2 外部安全桥入口 | `app/src/main/kotlin/com/mg4x/appbridge/bridge/SecureBridgeActivity.kt:onCreate`（L74–L165） | L92 `CallerVerifier.identify(caller)` → L93 `CapabilityPermissionRegistry.find(caller)` → L95–L102 `SecureBridgeRequestGate.evaluate(...)` → L116–L121 `Operation.OPEN_APP -> OpenAppGateRuntime.get(applicationContext).request(...)` | OPEN_APP 先过 V2 调用方验签/请求校验/权限，再进入同一 `OpenAppGate`；未直接调用 `LaunchCoordinator` |
| 3 | 主界面 UI 入口 | `app/src/main/kotlin/com/mg4x/appbridge/ui/MainActivity.kt:launchApp`（L164–L180） | L69–L70 `AppListAdapter(onLaunch = { launchApp(it) })` → `launchApp(app)` L165–L169 `InternalUiOpenApp.request(context=applicationContext, targetPackage=app.packageName, source=SOURCE_UI)` | `MainActivity` 内无目标应用 `startActivity`；`startActivity` 仅用于打开本应用 `SettingsActivity`（L101） |
| 4 | 设置页目标启动入口 | `app/src/main/kotlin/com/mg4x/appbridge/ui/SettingsActivity.kt:launchTarget`（L77–L92） | L63 `buttonLaunchAmap -> launchTarget(0)`、L64 `buttonLaunchSoda -> launchTarget(1)` → L80–L84 `InternalUiOpenApp.request(context=applicationContext, targetPackage=..., source="settings:target")` | 与主界面共用 `InternalUiOpenApp`，最终进入同一 `OpenAppGate` |

`InternalUiOpenApp`（`app/src/main/kotlin/com/mg4x/appbridge/launch/InternalUiOpenApp.kt:10–18`）：

- L11 `request(context, targetPackage, source)`
- L12 取 `appContext = context.applicationContext`
- L13–L17 调用 `OpenAppGateRuntime.get(appContext).request(targetPackage, source, callingPackage = appContext.packageName)`
- 即内部 UI 以自身包名进入门禁，**不是绕过门禁**；仍受 `OpenAppGate` 的车辆安全上下文策略约束。

## 2. 快捷方式入口

`app/src/main/kotlin/com/mg4x/appbridge/data/ShortcutPublisher.kt:20–L40`：

- L24–L26 构造 `Intent(Intent.ACTION_MAIN).setClassName(context, BridgeLaunchActivity::class.java.name).addFlags(FLAG_ACTIVITY_NEW_TASK)`
- L27 `putExtra(EXTRA_PACKAGE, entry.packageName)`
- L28 `putExtra(EXTRA_SOURCE, "shortcut")`
- L29–L34 构建 `ShortcutInfo`
- L37–L38 `manager.setDynamicShortcuts(shortcuts)`

因此系统动态快捷方式点击 → `BridgeLaunchActivity`（V1 入口，调用方解析为系统/Launcher 的实际 calling package）→ `OpenAppGateRuntime.get(...).request(...)`；未直接启动目标应用。目标分支未发现静态 `shortcuts.xml` 或其他快捷方式直达启动路径（`git grep -i shortcut` 仅命中 `ShortcutPublisher.kt`、`ShortcutStore.kt`、`MainActivity/SettingsActivity` 管理调用与布局）。

对应 REVIEW-04 新增测试：

- `OpenAppEntryGateTest.shortcutEntryThroughV1BridgeIsBlockedWithoutContextAndDoesNotLaunch`（`OpenAppEntryGateTest` 6 项之一）
- `OpenAppArchitectureTest.shortcutPublisherRoutesToV1BridgeEntryInsteadOfDirectLaunch`（`OpenAppArchitectureTest` 7 项之一）

## 3. OpenAppGate 核心实现

文件：`app/src/main/kotlin/com/mg4x/appbridge/launch/OpenAppGate.kt`

| 位置 | 内容 |
|---|---|
| L17 | `OpenAppGateStatus { ALLOWED, BLOCKED, DENIED }` |
| L19–L25 | `OpenAppDecision`，`allowed` 仅当 `status == ALLOWED` |
| L27–L49 | `VehicleContextState`、`VehicleSafetyContext`、`VehicleContextResult`（Available/Unavailable/Invalid）、`VehicleContextProvider` |
| L55–L73 | `OpenAppPolicy.noTrustedProvider()` 返回 `BLOCKED / VEHICLE_CONTEXT_UNVERIFIED` |
| L66 | `DEFAULT_MAX_CONTEXT_AGE_MS = 10_000L` |
| L75–L164 | `evaluateVehicleContext(...)`：缺失/UNKNOWN/过期/倒挂/非法/来源不匹配均 fail-closed（默认拒绝） |
| L176–L194 | `OpenAppGate` 构造器：默认 `provider = null`、`trustedSourceId = null`、`maxContextAgeMs = 10_000L`、`contextTimeoutMs = 200ms` 默认；默认 `launcher` L183–L193 调用 `LaunchCoordinator.performApprovedLaunch(...)` |
| L205–L290 | `request(...)`：L218 包名格式校验；L223 `CallerVerifier.identify`；L224 未验证直接 DENIED；L229 `fetchVehicleContext(now)`；L230–L247 策略判定（无 provider / 超时 / 异常 / `evaluateVehicleContext`）；L249–L251 非 ALLOWED 直接拒绝；L253–L268 先写审计，失败则 `AUDIT_LOG_UNAVAILABLE` fail-closed；L270–L278 才调用 `launcher`；L279–L289 写结果审计并返回 |
| L397–L405 | `OpenAppGateRuntime.get(context)` 单例：`OpenAppGate(context.applicationContext)`，**生产不注入 provider / trustedSourceId** |

静态结论：当前生产运行时没有可信车辆安全上下文 provider，`OpenAppGate.request` 对所有 OPEN_APP 请求返回 `BLOCKED`（连内部 UI 也一样）；这不是测试绕过或签名关闭。

## 4. `LaunchCoordinator.submit` 调用点与启动执行链

### 4.1 `LaunchCoordinator.submit` 全部出现位置

对目标分支执行 `git grep -n 'LaunchCoordinator.submit' review-04/integrated`：

| 位置 | 性质 |
|---|---|
| 生产 Kotlin（`app/src/main/kotlin`） | **0 处**（NONE） |
| `app/src/test/kotlin/.../OpenAppArchitectureTest.kt:44` | 测试断言字符串，检查生产代码**不存在** `LaunchCoordinator.submit` / `requireTrustedCaller` |
| `tools/verify_project.mjs:210,212` | 静态验证脚本的禁用 API 检查 |
| `docs/V1.2_审查与测试报告.md:112` | 历史文档描述旧 API；非可执行生产调用 |

目标分支生产代码中不存在 `submit` 方法可供调用，只有 `LaunchCoordinator.performApprovedLaunch`（`internal`）。

### 4.2 执行链（唯一目标应用启动路径）

| 环节 | 位置 | 事实 |
|---|---|---|
| 门禁→协调器 | `OpenAppGate.kt:183–L193`（尤其是 L184） | 默认 launcher 调用 `LaunchCoordinator.performApprovedLaunch(context, targetPackage, source, action="OPEN_APP", callingPackage, requestId, onFinal)`；全生产代码仅此一处调用 `performApprovedLaunch` |
| 协调器定义 | `LaunchCoordinator.kt:22` | `object LaunchCoordinator` |
| 协调器入口 | `LaunchCoordinator.kt:42–L80` | `internal fun performApprovedLaunch(...)`：L58 `CallerVerifier.identify` 再次校验 → L66 `LaunchEngine(appContext).inspect(targetPackage)` → L70 `LaunchEngine(appContext).launch(targetPackage, source)` → 成功则 L76 `startRequested` 并异步探针；失败直接结束 |
| 目标启动 | `LaunchEngine.kt:131` | `context.startActivity(check.intent)`（目标应用启动链唯一 `startActivity`） |
| `LaunchEngine.launch` 调用点 | `LaunchCoordinator.kt:70` | 生产代码唯一调用 |
| `LaunchEngine.inspect` 只读调用点 | `KnownTargets.kt:42`；`LaunchCoordinator.kt:66`；`AndroidTaskExecutionAdapter.kt:25` | `KnownTargets` 用于能力探测；`AndroidTaskExecutionAdapter` 用于 CHECK_APP；不含启动 |
| `OpenAppGateRuntime` 调用点 | `BridgeLaunchActivity.kt:25`；`SecureBridgeActivity.kt:116`；`InternalUiOpenApp.kt:13`；定义 `OpenAppGate.kt:397` | 覆盖 4 个入口 + 快捷方式（落 V1） |
| `InternalUiOpenApp` 调用点 | `MainActivity.kt:165`；`SettingsActivity.kt:80` | 2 个内部 UI 入口 |

### 4.3 生产 `startActivity` 全量清单（区分是否目标应用启动）

| 文件:行 | 用途 | 是否在目标应用启动链 |
|---|---|---|
| `data/LaunchEngine.kt:131` | `context.startActivity(check.intent)` | **是**，唯一目标应用启动点 |
| `ui/DiagnosticsActivity.kt:125` | 打开系统 `Settings.ACTION_USAGE_ACCESS_SETTINGS` | 否 |
| `ui/DiagnosticsExport.kt:36` | 分享/导出 chooser | 否 |
| `ui/MainActivity.kt:101` | 打开本应用 `SettingsActivity` | 否 |
| `ui/RecoveryCenterActivity.kt:158`、`:160` | 恢复中心打开系统设置/回退设置 | 否 |
| `ui/SettingsActivity.kt:50` | 分享启动日志 chooser | 否 |

静态结论：4 个入口 + 快捷方式全部汇入 `OpenAppGate`；`LaunchCoordinator.submit` 生产不存在；`performApprovedLaunch` 仅由 `OpenAppGate` 调用；`LaunchEngine.launch` 仅由 `LaunchCoordinator` 调用；目标应用 `startActivity` 仅在 `LaunchEngine.kt:131`。未发现另一条生产直达目标应用的路径。

## 5. CHECK_APP 只读路径

| 环节 | 位置 | 事实 |
|---|---|---|
| V2 准入后分支 | `SecureBridgeActivity.kt:122–L161` | `Operation.CHECK_APP` 构造单步 `Task(action = Operation.CHECK_APP.wire, targetPackage = pkg)`；L129 `TaskEngineRuntime.get(applicationContext)`；L145 `engine.submit(task)`；L149 `engine.run(taskId)`；成功返回 `state = CHECKED, reason = OK`（L151–L159） |
| TaskEngine 运行时 | `TaskEngineRuntime.kt:14–L19` | 创建 `TaskEngine(repository=..., adapter=AndroidTaskExecutionAdapter(appContext), ...)` |
| Android 适配器 | `AndroidTaskExecutionAdapter.kt:17–L48`；关键 L25–L30 | 执行 CHECK_APP 时 `val check = LaunchEngine(appContext).inspect(target)`；`OK` 时返回 `StepExecution(state="CHECKED")`；其他分支失败/`ACTION_NOT_IMPLEMENTED`；不调用 `LaunchCoordinator`，不调用 `startActivity` |
| Task Engine 策略 | `TaskEngine.kt:35,43,47` | `confirmedSafeContext` 仅为调用方普通参数，不是车辆状态证明；L47 若步骤 action 为 `OPEN_APP`，直接返回 `OpenAppPolicy.noTrustedProvider().reason`（忽略 `confirmedSafeContext`） |
| 任务校验 | `TaskValidator.kt:9,54–L55` | 注册动作仅 `OPEN_APP`、`CHECK_APP`；OPEN_APP 必须合法 targetPackage；最大 32 步/16 参数、拒绝重试（REVIEW-04 报告记录，见原测试与代码） |
| V2 请求校验 | `SecureBridgeRequestGate.kt:49–L54` | 明确只允许 `Operation.OPEN_APP` 与只读 `Operation.CHECK_APP`，其他动作 `ACTION_NOT_IMPLEMENTED`，不会回落启动 |

静态结论：CHECK_APP 经 V2 验签/授权后只走 `TaskEngine → AndroidTaskExecutionAdapter → LaunchEngine.inspect`，没有启动目标应用的代码路径。

## 6. CI 版本校验脚本与测试文件

目标分支文件清单（`git ls-tree -r --name-only review-04/integrated -- tools .github/workflows`）：

- `tools/versioning.mjs`：
  - L5 `tokenizeKotlin(src)`
  - L87 `parseGradleVersion(gradleText)`
  - L177 `stripYamlComments(text)`
  - L206 `analyzeWorkflowVersion(workflowText, versionName)`
  - L258 `validateRepositoryVersion(gradleText, workflowText)`
- `tools/read-version.mjs`：读取 `app/build.gradle.kts` 的权威 Gradle 版本并输出 `version_name=...`、`version_code=...`；解析失败 `exit(1)`（L17–L23）
- `tools/version-check.mjs`：校验 Gradle 版本源 + `.github/workflows/android-ci.yml` 绑定；仅 `result.ok` 时 `exit 0`，否则 `exit 1`（L21–L23）
- `tools/versioning.test.mjs`：T01–T13 共 13 个测试，覆盖正常/升级/缺失 versionName/缺失 versionCode/注释伪版本/字符串伪版本（含转义引号）/重复冲突/空匹配/非法格式/debug-only 工作流/APK 名随版本变化/版本位于 defaultConfig 之外/CLI 退出码
- `tools/verify_project.mjs`：L95–L97 调用 `validateRepositoryVersion` 并断言单一权威 Gradle 版本；L171 断言 CI 工作流版本绑定有效（debug-only 或动态 Gradle 版本）
- `.github/workflows/android-ci.yml`：L11–L12 `permissions: contents: read`；L47–L48 运行 `node tools/verify_project.mjs`；无发布/上传 Release/密钥相关步骤（详见审核矩阵第 9 项）

REVIEW-04 归档 Node 测试：`P0-REVIEW-04/evidence/logs/ci_version_node_tests.log`，`13 tests / 13 pass / 0 fail`，退出码 `0`。

## 7. V2 SigningDetails 相关实现与测试缺口（摘要）

实现位置：

- `CallerVerifier.kt:21–L24`：`TrustedCallers` 读写私有 `SharedPreferences("trusted_callers")`（受信清单需显式注入，生产默认无外部信任条目）
- `CallerVerifier.kt:61–L78` `identify(callingPackage)`：空包名或自身包名走 `CallerPolicy.evaluate`；外部受信包调用 `hasSigningCertificate(callingPackage, expected)`；返回 `certificateSha256(callingPackage)`
- `CallerVerifier.kt:81–L86` `hasSigningCertificate`：`pm.hasSigningCertificate(packageName, bytes, PackageManager.CERT_INPUT_SHA256)`，异常/非法 hex 返回 `false`（fail-closed）
- `CallerVerifier.kt:89–L101` `certificateSha256`：`getPackageInfo(packageName, GET_SIGNING_CERTIFICATES)` → `signingInfo.apkContentsSigners?.firstOrNull() ?: signingCertificateHistory?.lastOrNull()` → SHA-256 小写 hex
- `CallerPolicy.kt:23–L44`：空 caller 拒绝；自身包名 internal 通过；外部包必须命中受信表且证书匹配
- `SecureBridgeRequestGate.kt:25–L55`：调用方未验证拒绝；无匹配 grant 拒绝；实际证书 SHA-256 必须为 64 位 hex 且与 grant 证书一致；`RequestValidator`；`PermissionPolicy`；只允许 OPEN_APP/CHECK_APP
- `SecureBridgeActivity.kt:92–L121`：V2 入口组合上述校验后再进入统一 `OpenAppGate`

缺口：真实 Android 11 `PackageManager.SigningDetails`/`SigningInfo`/`hasSigningCertificate` 的端到端验证尚未执行；现有 `CallerVerifierTest`/`CallerPolicyTest`/`SecureBridgeRequestGateTest`/`OpenAppEntryGateTest`（20 项）为 JVM/Robolectric 模拟，Robolectric 4.11.1 SDK 30 沙箱缺 `android.content.pm.SigningDetails`；目标分支没有任何 `androidTest`/instrumentation 测试文件；REVIEW-04 的 E2E 方案未执行。详见 `P0_REVIEW_05_SIGNING_GAPS.md`。

## 8. PR #3 P12 远端跟踪状态（仅元数据）

- 查询时间：`2026-12-26 00:52:31 +08:00`（UTC `2026-12-25T16:52:31Z`）
- 来源：GitHub OAuth MCP 只读接口；证据：`P0-REVIEW-05/evidence/github_remote_evidence_v5.json`
- PR #3：`open`、`draft=true`、`merged=false`；head `feature/mg4x-crash-sentinel-v1` @ `fafbad82bcdd9aa2c8297990fc58bdea5b17e6cd`；base `main` @ `587d04834297e35262a379e3716561348e69cc41`
- `refs/pull/3/head` 下 `signing/` 目录元数据：单个文件 `signing/appbridge-release.p12`，`type=file`，`size=2702`，`sha=40b2ddd379bdb278930fd52f04c179660fb6b471` → **PR #3 head 的已提交 tree 中仍跟踪该 P12**
- 另查 `ref main` 下 `signing/` 目录元数据：同样返回 `signing/appbridge-release.p12`，`size=2702`，`sha=40b2ddd379bdb278930fd52f04c179660fb6b471` → **`main` 也已跟踪同一 blob**（说明只从 PR #3 分支删除不足以清理 `main`，清理计划需同时覆盖默认分支；另历史泄漏无法靠删除当前树消除）
- 本地整合分支 `review-04/integrated` 的 tree 与全部提交历史中无任何 `signing/` 或密钥扩展名路径（按路径名扫描，见 `logs/independent_static_crosschecks.txt`）。
- **安全边界遵守**：全程只调用目录元数据字段（`type/name/path/size/sha`），从未读取、下载、打印、复制或上传 P12 文件内容；本轮未执行任何删除/Push 操作。

## 9. 静态证据结论

**D. OPEN_APP 调用链证据：PASS（仅静态代码证据）。**

四个 OPEN_APP 入口（V1、V2、MainActivity、SettingsActivity）与快捷方式路径全部汇聚到唯一 `OpenAppGate`；`LaunchCoordinator.submit` 生产调用点为 0；唯一将批准请求交给协调器的生产调用是 `OpenAppGate.kt:184`；唯一目标启动 `startActivity` 是 `LaunchEngine.kt:131`；CHECK_APP 只读路径经 `TaskEngine → AndroidTaskExecutionAdapter → LaunchEngine.inspect`；未发现生产绕过路径。该结论不包含动态运行验证，且真实 SigningDetails E2E 缺口仍见 E 项。