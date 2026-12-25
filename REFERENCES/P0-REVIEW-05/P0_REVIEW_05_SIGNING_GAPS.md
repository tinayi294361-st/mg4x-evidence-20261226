# P0_REVIEW_05_SIGNING_GAPS

- 任务：`MG4X-APPBRIDGE-P0-REVIEW-05`（只读核验）
- 核验对象：`review-04/integrated` @ `25f47b31bd9fa8ae21a36cae78883f4e7b2b09e9`
- 安全边界：本轮不修改任何代码、不生成/读取/轮换密钥、不读取或传播 P12 内容、不执行 Push/Merge/删除；仅使用 GitHub MCP 目录元数据字段（`type/name/path/size/sha`）核验远端状态。
- 原始证据：`P0-REVIEW-05/logs/code_evidence_snippets_2.txt`、`logs/code_evidence_scan.txt`、`evidence/github_remote_evidence_v5.json`

## 1. V2 SigningDetails 相关实现（静态核验）

V2 外部入口调用链：`SecureBridgeActivity.onCreate`（`app/src/main/kotlin/com/mg4x/appbridge/bridge/SecureBridgeActivity.kt:74–L165`）。

| 环节 | 位置 | 实现事实 |
|---|---|---|
| 调用方来源 | `SecureBridgeActivity.kt:81` | `caller = callingActivity?.packageName ?: callingPackage`（取系统 API，不接受 Intent 自带 `source` 冒充包名） |
| 调用方识别 | `CallerVerifier.kt:61–L78` `identify(callingPackage)` | 空 caller/未受信走 `CallerPolicy.evaluate`；外部受信包调用 `hasSigningCertificate(callingPackage, expected)`；返回 `verified/kind/detail/certificateSha256` |
| 受信清单 | `CallerVerifier.kt:21–L24` | `TrustedCallers` 从私有 `SharedPreferences("trusted_callers")` 读取包名→证书 SHA-256；未注入时无外部信任条目 |
| 系统签名校验 | `CallerVerifier.kt:81–L86` `hasSigningCertificate` | 将 64 位 hex 严格转 32 字节后调用 `pm.hasSigningCertificate(packageName, bytes, PackageManager.CERT_INPUT_SHA256)`；hex 非法或任何异常返回 `false`（fail-closed） |
| 当前安装证书摘要 | `CallerVerifier.kt:89–L101` `certificateSha256` | `getPackageInfo(packageName, GET_SIGNING_CERTIFICATES).signingInfo` → `apkContentsSigners?.firstOrNull() ?: signingCertificateHistory?.lastOrNull()` → 对证书字节做 SHA-256，输出小写 hex；异常返回 `null` |
| 纯策略判定 | `CallerPolicy.kt:23–L44` | 空包名拒绝；自身包名 `internal` 通过；外部包必须命中受信表且实际证书 SHA-256 与受信值忽略大小写相等，否则拒绝 |
| V2 请求门 | `SecureBridgeActivity.kt:92–L102`、`SecureBridgeRequestGate.kt:25–L55` | 先 `CallerVerifier.identify` + `CapabilityPermissionRegistry.find`，再 `SecureBridgeRequestGate.evaluate`：要求 caller 已验签、grant 存在且包名一致、`certificateSha256` 为合法 64 位 hex 且与 grant 绑定值一致（否则 `CALLER_CERTIFICATE_MISMATCH`）；随后 `RequestValidator`（协议版本 2、时间窗/TTL 等）、`PermissionPolicy`；仅允许 `OPEN_APP` 与只读 `CHECK_APP`，其他动作 `ACTION_NOT_IMPLEMENTED` |
| 进入统一门禁 | `SecureBridgeActivity.kt:116–L121` | `Operation.OPEN_APP -> OpenAppGateRuntime.get(applicationContext).request(...)`；未跳过统一门禁 |

