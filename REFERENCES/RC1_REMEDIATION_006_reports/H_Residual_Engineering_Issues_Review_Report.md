# H. 005 残余工程问题复核报告（006）

**状态：逐项复核完成 PASS；其中 AiResponse 公开构造器已关闭 PASS；Sherpa 半构造 native 清理 BLOCKED/NOT_TESTED；ABI 真机行为 NOT_TESTED；Endpoint path 保留为开放残余（P3）；Windows open-fd 平台差异已在 Windows 验证 PASS（平台语义保留）。**  
**边界：本报告只做代码/测试复核，不修改 005 修复分支；不把 JVM 假后端/静态检查表述为真实 native/真机运行。**

## H-1 逐项复核（任务指定 5 项）

### H-1-1 AiResponse public 构造器状态伪造风险

- **风险等级**：P2（005 开放；006 已修复公开构造器路径，残余 P3 同包反射/可信边界）。
- **复现条件（005）**：任意同进程代码可 `new AiResponse(REAL_MODEL, ...)` 或调用 public 构造器伪造 REAL_MODEL；`isRealModel()` 仅看状态和文本，不验证来源。
- **006 修复**：
  - `AiResponse` 构造器改为 package-private，并禁止直接构造 `REAL_MODEL`；
  - public `AiResponse.of(...)` 对 `REAL_MODEL` 抛 `IllegalArgumentException`；
  - 新增 package-private `AiResponse.realModel(...)` 作为唯一 REAL_MODEL 工厂，要求 `text`、`requestId`、`responseRequestId`、`responseSha256` 非空且 `environment != UNKNOWN`；
  - `isRealModel()` 与 `isOk()` 对 REAL_MODEL 必须同时满足 `gatewayVerifiedReal` 且证据完整；
  - `OpenAiCompatAiGateway` REAL 路径改用 `AiResponse.realModel(...)`；`CopilotCoreTest` 改用 `AiResponse.of(...)`。
- **是否可利用**：跨包/正常 public API 路径已不可利用（006 前可利用）。同一 `com.mg4x.copilot.gateway` 包内代码若已有任意代码执行，可调用 package-private 工厂；同进程不可信代码不在此 API 隔离威胁模型内，属残余 P3（生产前可考虑模块隔离/内部 token）。
- **修复方案**：已完成上述代码；残余如需进一步关闭，可把 `realModel` 放入内部包并限制可见性，或引入不可伪造 capability 对象并在 Gateway 内部持有。
- **测试证据**：`GatewaySecurityTest` 新增 3 项——raw 构造 REAL 拒绝、public `of(REAL)` 拒绝、`realModel` 缺证据拒绝；JVM 全量 223/223 通过（`logs/20_junit_all_006.log`），gateway 16 项通过。
- **是否影响发布准入**：不阻塞发布准入；残余 P3 记为 J 问题 006-P2-14。

### H-1-2 Sherpa 半构造 native 对象清理风险

- **风险等级**：P1（发布/ARM64 准入阻塞项，属 native 未验证风险，不是已证实泄漏）。
- **复现条件**：`OnlineRecognizer` 构造中途失败（native 内部部分分配后抛异常）；Java 无对象引用可调用其 `release()`；后续若继续 decode/重试可能触发未定义 native 状态。
- **006/005 现状**：Java 状态机保证初始化失败时 fail-closed（不重试、不 decode、清理可获得引用，显式重试需确认 cleanup 成功）；`AndroidSherpaBackend` 调 native 构造失败后不持有半构造对象。JVM 测试只用 `FakeBackend` 验证状态机与引用计数，**未证明 native 侧 `OnlineRecognizer` 半构造分配被释放**。
- **是否可利用**：可能导致 native 内存泄漏或后续 native 崩溃（拒绝服务），不具备直接代码执行证据；需真实 ARM64 设备用原生库+异常注入/资源监控验证。
- **修复方案**：短期维持 fail-closed + 禁止重试/后续 decode；中期修改/封装 sherpa-onnx native 构造路径（上游补丁：构造异常路径在 native 内释放半构造资源；或 Java 侧改用工厂 native 方法保证原子成功/失败），并加入真实设备异常路径测试。
- **测试证据**：`SherpaLifecycleEngineTest` 18 项 JVM 测试（含 `finishExceptionStillReleasesStreamAndPreservesOriginalException`、`releaseWaitsForInFlightDecodeThenReleasesOnce`、`releaseRejectsConcurrentOpenSessionAndNeverLeaksStream`、`initializeFailureNeverAutoRetriesAndExplicitRetryNeedsConfirmedCleanup`、`initCleanupReleaseFailureBlocksExplicitRetry` 等）；VM 223/223。**native 运行验证：NOT_TESTED（无真实 ARM64 设备）。**
- **是否影响发布准入**：影响 ARM64 准入门槛（真实 native 验证/异常恢复须通过）；不因该风险将 JVM 状态机测试标为 native 释放成功。

