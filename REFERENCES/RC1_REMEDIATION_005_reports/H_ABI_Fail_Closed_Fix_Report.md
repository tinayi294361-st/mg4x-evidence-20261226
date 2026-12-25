# H. ABI fail-closed 修复报告（MG4X-RC1-REMEDIATION-005）

- **状态：ABI preflight 已 fail-closed；JVM 策略矩阵测试通过；真实 ARM64/翻译层设备未验证。**
- 对应提交：`feature/rc1-remediation-005` @ `d2d496c62e7e53bcc60aa769e40d3b454fa8e366`
- 涉及文件：`voice-core/src/main/java/com/mg4x/voice/core/asr/AbiPolicy.java`、`SherpaLifecycleEngine.java`、`AndroidSherpaAsrEngine.java`、`SherpaLifecycleEngineTest.java`

## H-1. 004 遗留问题

004 发现 ABI 检查不足：设备含 x86/x86_64 翻译层或 `SUPPORTED_ABIS` 为空/异常时可能不拒绝，存在在翻译层上加载 arm64 native 库或继续 native decode 的风险；要求：不支持的 ABI 必须 fail-closed，原生库加载失败正确返回，初始化失败后不得继续 native decode。

## H-2. 实现

`AbiPolicy.evaluate(String[] supportedAbis, String nativeBridge)`：
- 允许的 ABI 集合严格为 `{arm64-v8a, armeabi-v7a, armeabi}`；
- `supportedAbis` 必须非空、首项 primary 必须是 `arm64-v8a`、列表不得含空项/null、不得包含 x86 或 x86_64（识别为 translation 环境）或任何集合外值（如 riscv64/mips64/unknown），否则拒绝；
- `nativeBridge` 为 `null` 或等于 `"UNKNOWN"` → 返回 `ABI_STATE_UNKNOWN` 拒绝（无法确认时不得假定原生 ARM64）；
- 非空且非 `"0"` 的 bridge（如 `libndk_translation.so`、`libhoudini.so`）→ 拒绝 `UNSUPPORTED_ABI_NDK_TRANSLATION`；
- `""` 映射为 `"0"`/无 bridge（Android 属性缺省语义）；非空只允许 `"0"`。

`AndroidSherpaAsrEngine`：
- `nativeBridgeProperty()` 反射读取 `android.os.SystemProperties.get("ro.dalvik.vm.native.bridge", "")`；反射失败或返回 null 时 fail-closed 返回 `AbiPolicy.BRIDGE_UNKNOWN`；
- `initialize()` preflight 调用 `AbiPolicy.evaluate(Build.SUPPORTED_ABIS, nativeBridgeProperty())`；拒绝时设置错误并抛 `AsrEngineException`，**不创建 backend、不调用 native、不打开 stream**。

`SherpaLifecycleEngine.initialize()`：
- preflight 失败直接进入 FAILED，不调用 backend.initialize；`abiPreflightFailsClosedWithoutCreatingBackendOrStreams` 断言 backend 创建次数 0、stream 数 0、状态不含 READY。

## H-3. 测试覆盖

`SherpaLifecycleEngineTest` 中：
- `abiPreflightFailsClosedWithoutCreatingBackendOrStreams`：模拟 `SUPPORTED_ABIS=["x86_64","arm64-v8a"]`、bridge `libndk_translation.so`；断言 `initialize()`/`openSession()` 抛 `AsrEngineException`，消息含 `AbiPolicy.CODE_NDK_TRANSLATION`，backend 未创建，状态非 READY。
- `abiPolicyMatrix`：合法 `arm64-v8a/armeabi-v7a/armeabi` 允许；仅 `arm64-v8a` + bridge `"0"` 允许；混合 x86/x86_64 拒绝；仅 x86 拒绝；仅 32 位 arm 拒绝；bridge `libndk_translation.so` 返回 `UNSUPPORTED_ABI_NDK_TRANSLATION`；空/null ABI 拒绝；riscv64/mips64/unknown 拒绝；ABI 含 null/空串拒绝；bridge `"UNKNOWN"`/null 返回 `CODE_UNKNOWN_STATE` 拒绝。
- 全部包含在 T1 220 项（`logs/t1_sherpa3.log`），无失败。

## H-4. 审查结论与残余风险

**结论**：不支持的 ABI/翻译层/未知 bridge 在 `initialize()` preflight 即拒绝，未创建 backend 或 stream，后续不可能继续进入 native decode；满足“异常 fail-closed”和“初始化失败不继续 native decode”的 JVM 可验证部分。

**残余风险**：
1. **P2**：`AbiPolicy` 依赖 `Build.SUPPORTED_ABIS` 与隐藏 API `SystemProperties` 反射；测试是 JVM 模拟矩阵，真实 Android ROM 上反射可用性、属性值语义（空串 vs 缺省 vs `"0"`）未实机验证；若反射返回 null 已 fail-closed，但若 ROM 返回空串会被视为无 bridge——需要在 ARM64 真机与目标 8155P 环境实测 `getprop ro.dalvik.vm.native.bridge` 与 `Build.SUPPORTED_ABIS`。
2. **P2**：ABI 策略只降低错误架构预检风险，**不等于真实 ARM64 native 运行验证**；JNI 加载失败仍 depended on `AndroidSherpaBackend.initialize()` 异常处理（JVM 伪 backend 已覆盖调用契约）。
3. **P3**：ABI 列表允许同时含 `armeabi-v7a`/`armeabi` 与 primary `arm64-v8a`（为兼容设备支持多 ABI 的常规策略）；真正加载哪个 ABI 由 Android linker 决定，仍需真机确认实际加载 `lib/arm64-v8a/`。
4. **P3**：允许的桥属性仅为 `"0"`/空；部分厂商可能使用其他“无翻译”属性值，若出现会被保守拒绝（fail-closed，宁可拒绝），需实测确认可用性。

## H-5. 证据

- 代码：`AbiPolicy.java`、`SherpaLifecycleEngine.java`、`AndroidSherpaAsrEngine.java`、`AndroidSherpaBackend.java`
- 测试：`SherpaLifecycleEngineTest.java`（`abiPreflightFailsClosedWithoutCreatingBackendOrStreams`、`abiPolicyMatrix`）
- 日志：`logs/t1_sherpa3.log`、`logs/t2_build.log`
- diff：`patches/005_remediation_full.patch`