静态核验未发现签名校验被关闭或存在生产旁路：`CallerVerifier` 对缺失/异常证书 fail-closed；`SecureBridgeRequestGate` 对未授权/证书不匹配 fail-closed；`OpenAppGate` 在调用方校验通过后仍要求车辆安全上下文，生产 provider 为空，最终仍 `BLOCKED`。

## 2. 当前测试覆盖与未闭环缺口

### 2.1 已执行的测试（REVIEW-04 归档，JVM/Robolectric 模拟）

`P0-REVIEW-04/evidence/logs/test_04_v2_signing_verification.log`：

- 命令：`gradle --no-daemon --offline :app:testDebugUnitTest --tests 'com.mg4x.appbridge.launch.CallerVerifierTest' --tests 'com.mg4x.appbridge.launch.CallerPolicyTest' --tests 'com.mg4x.appbridge.security.SecureBridgeRequestGateTest' --tests 'com.mg4x.appbridge.launch.OpenAppEntryGateTest.v2ExternalIntentOpenAppWithoutTrustedCallerIsDeniedAndDoesNotLaunch'`
- 结果：20 tests，0 failures/errors/skipped，退出码 `0`
- 覆盖范围：
  - `CallerVerifierTest` 5：受信包未安装/证书不匹配/异常路径等拒绝逻辑
  - `CallerPolicyTest` 7：空 caller、自身包、未受信、证书缺失/不匹配、hex 校验等纯策略
  - `SecureBridgeRequestGateTest` 7：未验证 caller、grant 缺失/包名不匹配、证书不匹配、请求过期/非法、操作允许列表等
  - `OpenAppEntryGateTest` 1：V2 外部 Intent 无可信调用方时拒绝且不启动目标

### 2.2 缺口（为什么不能判定通过）

1. **真实 Android 11 运行时未验证**：上述测试全部是 JVM/Robolectric 单元测试（`CallerVerifierTest`、`OpenAppEntryGateTest` 使用 `@RunWith(RobolectricTestRunner::class)` + `@Config(sdk = [30])`）；Robolectric 4.11.1（SDK 30）沙箱缺少 `android.content.pm.SigningDetails`，无法构造真实 `PackageInfo.signingInfo` 验证系统 `PackageManager.hasSigningCertificate` 的正例行为。
2. **无 instrumentation/androidTest**：目标分支没有任何 `androidTest` / instrumentation 测试文件（`git ls-tree -r --name-only review-04/integrated | grep -Ei 'androidTest|instrumentation'` 结果 `NONE`）。
3. **未在 Android 11 模拟器或真实设备运行**：`emulator -list-avds` 曾有 AVD `mg4x_api30`，但 REVIEW-04 仅提出方案、未启动模拟器、未安装测试 APK、未执行任何用例；本轮 REVIEW-05 只读核验，同样未执行。
4. **生产调试签名不能代替生产身份**：当前 Debug APK 使用 `CN=Android Debug` 调试证书，版本 `1.2.2-debug`（applicationId `com.mg4x.appbridge.debug`）。它只能用于隔离测试环境验证逻辑，不能证明 MG4X 510 生产包名/签名身份兼容性。
5. **存量结论**：仍无法证明真实 Android 11 系统上 `apkContentsSigners` / `signingCertificateHistory` 读取路径及 `hasSigningCertificate(pkg, bytes, CERT_INPUT_SHA256)` 的正反例全部按预期工作；因此 **E. SigningDetails 缺口：BLOCKED（未闭环）**。本缺口是未执行真实 E2E，不是已发现生产代码失败；不得用降低校验标准的方式绕过。

## 3. 可执行的端到端验证方法（真实 Android 11 SigningDetails）

> 以下为后续获得授权的执行方案，本轮**未执行**；不关闭签名检查、不伪造系统对象/生产身份、不修改生产代码。更完整夹具代码见 `P0-REVIEW-04/V2_SIGNING_DETAILS_E2E_PLAN.md`，本轮核对其步骤可执行并收敛如下。

### 3.1 前置条件

