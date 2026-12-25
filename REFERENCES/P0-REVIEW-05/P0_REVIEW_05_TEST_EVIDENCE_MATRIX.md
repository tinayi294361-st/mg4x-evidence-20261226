# P0_REVIEW_05_TEST_EVIDENCE_MATRIX

- 任务：`MG4X-APPBRIDGE-P0-REVIEW-05`（只读核验，不修改代码，不重跑产品测试/构建）
- 被核验测试的整合提交：`25f47b31bd9fa8ae21a36cae78883f4e7b2b09e9`（`review-04/integrated`）
- 测试执行工作树：`/home/user/.doubao/agent_mode/workspace/p0_review_04/integrated`，HEAD `25f47b31...`，tree `9e30de4954a51177f4cd56a8d0379404a45958cd`（与本地目标分支 tree 一致）
- 原始日志目录：`P0-REVIEW-04/evidence/logs/`；JUnit XML：`P0-REVIEW-04/evidence/junit-full/`、`junit-targeted-01..04/`
- 本轮只读检查原始输出：`P0-REVIEW-05/logs/test_evidence_raw_inspection.txt`、`P0-REVIEW-05/logs/build_artifact_check.txt`

## 0. 执行环境与可追溯性基线

| 项目 | 核验结果 |
|---|---|
| 操作系统/主机 | 原始日志未打印 `uname`；执行发生在同一 Linux 工作树环境（REVIEW-04 归档） |
| JDK | Temurin `17.0.21.1+2`（`JAVA_HOME=/home/user/tools/jdk17`） |
| Gradle / Kotlin | Gradle `8.2`；Kotlin `1.8.20` |
| Android SDK | `ANDROID_HOME=/home/user/tools/android-sdk`；compileSdk `33`，minSdk `30`，targetSdk `33` |
| JVM 单测框架 | 含 Robolectric `4.11.1`；`CallerVerifierTest`、`OpenAppEntryGateTest` 使用 `@RunWith(RobolectricTestRunner::class)` + `@Config(sdk = [30])` |
| Node 版本 | 原始 Node 测试日志未打印 `node --version`（追溯限制，未猜测） |
| 提交时间 | `2026-12-26T00:27:14+08:00`（UTC `2026-12-25T16:27:14Z`） |
| 日志/XML/APK 时间关系 | Node 日志 `00:27:18`；verify_project `00:27:19`；全量 JUnit XML 时间戳 `16:28:58–16:29:09Z`（即 `00:28:58–00:29:09+08`）；定向 XML `16:29:57–16:32:13Z`；Debug 日志/APK `00:33:06`；Release 日志 `00:35:02`；三项扫描日志 `00:35:09–00:35:22`。均晚于最终提交时间 |
| 提交 SHA 绑定方式 | 日志正文未内嵌 commit SHA；通过“执行工作树 HEAD=`25f47b3…` 且 tree=`9e30de49…` 与目标分支 tree 一致 + 提交时间早于所有日志/XML + `evidence/logs/integration_shas.txt`”建立对应关系；没有第三方可信时间戳 |

## 1. 逐项证据矩阵

图例：`自动化测试` = JVM/Robolectric 单元测试（非真 Android 11 设备）；`静态检查` = 文本/路径/脚本扫描（不是运行测试）。

