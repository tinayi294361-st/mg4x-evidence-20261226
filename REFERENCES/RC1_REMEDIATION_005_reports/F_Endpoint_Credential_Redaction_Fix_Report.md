# F. Endpoint 凭据脱敏修复报告（MG4X-RC1-REMEDIATION-005）

- **状态：修复完成；JVM 安全测试通过。**
- 对应提交：`feature/rc1-remediation-005` @ `d2d496c62e7e53bcc60aa769e40d3b454fa8e366`
- 涉及文件：`copilot-core/.../gateway/EndpointPolicy.java`、`GatewayConfig.java`、`Redaction.java`、`OpenAiCompatAiGateway.java`、`OpenAiCompatTransport.java`、`OpenAiCompatClient.java`、`GatewaySecurityTest.java`

## F-1. 004 遗留问题

004 遗留 Gateway 凭据脱敏缺陷：带 `userinfo` 的 endpoint（如 `https://user:pass@host/path`）可能在配置摘要、导出、错误信息或日志中以原样泄漏；同时要求核查 API Key 加密/清除、日志与错误脱敏、配置导出脱敏。

## F-2. 实现

### F-2-1. Endpoint 展示脱敏（`EndpointPolicy.sanitizeForDisplay`）

- 使用 `java.net.URI` 解析后重建：只保留 `scheme://host[:port]/path`（path 保留），**丢弃 `userinfo`、`query`、`fragment`**；不直接字符串拼接原始 URI。
- 非法 URI 或解析失败返回 `INVALID_ENDPOINT`，不把原串暴露给诊断。
- `GatewayConfig.exportRedacted()`、`summary()`、`toString()` 只输出脱敏后的 endpoint，不输出原始 endpoint。
- `Redaction` 增加 `USERINFO` 模式，对日志/错误文本中的 `scheme://userinfo@host` 进行掩码；同时保留对 `apiKey`、`Authorization: Bearer ...`、`sk-...`、query token 等模式的脱敏。
- 错误路径：配置校验错误、transport 构造异常、网络/TLS/HTTP 错误、重定向拒绝等错误信息均经脱敏，不包含原始 endpoint userinfo、API Key 或 Authorization 头。

### F-2-2. API Key 管理

- 保留并验证 Android Keystore 加密存储：`AndroidKeystoreSecretStore` 以 AES-GCM 加密保存 API Key，密文/IV 分离存储；`load` 解密，`clear` 删除并 `invalidate` 密钥，清除后 `apiKey` 为空且无法再用于请求（测试 `apiKeyEncryptedAtRestClearedAndUnusableAfterClear`）。
- `GatewayConfig` 导出/摘要只显示密钥是否已配置（如 `apiKeyConfigured`），不输出明文或密文值；内存中仅在发送请求时通过 `apiKeyForRuntime()` 读取。
- 不在日志/错误中输出 API Key；测试用虚拟 Key `sk-test-...` 与服务端收到的 Authorization 对比，确认传输需要之外无泄漏。

## F-3. 测试覆盖与结果

`GatewaySecurityTest` 中相关测试（全部通过，T1 220 项内）：

- `endpointUserinfoAndMalformedUrisNeverLeakInSummariesExportsOrDiagnostics`：带 userinfo 的 HTTPS、URL 编码 userinfo、userinfo 后跟路径/端口、非法 URI、缺 host 等矩阵；检查 `exportRedacted`/`summary`/`toString`/错误消息/日志均不含用户名密码；非法 URI 显示 `INVALID_ENDPOINT`。
- `logsErrorsAndConfigExportNeverLeakSecrets`：日志、异常消息、配置导出均不含 API Key/Bearer/userinfo/query token。
- `apiKeyEncryptedAtRestClearedAndUnusableAfterClear`：Keystore 加密存储、清除后不可用、invalidate 计数。
- `endpointPolicyMatrix`：HTTP/HTTPS/userinfo/缺 host/非法端口/环境策略矩阵。
- `authFailureAndModelErrorsAreTypedAndRedacted`、`networkFailureIsTypedAndRedacted`：服务端/网络错误脱敏。

## F-4. 审查结论与残余风险

**结论**：004 endpoint userinfo 泄漏点已修复；展示/导出/错误/日志路径统一走 `sanitizeForDisplay` 与 `Redaction`，测试覆盖编码 userinfo、非法 URI 和各类密钥模式，非空断言。

**残余问题**：
1. **P2**：`sanitizeForDisplay` 按需求保留 `path`；若部署方把 token 放在 URL path（而非 userinfo/query），仍会出现在展示中——推荐凭据只放认证头；若未来要求隐藏 path 中敏感信息需单独规则。
2. **P2**：`apiKeyForRuntime()` 是 public 的明文读取口，用于 transport 构造 Authorization；同进程恶意代码/调试器可读取内存，无法在 JVM 层防止，需 Android 进程隔离/不记录日志的工程约束。
3. **P3**：`Redaction` 依赖正则识别常见模式；非标准自定义头（如 `X-Api-Key: ...` 不在已知模式）未覆盖，新增敏感头需同步更新模式与测试。
4. **P3（验证范围）**：全部为 JVM 单元测试；Android Keystore 真实硬件后端行为待 T4/T5 设备验证（当前无真机，未标记通过）。

## F-5. 证据

- 代码：`EndpointPolicy.java`、`GatewayConfig.java`、`Redaction.java`、`OpenAiCompatTransport.java`
- 测试：`GatewaySecurityTest.java`（12 `@Test`）
- 日志：`logs/t1_sherpa3.log`
- diff：`patches/005_remediation_full.patch`