- 干净 Android 11（API 30）x86_64 AVD `mg4x_api30` 或无生产数据的 Android 11 测试设备；**不使用 MG4X 510 实车**，不安装车机 APK。
- JDK 17、Android SDK `platforms;android-33` / `build-tools;34.0.0`、Gradle 8.2（与整合树一致）。
- 被测 Debug APK 必须由提交 `25f47b31bd9fa8ae21a36cae78883f4e7b2b09e9` 构建（`app-debug.apk`，SHA-256 `454f0bfa7b84f04a4948c0649b355cea7de084f64bb7b9b8a84b4505f0ee4279`，包名 `com.mg4x.appbridge.debug`，V2 组件 `com.mg4x.appbridge.debug/com.mg4x.appbridge.bridge.SecureBridgeActivity`）。
- 由验收人提供/批准的测试签名证书 A、B（仅用于临时测试 APK；严禁使用已泄露的 `signing/appbridge-release.p12`、历史 Release 身份或真实车机应用包名；测试密钥材料不入库、不上传、不打印内容）。

### 3.2 测试夹具（仓库外 `/tmp/...`，不进入生产 APK）

- `review04.caller.trusted`：签名证书 A，导出 `ProbeActivity`，接收 `reqId/action/issuedAt/expiresAt` 后由**外部 App 自己**构造 V2 Intent 调用 `startActivityForResult(intent, 1001)` 指向 Debug 的 `SecureBridgeActivity`，将结果写入私有 `files/last_result.txt` 并打日志 `MG4X_V2_E2E`。
- `review04.caller.rogue`：同代码，不同包名，签名证书 B。
- `review04.caller.target`：探针目标 APK，`onCreate` 写日志 `MG4X_TARGET_PROBE: TARGET_LAUNCHED`，用于证明拒绝/只读用例没有启动目标。
- 测试受信清单/授权注入仅通过独立测试分支的 `androidTest` setup 写入 Debug 私有 `SharedPreferences`（`TrustedCallers` / `CapabilityPermissionRegistry`）或在隔离测试环境中等价注入；禁止在生产 `app/src/main` 加入绕过开关。

### 3.3 执行步骤

1. 启动干净模拟器：`emulator -avd mg4x_api30 -no-window -no-audio -no-boot-anim -no-snapshot -gpu swiftshader_indirect`，等待 `sys.boot_completed=1`；可选 `-wipe-data`。
2. 安装 Debug APK 与三个夹具 APK（`adb install -r`）；用 `apksigner verify --print-certs` 记录测试证书 A/B 与 Debug APK 证书摘要（只记录证书摘要，不导出密钥）。
3. 对每个用例先清空受信/授权，再按用例表注入，然后由夹具 `ProbeActivity` 发起请求；不得用 `adb shell am start` 直接启动 `SecureBridgeActivity` 冒充外部调用方（其 calling package 会变成 shell）。
4. 每个用例收集：`adb shell "run-as review04.caller.trusted cat files/last_result.txt"`；`adb logcat -d -s MG4X_V2_E2E:I MG4X_TARGET_PROBE:I`；必要时 `uiautomator dump`/截屏。用例间执行 `adb shell am force-stop com.mg4x.appbridge.debug` 并清空应用数据。

### 3.4 断言矩阵