### H-1-3 ABI 真机属性与反射行为

- **风险等级**：P1/P2（准入阻塞，验证缺口）。
- **复现条件**：真实 ROM 的 `Build.SUPPORTED_ABIS`、`SystemProperties` 隐藏 API 反射（`ro.product.cpu.abilist`/`ro.dalvik.vm.native.bridge` 等）返回空值/异常/受限；或厂商 ROM 通过 native bridge 翻译非 arm64 ABI，导致静态策略与实际加载 ABI 不一致。
- **现状**：`AbiPolicy.evaluate` fail-closed：仅当 ABI 列表首项/兼容规则确定是支持的 arm64 且无未识别 native bridge 才允许；空列表、未知 ABI、未知 bridge 返回拒绝；`AndroidSherpaBackend.create` 在创建 native backend 前做 preflight，拒绝后不创建 native stream，也不进入 native decode。JVM 测试覆盖策略矩阵与拒绝路径；`SystemProperties` 反射在真实 Android 的可见性/行为未测试。
- **是否可利用**：策略失败为拒绝服务（可用性影响），不会静默加载错误 native 库；在真实设备未见验证，因此不能排除误拒或 ROM 兼容问题。
- **修复方案**：真实 ARM64 设备采集 `Build.SUPPORTED_ABIS`、`ApplicationInfo.primaryCpuAbi`、`ro.product.cpu.abilist*`、`ro.dalvik.vm.native.bridge`、实际加载 `.so` 的 `maps`；在设备测试中验证允许/拒绝矩阵；若 ROM 隐藏 API 受限，改用公开 `Build.SUPPORTED_ABIS` + `ApplicationInfo` 主逻辑并保留保守 fallback。
- **测试证据**：`SherpaLifecycleEngineTest`：`abiPreflightFailsClosedWithoutCreatingBackendOrStreams`、`abiPolicyMatrix`；JVM 223/223。真机行为：**NOT_TESTED**。
- **是否影响发布准入**：影响 ARM64 准入（第 6/7 项）；静态 JVM 证据不足以替代真机。

### H-1-4 Endpoint URL path 保留行为

- **风险等级**：P3（设计取舍/文档化残余）。
- **复现条件**：Endpoint URL 把敏感凭证/token 放在 path（例如 `https://host/v1/<token>/chat`）而非 userinfo/query/header；`EndpointPolicy.sanitizeForDisplay` 会输出完整 path。
- **现状**：`sanitizeForDisplay` 丢弃 userinfo、query、fragment，但**保留 path** 用于可诊断的 endpoint 显示；Gateway 日志与错误信息通过该函数脱敏；配置导出同样走脱敏。`Redaction` 对已知敏感模式（userinfo、api key 等）处理；若用户把密钥编码在 path，显示/日志仍可能包含。
- **是否可利用**：需要用户/配置错误地把凭证放入 path；同进程或日志读取者可获取该 path。正常 API Key 放 header/userinfo/query 的路径已覆盖；属配置卫生/残余显示面。
- **修复方案**：在 Gateway 配置规范中明确禁止在 path 放凭证；可选下一版对匹配长随机串/常见 key 前缀的 path 段做掩码（注意不能破坏正常端点可诊断性），并增加测试。
- **测试证据**：`GatewaySecurityTest`/`EndpointPolicyTest` 覆盖 userinfo（明文/编码/非法）、query、fragment、日志、配置导出、错误消息脱敏（JVM 通过，纳入 223 项 JVM 全量）；path 保留行为由现有测试固定为设计行为。
- **是否影响发布准入**：不阻塞发布准入（P3）；需在安全说明/配置文档中标注。

### H-1-5 Windows open-fd 测试平台差异

- **风险等级**：P3（平台语义差异，006 已在 Windows 验证）。
- **复现条件**：POSIX 上可 `unlink`/`replace` 已打开文件的路径，测试验证 fd 仍指向旧字节；Windows 上已打开文件默认阻止删除/替换，原 POSIX 替换断言不适用。
- **006 状态**：`test_governance.py` 在 Windows 上保留句柄存在/内容检查并跳过 POSIX 替换断言；006 在 Windows 实跑 **22/22 PASS**；`windows_instance_validation_006.py` 中 `runtime_serve_uses_verified_fd_and_detects_tamper` 进一步在 Windows 验证：篡改路径 APK 后新的 serve 被拒（`serve_refused`），已打开 fd 仍读取原字节。
- **是否可利用**：Windows 下无法通过替换已打开路径进行 TOCTOU；新的 serve/重启会重新校验路径哈希并拒绝。POSIX 语义已在 005 测试；平台差异不构成漏洞，但跨平台测试断言不同需持续记录。
- **修复方案**：保持平台条件断言，增加 Windows 句柄语义专用测试（006 已做）；发布文档注明 OS 语义差异；若未来部署到 POSIX，保留 POSIX 替换断言。
- **测试证据**：`logs/44_windows_006_governance_005_regression.log`（22/22）、`logs/42_windows_006_isolated_validation.log`（27/27）及 `instance_006_validation_summary_006.json` 中 open-fd 检查。
- **是否影响发布准入**：不阻塞；P3 平台说明。

