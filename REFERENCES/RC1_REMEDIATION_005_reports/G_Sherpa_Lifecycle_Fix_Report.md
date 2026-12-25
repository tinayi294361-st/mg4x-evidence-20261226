# G. Sherpa 生命周期修复报告（MG4X-RC1-REMEDIATION-005）

- **状态：修复完成；JVM 生命周期测试 18 项通过；不等于真实 native 资源释放验证（无真实 ARM64 设备/T4）。**
- 对应提交：`feature/rc1-remediation-005` @ `d2d496c62e7e53bcc60aa769e40d3b454fa8e366`
- 涉及文件：`voice-core/src/main/java/com/mg4x/voice/core/asr/SherpaLifecycleEngine.java`、`voice-core/src/test/java/com/mg4x/voice/core/asr/SherpaLifecycleEngineTest.java`、`android-app/src/main/java/com/mg4x/copilot/asr/AndroidSherpaAsrEngine.java`、`AndroidSherpaBackend.java`

## G-1. 004 遗留问题与目标

004 遗留 F/G 项：finish 异常路径可能不释放 native stream；`close()` 幂等性不完整；`release()` 与 `decode`/`openSession` 并发可能 UAF/NPE/死锁；多实例 `decodingMethod` 被静态共享；native stream 所有权/重复释放/失败状态误报成功；初始化和 JNI 生命周期异常路径不明确。005 目标：所有路径状态准确、释放幂等、并发安全、失败不谎报成功。

## G-2. 实现要点

### G-2-1. 初始化与重试

- `initialize()` 在 `FAILED` 状态不自动重试；`init()` 只调用一次 `initialize()`。
- `retryInitialize()` 仅当状态为 `FAILED`、backend/activeSessions 为空且 `initRetryAllowed` 为 true 时允许；`initRetryAllowed = cleanupOk && candidate.canRetryInitializeAfterFailure()`，默认 `false`（fail-closed）。
- 初始化清理失败（`cleanupOk=false`）时阻止显式重试（测试 `initCleanupReleaseFailureBlocksExplicitRetry`）。
- `AndroidSherpaBackend.initialize()` 若 `OnlineRecognizer` 构造中途抛异常：Java 无法引用半构造 native 对象释放，因此设置 `initFailed=true`、已获取引用置空供清理，并保持 `canRetryInitializeAfterFailure()==false`，不自动重试、不进入 decode。

### G-2-2. 会话创建与 release 并发

- `openSession` 使用 `lifecycleLock`；状态必须为 READY 且非 RELEASING/RELEASED；`createStream` 抛异常或返回 null 时抛 `AsrEngineException` 且**不登记会话**（不泄漏/不进入 decode）。
- `release()`：`lifecycleLock` 内置 RELEASED，阻止新的 `openSession`；对 `activeSessions` 做两次快照并调用 `cancelFromEngineRelease`，释放 backend；`safeReleaseBackend` 返回 boolean 并累计释放失败计数。
- `close()` / `cancel()` / engine `release()` 幂等：重复调用不二次盲释放；已释放 stream 不再重复 `releaseStream`。
- `decode` 线程与 `release` 并发：快照/会话锁/生命周期锁分阶段保护；测试 `releaseWaitsForInFlightDecodeThenReleasesOnce`、`releaseRejectsConcurrentOpenSessionAndNeverLeaksStream` 通过协调两个线程验证顺序与释放次数。

### G-2-3. `finish()` 异常路径与释放状态

`Session.finish()` 在会话锁内执行；关键状态：
- 正常路径：`acceptPcm16`/`inputFinished`/`decode` 等异常不吞，标记 `logicalFinished`、记录失败、尝试释放 native stream 并抛出原异常。
- 若原始操作异常且 release 也失败：保留原始异常并把 release 失败 `addSuppressed`；释放失败计数递增。
- 若正常 finish 但 `releaseStream` 失败：抛 `AsrEngineException("finish failed: native stream release failed: ...")`，**不记 completedNormal/sessionsFinished**，`nativeReleased` 保持 false；`releaseFailed=true/hasReleaseFailed()==true`。
- `nativeReleased` 仅当 `backend.releaseStream(stream)` 正常返回后置 true；`releaseAttempted` 单列；`wasReleaseAttempted()`、`hasReleaseFailed()` 可诊断。
- 失败后不自动二次盲释放；仅显式 `retryReleaseNative()` 可重试，且状态记录准确。
- `isEndpoint()` / `getPartialText()` native 异常：不吞，标记逻辑完成、尝试释放一次、抛 `IllegalStateException`（release 失败加 suppressed）。
- 多实例状态隔离：`decodingMethod` 改为实例字段而非 static（测试 `decodingMethodIsPerEngineInstanceNotStatic`）；两个并发会话互不影响。