| 用例 | 信任/授权配置 | 实际签名调用方 | 期望结果（`state / reason`） | 证明点 |
|---|---|---|---|---|
| 1 正例 OPEN_APP | trust(trusted=A)，grant(A, OPEN_APP) | 证书 A | `BLOCKED / VEHICLE_CONTEXT_UNVERIFIED`，且无 `TARGET_LAUNCHED` | 真实 Android 11 `SigningInfo`/`hasSigningCertificate` 正例通过；V2 准入后进入统一门禁，生产无 provider 仍拒绝启动 |
| 2 未受信包 | 空信任/空授权 | 证书 A 或 B 未登记包 | `FAILED / UNAUTHORIZED`，无 `TARGET_LAUNCHED` | 未受信外部包被拒绝，不能靠包名冒充 |
| 3 受信证书不匹配 | trust(trusted=A)，无/任意 grant | 同包名实际签发 B | `FAILED / UNAUTHORIZED`，无 `TARGET_LAUNCHED` | 真实系统 `hasSigningCertificate(pkg, shaA, CERT_INPUT_SHA256)` 返回 false |
| 4 授权证书不匹配 | trust(rogue=B)，grant 证书 A | 证书 B | `FAILED / CALLER_CERTIFICATE_MISMATCH`，无 `TARGET_LAUNCHED` | 验签通过后仍校验 grant 证书绑定 |
| 5 缺授权 | trust(trusted=A)，无 grant | 证书 A | `FAILED / CALLER_NOT_AUTHORIZED`，无 `TARGET_LAUNCHED` | 合法签名不等于默认授权 |
| 6 请求过期 | trust/grant 正常，`expiresAt <= now` | 证书 A | `FAILED / REQUEST_EXPIRED`（或对应校验错误码），无 `TARGET_LAUNCHED` | 时间窗 fail-closed |
| 7 CHECK_APP 只读正例 | trust/grant(A, CHECK_APP)，目标探针已安装 | 证书 A | `CHECKED / OK`，且无 `TARGET_LAUNCHED` | 验签准入后只走 `TaskEngine → inspect`，不启动目标应用 |
| 8 重复 requestId（可选） | 同用例 1，重复 reqId | 证书 A | 第二次返回缓存/拒绝重放，不新增启动 | 去重持久化在真实系统链上的行为 |

### 3.5 通过标准与失败处理

- 通过标准：必测用例返回与矩阵完全一致；所有拒绝/只读用例 `MG4X_TARGET_PROBE` 无 `TARGET_LAUNCHED`；无崩溃；日志无签名降级/关闭门禁开关。
- 归档：每个用例保存原始 `last_result.txt`、logcat、证书摘要、APK 版本/签名摘要、模拟器镜像/API 版本；执行后 `adb emu kill` 或删除 AVD userdata，避免测试信任残留。
- 失败处理：若正例返回 `UNAUTHORIZED`，检查 callingPackage 是否确实由 `startActivityForResult` 传入、受信证书 SHA-256 字节/大小写、组件是否指向 Debug；只能修测试夹具/环境，**禁止**通过关闭 `hasSigningCertificate`、反射伪造 `SigningDetails`、写死白名单绕过、使用生产证书或安装到实车来“修复”。
- 本轮状态：**未执行**。需要单独的测试环境/证书授权与执行许可后才能关闭 E 项。

## 4. PR #3 P12 远端跟踪状态与安全删除前置信息

### 4.1 本轮只读元数据核验（2026-12-26 00:52:31 +08:00）

| 项目 | 结果 | 来源 |
|---|---|---|
| 仓库 | `tinayi294361-st/mg4x-appbridge` | GitHub MCP |
| PR #3 | `open`、`draft=true`、`merged=false`；head `feature/mg4x-crash-sentinel-v1` @ `fafbad82bcdd9aa2c8297990fc58bdea5b17e6cd`；base `main` @ `587d04834297e35262a379e3716561348e69cc41`；changed_files=35 | `pull_request_read(method=get)` |
| PR #3 head `signing/` 元数据 | `type=file`，`path=signing/appbridge-release.p12`，`size=2702` bytes，blob `sha=40b2ddd379bdb278930fd52f04c179660fb6b471` | `get_file_contents(path="signing", ref="refs/pull/3/head", fields=[...])` |
| PR #3 head 跟踪状态 | **tracked**：该路径存在于 PR #3 head 的 Git 提交 tree 中（带 Git blob sha）；`signing/` 未出现在该 PR 相对 base 的 35 个 changed files 中（REVIEW-04 归档 `get_files` 证据），说明其继承自 base `main` | 目录元数据 + REVIEW-04 归档变更文件名 |
| `main` 跟踪状态（补充发现） | `ref main` 下 `signing/` 同样返回 `signing/appbridge-release.p12`、`size=2702`、`sha=40b2ddd379bdb278930fd52f04c179660fb6b471` → **`main` 也跟踪同一 P12 blob** | `get_file_contents(path="signing", ref="main", fields=[...])` |
| 本地整合分支 | `review-04/integrated` tree 及全部提交历史无 `signing/` 或密钥扩展名路径（只按路径名扫描） | `logs/independent_static_crosschecks.txt` |
| 安全边界 | 本次只请求目录元数据 `type/name/path/size/sha`；未读取、下载、打印、复制或上传 P12 内容；未执行删除/Push | 本轮操作记录 |

