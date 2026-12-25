# E. Gateway REAL_MODEL 真实性修复报告（MG4X-RC1-REMEDIATION-005）

- **状态：修复完成；JVM 测试通过（真实 HTTPS 本地测试服务 + 自定义 TLS 测试套件），不等于真实公网模型/车机验证。**
- 对应提交：`feature/rc1-remediation-005` @ `d2d496c62e7e53bcc60aa769e40d3b454fa8e366`
- 涉及文件：`copilot-core/.../gateway/OpenAiCompatAiGateway.java`、`OpenAiCompatTransport.java`、`GatewayTransport.java`、`AiResponse.java`、`GatewayConfig.java`、`OpenAiCompatClient.java`、`GatewaySecurityTest.java`、`CopilotCoreTest.java`

## E-1. 004 遗留问题与修复目标

004 遗留 H1：自定义/伪 transport 只要自报 `REAL` 就可能被 Gateway 接受为 `REAL_MODEL`；真实模型响应缺少可追溯证据；`NOT_CONFIGURED`/`SIMULATED` 状态隔离不完整。005 要求：**只有通过真实受控 HTTPS transport 完成真实请求且带可追溯证据的响应才能产生 `REAL_MODEL`；fake transport 自声明无效；SIMULATED 与 NOT_CONFIGURED 明确隔离。**

## E-2. 实现要点

### E-2-1. 状态判定（`OpenAiCompatAiGateway`）

- 仅在同时满足以下条件时才产出 `REAL_MODEL`：
  1. 配置的 transport 是 `OpenAiCompatTransport` 实例（不是任意自定义 `GatewayTransport`）；
  2. transport 的 `kind() == REAL`；
  3. `AiResult.hasTraceableEvidence()` 为 true（响应带有真实请求证据字段）。
- 自定义 transport 即使在 `kind()` 中自声明 `REAL`，Gateway 也降级为 `FAKE_TRANSPORT`（测试 `fakeAndSimulatedTransportsAreNeverRealModel`）。
- `SIMULATED` 单独归为 `SIMULATED`，不会与 `REAL_MODEL` 混淆。
- 未配置（缺少 endpoint/apiKey/model 等）返回 `NOT_CONFIGURED`，**不发任何请求**（测试 `notConfiguredNeverCallsTransport`）。
- 配置非法（如非法 endpoint）返回明确配置错误状态，不发送请求。
- `REAL_MODEL` 响应保留可追溯字段：`requestId`、`responseRequestId`、`responseSha256`（响应内容字节 SHA-256）、`httpStatus`、`environment`（`PRODUCTION`/`TEST`）。
- 空响应文本/空内容不冒充成功，返回 `MODEL_ERROR`。
- 既有错误分类保留并强化：认证失败、模型错误、网络/TLS 错误均有类型化状态并脱敏（见 F 报告）。

### E-2-2. 真实 transport 与 TLS 约束（`OpenAiCompatTransport` / `EndpointPolicy`）

- `OpenAiCompatTransport` 构造时调用 `EndpointPolicy.validate()`，强制 HTTPS；`http://` 被拒绝且不会发起网络请求。
- 生产环境不允许自定义 `SSLSocketFactory`；自定义 TLS 工厂（测试 CA/本地服务）强制标记 `environment=TEST`，且禁止 `PRODUCTION` 模式使用。
- 默认生产 transport 使用系统默认 TLS trust manager，不跳过证书校验，不做 TLS 降级。
- `OpenAiCompatClient` 每次请求生成 UUID `requestId` 并发送 `X-Request-Id`；捕获服务端响应 `requestId`、HTTP 状态码、响应体字节 SHA-256 和字节数作为证据；`setInstanceFollowRedirects(false)` 阻止 HTTP 重定向降级（`https -> http` 不跟随）。
- HTTPS 地址中的 `userinfo`（用户名/密码）在诊断、导出和错误中脱敏（详见 F 报告）。

### E-2-3. 证据可追溯性

`AiResult`/`StreamResult` 通过包内可见的 `verifiedReal(requestId, responseRequestId, httpStatus, contentBytes, contentSha256)` 工厂记录真实 HTTP 响应证据；`hasTraceableEvidence()` 校验 `ok && verifiedRealEvidence && requestId` 非空、`contentBytes > 0`、`contentSha256` 为 64 位 hex。`AiResponse.isRealModel()` 校验 `status==REAL_MODEL`、非空文本、`requestId` 非空、`responseSha256` 非空、`environment != UNKNOWN`；`httpStatus`/`responseRequestId` 在真实响应中一并记录（若测试构造缺省则不做额外断言，报告按实际代码表述）。自定义 transport 返回的 `AiResult` 即便手工填了字段也不是 `OpenAiCompatTransport` 实例，因此不能成为 `REAL_MODEL`。

## E-3. 测试覆盖与结果

`copilot-core/src/test/java/com/mg4x/copilot/gateway/GatewaySecurityTest.java` 12 个 `@Test` 全部通过（含在 T1 220 项中，`logs/t1_sherpa3.log`）：