| # | 项目 | 实际命令（日志原文） | 原始日志 / 结果文件 | 结果 | 退出码 | 证据分类与说明 |
|---:|---|---|---|---|---:|---|
| 0 | 全量 Gradle 单测（总支撑） | `gradle --no-daemon --offline :app:testDebugUnitTest` | `P0-REVIEW-04/evidence/logs/gradle_full_unit_tests.log`；`evidence/junit-full/TEST-*.xml`（19 个文件）；`evidence/test-results-summary.json` | 19 个测试类共 **160 tests / 0 failures / 0 errors / 0 skipped**；`BUILD SUCCESSFUL in 1m 44s` | `0` | **自动化测试（JVM/Robolectric 模拟）**；XML 时间戳 `2026-12-25T16:28:58–16:29:09Z`；不是真机/实车测试 |
| 1 | OpenAppGate 全部测试 | `gradle --no-daemon --offline :app:testDebugUnitTest --tests 'com.mg4x.appbridge.launch.OpenAppGateTest' --tests 'com.mg4x.appbridge.launch.LaunchCoordinatorTest'` | `evidence/logs/test_01_openapp_gate.log`；`junit-targeted-01/`（2 个 XML） | `OpenAppGateTest` 11 + `LaunchCoordinatorTest` 4 = **15 项全通过**；`BUILD SUCCESSFUL in 38s` | `0` | **自动化测试（JVM/Robolectric 模拟）**；日志正文含命令与 `EXIT_CODE=0`；XML 时间 `16:29:57–16:30:01Z` |
| 2 | 四个入口及快捷方式测试 | `gradle --no-daemon --offline :app:testDebugUnitTest --tests 'com.mg4x.appbridge.launch.OpenAppEntryGateTest' --tests 'com.mg4x.appbridge.launch.OpenAppArchitectureTest'` | `evidence/logs/test_02_entries_shortcuts.log`；`junit-targeted-02/`（2 个 XML） | `OpenAppEntryGateTest` 6 + `OpenAppArchitectureTest` 7 = **13 项全通过**；`BUILD SUCCESSFUL in 39s` | `0` | **自动化测试（JVM/Robolectric 模拟）**；含 REVIEW-04 新增快捷方式入口用例；XML 时间 `16:30:40–16:30:41Z` |
| 3 | CHECK_APP 只读回归测试 | `gradle --no-daemon --offline :app:testDebugUnitTest --tests 'com.mg4x.appbridge.task.TaskEngineTest' --tests 'com.mg4x.appbridge.task.TaskValidatorTest' --tests 'com.mg4x.appbridge.security.SecureBridgeRequestGateTest' --tests 'com.mg4x.appbridge.launch.OpenAppEntryGateTest.checkAppTaskRemainsReadOnlyAndNeverStartsApplication'` | `evidence/logs/test_03_check_app_readonly.log`；`junit-targeted-03/`（4 个 XML） | `TaskEngineTest` 22 + `TaskValidatorTest` 5 + `SecureBridgeRequestGateTest` 7 + `OpenAppEntryGateTest` 单方法 1 = **35 项全通过**；`BUILD SUCCESSFUL in 37s` | `0` | **自动化测试（JVM/Robolectric 模拟）**；XML 时间 `16:31:25–16:31:29Z` |
| 4 | V2 外部调用方签名验证测试 | `gradle --no-daemon --offline :app:testDebugUnitTest --tests 'com.mg4x.appbridge.launch.CallerVerifierTest' --tests 'com.mg4x.appbridge.launch.CallerPolicyTest' --tests 'com.mg4x.appbridge.security.SecureBridgeRequestGateTest' --tests 'com.mg4x.appbridge.launch.OpenAppEntryGateTest.v2ExternalIntentOpenAppWithoutTrustedCallerIsDeniedAndDoesNotLaunch'` | `evidence/logs/test_04_v2_signing_verification.log`；`junit-targeted-04/`（4 个 XML） | `CallerVerifierTest` 5 + `CallerPolicyTest` 7 + `SecureBridgeRequestGateTest` 7 + `OpenAppEntryGateTest` 单方法 1 = **20 项全通过**；`BUILD SUCCESSFUL in 39s` | `0` | **自动化测试（JVM/Robolectric 模拟）**；仅覆盖逻辑/拒绝路径，**未验证真实 Android 11 `SigningDetails`/`hasSigningCertificate`**；XML 时间 `16:32:07–16:32:13Z` |
| 5 | CI 版本校验自动化测试 | `node --test tools/versioning.test.mjs`；另 `node tools/read-version.mjs`；`node tools/version-check.mjs .` | `evidence/logs/ci_version_node_tests.log`、`ci_version_read_version.log`、`ci_version_check.log` | Node 测试 **13 tests / 13 pass / 0 fail**；`read-version` 输出 `version_name=1.2.2`、`version_code=6`；`version-check` 输出含 `"ok": true`、`"mode": "debug-only"` | 三者均 `0` | **自动化测试（Node.js CLI）**；日志含命令与 `EXIT_CODE=0`；覆盖注释伪版本、重复版本、缺失版本、空匹配等（T01–T13）；日志未打印 Node 版本 |
| 6 | Debug 构建 | `gradle --no-daemon --offline :app:assembleDebug` | `evidence/logs/build_06_debug.log`；`evidence/debug_apk_sha256.txt`；`evidence/debug_apk_certs.txt` | `BUILD SUCCESSFUL in 47s`；生成 `app-debug.apk`：11,907,652 bytes，SHA-256 `454f0bfa7b84f04a4948c0649b355cea7de084f64bb7b9b8a84b4505f0ee4279`；证书 DN `CN=Android Debug`，证书 SHA-256 `148a7a04949ddc82c3094f8961a29114333cf01dc12fc87ff203876e1bd5f786` | `0` | **构建自动化验证**；本轮只读复核当前 APK 哈希、大小、证书与记录一致；Debug 签名非生产身份 |
| 7 | Release 无凭据 fail-closed 测试 | `env -u KEYSTORE_FILE -u KEYSTORE_PASSWORD -u KEY_ALIAS -u KEY_PASSWORD gradle --no-daemon --offline :app:assembleRelease` | `evidence/logs/build_07_release_no_creds.log`；`evidence/release_apk_absence.txt`（0 bytes，有意为空） | `BUILD FAILED in 1m 50s`；`Release signing is not configured. Missing/invalid: KEYSTORE_FILE, KEYSTORE_PASSWORD, KEY_ALIAS, KEY_PASSWORD`；未生成 Release APK | `1`（预期失败） | **负向构建测试（fail-closed）**；本轮只读复核 `app/build/outputs/apk/release` 文件数为 0 |
| 8 | 密钥材料路径扫描 | 原始日志未记录命令行（仅扫描输出文本） | `evidence/logs/scan_08_key_material_paths.log`（mtime `00:35:09`） | `tracked_key_material_match_count=0`；工作树无匹配；`tools/ci_keystore.sh`、`tools/gen_keystore.sh`、`signing/appbridge-release.p12` 均 `ABSENT`；历史路径 `NONE`；硬编码密码检查仅命中 `verify_project.mjs` 自身的断言字符串（非真实口令） | 原日志未记录退出码 | **静态检查（非运行测试）**；原日志缺显式命令/退出码；本轮对目标树/全历史只读路径扫描结果 `NONE`，独立静态复核可复现 |
| 9 | 工作流权限扫描 | 原始日志未记录命令行（仅扫描输出文本） | `evidence/logs/scan_09_workflow_permissions.log`（mtime `00:35:14`） | 唯一工作流 `.github/workflows/android-ci.yml`；`permissions: contents: read`；危险项 `contents: write`、`write-all`、`assembleRelease`、`action-gh-release`、`ci_keystore.sh`、`gen_keystore.sh`、`secrets.`、`PRIVATE KEY`、`p12`、`jks` 均为 `NONE`；actions 为 `@v4`/`@v3` 标签 | 原日志未记录退出码 | **静态检查（非运行测试）**；原日志缺显式命令/退出码；本轮只读复核目标树工作流第 11–12 行确为 `contents: read` |
| 10 | 完整生产代码调用路径扫描 | 原始日志未记录命令行（仅扫描输出文本） | `evidence/logs/scan_10_production_call_paths.log`（mtime `00:35:22`） | 生产 Kotlin 中 `LaunchCoordinator.submit`：`NONE`；`performApprovedLaunch` 仅 `OpenAppGate.kt:184`（定义在 `LaunchCoordinator.kt:42`）；`LaunchEngine.launch` 仅 `LaunchCoordinator.kt:70`；`startActivity` 共 7 处，唯一目标应用启动链为 `LaunchEngine.kt:131`（其余为设置/分享/恢复页面）；`OpenAppGateRuntime` 调用点 4 处（4 个入口覆盖） | 原日志未记录退出码 | **静态检查（非运行测试）**；原日志缺显式命令/退出码；本轮在目标分支上只读复核结果一致（见 `logs/code_evidence_scan.txt`） |