`main` 也跟踪同一 blob 是 REVIEW-05 的补充核验结论：只删除 PR #3 分支树中的文件不足以让默认分支脱离该 P12；清理计划必须同时覆盖 `main`（或通过经过审查的合并/独立提交使默认分支 tree 不再包含该路径），且不能改变“旧签名身份已泄露、不得继续使用”的风险判断。

### 4.2 安全删除前置约束（未来授权后执行，本轮仅计划）

1. **必须先获得显式人工授权**：单独授权写操作/Push 或 GitHub 文件删除；本轮禁止 Push、Merge、删除、生成/上传/轮换密钥。
2. **元数据前置校验**：删除前重新读取目录元数据，确认路径 `signing/appbridge-release.p12`、大小 `2702`、blob SHA `40b2ddd379bdb278930fd52f04c179660fb6b471` 与记录一致；如不一致立即停止并上报，不读取内容。
3. **无内容物化操作**：仅用 `git ls-tree`、`git update-index --force-remove`、`git write-tree`、`git commit-tree`、`git diff-tree --name-only` 等 tree/index 元数据操作，或通过 GitHub API 只删除路径；克隆使用 `--no-checkout --filter=blob:none` 避免把 P12 blob 落盘/检出。禁止 `cat-file -p`、`git show`、`git checkout`、`git archive` 触及该 blob。
4. **覆盖范围需含默认分支**：PR #3 head 与 `main` 当前均跟踪同一 blob；至少准备两处独立、可审计的删除变更（默认分支、PR #3 分支）或明确安排以 PR #3 删除提交经审查合并更新 `main`，并核验两处新 tree 均无 `signing/` 路径；不得因为 PR #3 删除而误报 `main` 已清理。
5. **删除后验证**：记录旧 head `fafbad82...`、默认分支基线 `587d0483...`、新提交 SHA/新 tree；用只读目录接口确认 `signing/` 目录不再返回该文件/返回 404；`git diff-tree --name-only` 仅显示 `D signing/appbridge-release.p12`；新 tree 仅路径名扫描无 `signing/`/密钥扩展名；不保存内容。
6. **历史残留与密钥状态**：从当前 tree 删除不等于清除 Git 历史；旧 blob `40b2ddd...` 仍存在于旧提交、缓存、fork、旧制品等。该 P12 必须继续视为已泄露身份并禁止用于生产/测试；轮换密钥、历史重写/BFG/filter-repo、清理缓存与通知相关方需另行授权与人工审查。
7. **失败处理**：任何元数据不一致、意外内容输出、非预期 diff/路径、权限不足或 CI 失败都应停止操作、不 Push、不重试盲删，并保留只读日志上报。

### 4.3 状态判定

- **E. SigningDetails 缺口：BLOCKED**（真实 Android 11 E2E 未执行，无法判定通过；生产代码未关闭校验，有可执行方案）。
- **F. P12 远端状态：FAIL（治理未闭环）**（元数据核验本身完成且可复现：PR #3 head 与 `main` 均 tracked 同一 P12 blob；本轮禁止写操作，未删除；按安全关闭标准计 FAIL，不是证据缺失）。