## H-2 005 其他开放/残余项在 006 的状态对照

| 005 编号 | 内容 | 006 状态 | 证据/说明 |
|---|---|---|---|
| O-1 | 外部独立审查未签 | **BLOCKED/NOT_SIGNED** | D 报告；仍为 P0 |
| O-2 | Windows 现场未治理旧版 | **FAIL（现场仍未治理）/ 只读调查 PASS** | B、C；仍为 P0；006 未部署 |
| O-3 | 生产信任根未建立 | **NOT_CONFIGURED（设计/隔离测试 PASS/SIMULATED）** | E；仍 P1 |
| O-4 | 本地 `.head` 回放局限 | **SIMULATED（接口/模拟测试 PASS）；真实服务 NOT_CONFIGURED** | F；仍 P1；另见默认 opt-in 风险 |
| O-5 | 16KB 与正式签名未接 CI | **test 模式 SIMULATED PASS；production NOT_CONFIGURED 阻断** | G；自动化已接入，生产签名未配置 |
| O-6 | ARM64 条件 6–8 未满足 | **BLOCKED / NOT_TESTED** | I；仍 P1 |
| O-7 | Sherpa 半构造 native 清理 | **BLOCKED/NOT_TESTED（JVM 状态机 PASS）** | H-1-2；仍 P1/P2 |
| O-8 | AiResponse public 构造器 | **PASS（006 修复）**，同包残余 P3 | H-1-1 |
| O-9 | Endpoint path 保留/Keystore 真机 | path 残余 **PASS（设计记录）/P3**；Android Keystore 真机 **NOT_TESTED** | H-1-4；无真机 instrumentation |
| O-10 | ABI 真机行为未验证 | **NOT_TESTED** | H-1-3 |
| O-11 | Sherpa release 失败后不幂等重试 | **保留设计（fail-closed，不盲重试）；真机 NOT_TESTED** | H-1-2；J P2/P3 |
| O-12 | 审计/清单/规则文件主机权限依赖 | **FAIL（现场 ACL 仍宽）** | B-6；现场 `CodexSandboxUsers` Modify；J P1 |
| O-13 | 私钥路径检查只覆盖仓库布局 | **保留 P3**；生产由 HSM/主机隔离替代 | `authorize_release.py`；E |
| O-14 | SERVABLE_STATES 含 CANDIDATE 的策略取舍 | **保留设计（由签名授权决定，不信任 manifest APPROVED）** | `governance.py:43`；P3 文档项 |
| O-15 | Windows open-fd 平台差异 | **PASS（Windows 实测 22/22 + 隔离 runtime 检查）；平台语义记录 P3** | H-1-5 |
| O-16 | 16KB 签名说明差异（+3 META-INF v1 条目） | **PASS（已复现并记录）** | G-5；21→24 条目；verify v1=False/v2=True/v3=True |
| O-17 | 构建仅 arm64-v8a 4 个 `.so` vs RC1 16 `.so` | **保留 P3（需目标设备范围确认）** | G-3；J P3 |
| O-18 | 现场存在 TLS MITM 代理证书私钥 `certs/keys` | **未处理（P2）**；006 仅只读枚举未读取内容 | B 调查记录 `certs/keys/*.key.pem` 为 `NOT_READ_KEYSTORE_AREA`；J P2 |
| O-19 | T3/T4/T5、车辆控制、RC4、发布、轮换、现场部署 | **按禁止事项未执行 PASS（合规）** | A、B、G |

## H-3 结论

- 005 残余项中，`AiResponse` 公开构造器已由 006 代码+3 项新增测试关闭；Windows open-fd 与 16KB 签名条目差异已实测记录。
- Sherpa 半构造 native 清理、ABI 真机行为、Android Keystore 真机、真实设备语音闭环仍为 **BLOCKED/NOT_TESTED**；Endpoint path 保留为 P3 设计残余；现场主机 ACL/外部修改风险仍 **FAIL/P0-P1**。
- 未删除或弱化任何 005 测试断言；JVM 全量保持 223 项（005 为 220 项，+3 项 Gateway 006 测试）。