## 2. 原始测试计数交叉核对（JUnit XML）

本轮直接解析 REVIEW-04 归档 XML（未修改文件）：

| XML 组 | XML 文件数 | tests | failures | errors | skipped | 时间戳（UTC） |
|---|---:|---:|---:|---:|---:|---|
| `junit-full` | 19 | 160 | 0 | 0 | 0 | `2026-12-25T16:28:58Z` – `16:29:09Z` |
| `junit-targeted-01` | 2 | 15 | 0 | 0 | 0 | `16:29:57Z` – `16:30:01Z` |
| `junit-targeted-02` | 2 | 13 | 0 | 0 | 0 | `16:30:40Z` – `16:30:41Z` |
| `junit-targeted-03` | 4 | 35 | 0 | 0 | 0 | `16:31:25Z` – `16:31:29Z` |
| `junit-targeted-04` | 4 | 20 | 0 | 0 | 0 | `16:32:07Z` – `16:32:13Z` |

定向组内类/方法计数与日志、JUnit XML、审查报告一致；没有发现失败/跳过被隐藏或总数虚报。

## 3. 证据分类结论

- **实际执行（本轮 REVIEW-05）**：只读解析日志/XML、重算 APK 哈希、核对 `apksigner` 证书、只读静态复核目标分支；**未重跑** Gradle/Node 测试或构建，未安装 APK。
- **历史执行证据（REVIEW-04 归档）**：上表 Gradle 160、定向 15/13/35/20、Node 13/13、`verify_project` 195 PASS/0 FAIL、Debug 构建、Release 无凭据失败、三项静态扫描均有原始日志文件，且时间/工作树 tree 与提交 `25f47b3…` 对应。
- **模拟测试**：所有 Gradle 单元测试均为 JVM/Robolectric 仿真（部分 `@Config(sdk=[30])`），不能表述为真实 Android 11 运行测试。
- **静态检查（不是运行测试）**：`verify_project.mjs` 195 项、密钥路径扫描、工作流权限扫描、生产调用路径扫描。
- **未执行 / 未测试**：真实 Android 11 模拟器/设备上的 `SigningDetails` E2E、真实外部 APK 签名正反例、实际运行 `SecureBridgeActivity`/4 个入口的动态验证、MG4X 510 实车安装与运行、GitHub Actions job 步骤复现。
- **BLOCKED**：GitHub Actions runner/job/steps/日志缺失（仅失败结论可见）；PR #3 P12 远端删除未授权/未执行；真实 Android 11 `SigningDetails` E2E 因缺少授权执行环境/测试夹具执行而保持未闭环。