### G-2-4. 测试真实性说明

测试使用 `FakeBackend`（JVM 伪 backend）验证**引擎状态机、释放调用次数、异常传播与并发顺序**；它不验证真实 `libsherpa-onnx-jni.so` 的 native 内存释放。报告和结论不得表述为“native 资源释放成功已验证”；真实 native 验证列入 K 第 7 项，当前未执行（NOT PASS）。

## G-3. 测试覆盖（`SherpaLifecycleEngineTest` 18 项，全部通过）

1. `initializeSuccessThenEngineCloseReleasesBackendOnce`
2. `initializeFailureThenReleaseIsSafeAndDiagnosable`
3. `finishNormalReleasesStreamAndReportsInstanceConfig`
4. `finishExceptionStillReleasesStreamAndPreservesOriginalException`
5. `finishFailureWithoutReleaseFailureHasZeroResidualStreams`
6. `closeAfterFinishedAndRepeatedCloseDoesNotDoubleRelease`
7. `cancelAndClosePathsReleaseStreamOnce`
8. `releaseWaitsForInFlightDecodeThenReleasesOnce`
9. `releaseRejectsConcurrentOpenSessionAndNeverLeaksStream`
10. `twoSessionsRunIndependentlyAndCountersMatch`
11. `oneSessionFailureDoesNotAffectOtherSession`
12. `decodingMethodIsPerEngineInstanceNotStatic`
13. `abiPreflightFailsClosedWithoutCreatingBackendOrStreams`
14. `finishNormalReleaseFailureIsNotReportedAsSuccess`
15. `isEndpointAndPartialTextNativeFailuresThrowAndReleaseOnce`
16. `initializeFailureNeverAutoRetriesAndExplicitRetryNeedsConfirmedCleanup`
17. `initCleanupReleaseFailureBlocksExplicitRetry`
18. `abiPolicyMatrix`

T1 全量 `total=220, failures=0, skipped=0`（`logs/t1_sherpa3.log`，SHA-256 `deec37c7...2130f`）；Sherpa 测试 18 项在 `voice_core_and_round6=126` 内。

## G-4. 审查结论与残余风险

**结论**：004 指出的 finish 异常路径不释放、重复 close 二次释放、release/openSession 竞争、多实例 static 状态、正常 finish 掩盖 release 失败等问题均有代码修复与可复核的 JVM 状态机测试；异常上抛与 `addSuppressed` 保留原始失败原因；失败状态不谎报成功。

**残余风险**：
1. **P2（native 半构造对象，JVM 不可证）**：若 `AndroidSherpaBackend` 构造 `OnlineRecognizer` 时在 native 层中途抛异常，Java 侧没有可引用的半构造对象来调用 `release()`；已 fail-closed（不重试、不进入 decode、清理可获取引用），但真实 native 资源是否泄漏需 native/仪器测试确认，当前未证明已释放。
2. **P2**：backend `release()` 抛异常后状态置为已释放/已失败，后续 `release()` 幂等不重试，只记录失败；若 native 资源仍存在，需进程级重启策略处理（不能安全二次盲释放）。
3. **P1（证据限制）**：所有 18 项测试基于 JVM fake backend，证明的是调用契约/状态机，不是 JNI native 层 UAF/死锁不存在；真实 native 仍需 T4 真机验证（K 第 7 项）。
4. **P3**：`AndroidSherpaBackend` 依赖 `AbiPolicy`（见 H 报告）与反射读取 `ro.dalvik.vm.native.bridge`；在 Android 版本/厂商 ROM 上的属性行为未实机验证。

## G-5. 证据

- 代码：`SherpaLifecycleEngine.java`、`AndroidSherpaAsrEngine.java`、`AndroidSherpaBackend.java`
- 测试：`SherpaLifecycleEngineTest.java`（18 `@Test`）
- 日志：`logs/t1_sherpa3.log`；完整 diff：`patches/005_remediation_full.patch`