| 测试 | 验证内容 |
|---|---|
| `httpsRealTransportReturnsRealModelWithVirtualKey` | 本地真实 HTTPS 服务 + 测试 CA 证书：真实 transport 返回 `REAL_MODEL`，带 requestId/responseRequestId/responseSha256/httpStatus/environment=TEST；API Key 以虚拟值发送，不落盘/不泄漏 |
| `httpEndpointIsRejectedWithoutAnyNetworkRequest` | `http://` 配置被拒绝，监听服务收到 0 请求 |
| `invalidCertificateIsRejectedAndNotDowngraded` | 不受信证书 TLS 握手失败，不降级为 HTTP/不跳过校验 |
| `httpsRedirectToHttpIsBlockedAndTargetNeverReceivesRequest` | HTTPS 返回 302 到 HTTP，重定向被阻断，HTTP 目标 0 请求 |
| `authFailureAndModelErrorsAreTypedAndRedacted` | 401/模型错误类型正确且错误消息不含 API Key/Bearer |
| `networkFailureIsTypedAndRedacted` | 网络错误类型正确且脱敏 |
| `notConfiguredNeverCallsTransport` | 未配置状态不调用 transport |
| `fakeAndSimulatedTransportsAreNeverRealModel` | fake 自报 REAL 降为 `FAKE_TRANSPORT`；simulated 保持 `SIMULATED`；不产生 `REAL_MODEL` |
| `endpointUserinfoAndMalformedUrisNeverLeakInSummariesExportsOrDiagnostics` | userinfo/编码/非法 URI 不泄漏（见 F） |
| `apiKeyEncryptedAtRestClearedAndUnusableAfterClear` | Keystore 加密存储、清除后不可用（见 F） |
| `logsErrorsAndConfigExportNeverLeakSecrets` | 日志/错误/导出不泄漏密钥 |
| `endpointPolicyMatrix` | HTTPS/HTTP/用户信息/端口/非法 URI/环境等矩阵 |

T1 全量：`total=220, failures=0, skipped=0`；`copilot_core=34`（含上述 12 项），日志 SHA-256 `deec37c7599d35c8a95cddd721930c82786b7e791376dcef87625325db32130f`。

## E-4. 审查结论与残余风险

**结论**：004 H1 中“fake transport 自声明 REAL 被接受”问题已关闭；真实 transport 强制 HTTPS、禁止自定义 TLS 用于生产、禁止重定向降级、保留真实请求证据；`REAL_MODEL` 与 `FAKE_TRANSPORT`/`SIMULATED`/`NOT_CONFIGURED` 状态隔离有测试断言，不是仅 mock 声称成功。`GatewaySecurityTest` 使用本地真实 HTTPS 服务（TLS 握手与 HTTP 请求实际发生），但仍属于 JVM 测试，不等于真实公网模型服务/真实 Android 设备验证。

**残余问题**：
1. **P2（API 可伪造面）**：`AiResponse` 的构造器为 public，同进程任意 Java 代码可以自行 `new AiResponse(Status.REAL_MODEL, ...)`；`isRealModel()` 只检查字段非空与环境非 `UNKNOWN`，不验证对象来源。Gateway 的正常输出路径不会被 fake transport 伪造，但调用方不应把任意 `AiResponse` 对象当作真实模型凭证；建议后续收紧构造器/引入仅 Gateway 可创建的 token/包内可见工厂（非本轮范围）。
2. **P2**：`AiResponse.isRealModel()` 未与 requestId 和 transport 审计日志交叉核验；生产可考虑在服务端记录真实请求 ID 并对账。
3. **P3**：`GatewayConfig.apiKeyForRuntime()` 仍可返回明文 API Key 供 transport 使用；这是发送请求的必要路径，需确保调用方/日志不记录；现有测试覆盖日志与导出脱敏，但不能防止恶意同进程代码直接读取内存。
4. **P2（验证范围）**：本轮网络测试在本地回环 HTTPS 与临时 CA 下完成，非真实移动网络/代理/车机环境；真实 ARM64 闭环未验证（K 报告第 7/8 项）。
5. **P3**：`EndpointPolicy` 与 client 仍允许用户配置 HTTPS 测试模式自定义 TLS 工厂；已限定 `TEST` 且禁止 `PRODUCTION`，测试/调试构建须确保配置层不把 `environment` 误标 PRODUCTION。

## E-5. 证据

- 代码：`copilot-core/src/main/java/com/mg4x/copilot/gateway/*.java`、`voice-core/src/main/java/com/mg4x/voice/core/dialogue/OpenAiCompatClient.java`
- 测试：`copilot-core/src/test/java/com/mg4x/copilot/gateway/GatewaySecurityTest.java`
- 日志：`logs/t1_sherpa3.log`（SHA-256 `deec37c7...2130f`）
- diff：`patches/005_remediation_full.patch`