## 4. 可追溯性限制（不推测、不补造）

1. 原始日志正文未内嵌 `25f47b3…` SHA；归因依赖执行工作树 tree 与目标分支 tree 对象一致、提交时间早于日志、以及归档的 `integration_shas.txt`，不等同于第三方签名时间戳。
2. 三项静态扫描日志（`scan_08/09/10`）只有输出文本，未打印命令行、环境信息与退出码；因此这些历史运行的退出码无法从原日志直接核验；本轮已用等价只读扫描在目标分支上独立复核。
3. Node 日志未打印 Node 版本；不能从归档日志确认精确 Node 版本。
4. `verify_project` 195 项为静态检查断言，不是运行测试；其 `TOTAL 195 FAILED 0 FILES 119` 与目标树 119 文件一致。
5. Debug APK 为 `CN=Android Debug` 调试签名且 `versionName=1.2.2-debug`，不能用于生产或实车安装授权判断。

**C. 测试证据真实性：PASS（含上述追溯限制）。** 所有要求核对的测试/构建/扫描项均有归档原始日志，运行型测试有命令与退出码，计数与 JUnit XML 一致，Debug APK 哈希与证书可重验，Release 无凭据按预期失败且无 APK；同时明确保留“非真实 Android 11 运行测试、静态扫描日志缺命令/退出码、日志无内嵌提交 SHA”的限制。