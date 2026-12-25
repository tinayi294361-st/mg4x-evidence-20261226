# 09. 外部独立审查与 ARM64 测试准入重评估（007）

## 1. 外部独立审查记录

| 项 | 状态 |
|---|---|
| 审查主体（DSH/第三方） | **未提供 / 未确认** |
| 审查范围与版本 | 007 材料可提供（`feature/rc1-remediation-007` @ `86073c0` + `RC1_REMEDIATION_007` 证据包），但**尚无外部审查发生** |
| 审查时间 | 无 |
| 审查结论与问题清单 | 无外部结论 |
| 签署人/签字/可验证签署 | 无 |
| 当前状态 | **BLOCKED / NOT_SIGNED** |

**边界声明**：007 内部只读复核、自动化测试、Windows 隔离验证、CI 模拟均**不是**外部独立审查；不得把同环境复核写成第三方签署，不得声称 A–K 材料齐全等于审查完成。签署记录保留空白模板（见下），等待真实 DSH/第三方填写。

### 签署记录（待外部填写，当前空）
- 审查机构/审查人：`__________`
- 独立性/利益冲突声明：`__________`
- 审查日期与地点/方式：`__________`
- 审查基线：`RC1-REMEDIATION-007 / 86073c09401e4bbe814446228aab24a7a438d6fa`
- 材料 SHA-256（报告/证据包）：`__________`
- 审查范围（代码/现场/签名/16KB/ARM64 准入）：`__________`
- 发现项与等级：`__________`
- 最终意见（通过/有条件通过/不通过）：`__________`
- 签署与可验证方式：`__________`

## 2. ARM64 测试准入条件逐项评估

**总状态：BLOCKED（不具备申请真实 ARM64 测试条件）。**

| # | 条件 | 007 状态 | 证据/说明 |
|---|---|---|---|
| 1 | 代码审查通过 | **BLOCKED** | 007 内部代码复核完成（工程代码 B；强制 fail-closed/24h/锚 通过测试）；外部独立审查 `BLOCKED/NOT_SIGNED`，整体代码审查准入未完成 |
| 2 | JVM 测试通过 | **PASS** | 223/223：voice_core_and_round6=126、host_adapters=6、copilot_core=37、proto_a_navbridge=41、proto_b_voicecoop=13；failures=0、skipped=0（`logs/20_junit_all_007.log`） |
| 3 | Android 构建通过 | **PASS** | Gradle 8.2 `:android-app:assembleRelease` `BUILD SUCCESSFUL`；unsigned APK SHA-256 `7d3343d3...09b60`（`logs/30_ci_007_test_pipeline.log`） |
| 4 | 16KB 对齐与签名验证通过 | **PASS（测试签名 SIMULATED）** | 4 个 `.so` ELF `PT_LOAD` 0x4000 且 ZIP 偏移 mod 16384=0（对齐前 FAIL→重排后 PASS→签名后 PASS）；`apksigner verify` rc=0（v2/v3，临时 test-only 证书）；内容一致；非生产证书。production 模式 `NOT_CONFIGURED`（退出 3） |
| 5 | 正式签名治理完成 | **NOT_COMPLETE / NOT_CONFIGURED** | 生产信任策略 `trust_root_status=NOT_CONFIGURED`；远程锚 `enabled=false/NOT_CONFIGURED`；仅方案设计（`05_...md`）；无 HSM/KMS 配置、无正式证书、无真实远程 WORM；production CI 拒绝继续 |
| 6 | 真实 ARM64 Android 设备准备完成 | **BLOCKED** | 当前无真实 ARM64 Android 设备；未提供设备型号/序列/系统版本/架构/16KB page size/adb 状态 |
| 7 | 真实 Sherpa native 运行验证完成 | **BLOCKED / NOT_TESTED** | 仅 JVM/构建/合成 APK 隔离验证；未加载真实 ARM64 `.so` 运行 Sherpa；不把静态审查或 JVM mock 当 native 运行验证 |
| 8 | ASR/TTS/AudioFocus 真实语音闭环通过 | **BLOCKED / NOT_TESTED** | 无真实设备/麦克风/TTS 音频输出/音频焦点切换/中断恢复/车机环境闭环；未执行 8155P 实车测试 |

**必须保持的边界**：第 6–8 项不得标记 PASS；第 1/5 未完成前不得申请 ARM64 测试；第 5 完成后仍需外部审查与设备验证。

## 3. 后续 ARM64 准入清单（获授权后才执行）

1. **审查与治理**：完成外部独立审查签署；生产信任根/HSM/KMS/远程 WORM `CONFIGURED`；现场注入器治理版部署/ACL/密钥风险完成并经复核；发布流程接入真实生产签名。
2. **测试制品**：由生产批准流程生成正式签名（或明确批准的测试签名治理路径）APK；重新执行构建→16KB→签名→verify→SHA-256，记录候选 ID/APK SHA/授权/远程锚 head；明确不是发布给最终用户。
3. **设备**：准备至少一台真实 ARM64 Android 设备（Android 11+，满足项目 minSdk/目标 API），核对 `ro.product.cpu.abi=arm64-v8a`、页面大小（4KB/16KB）、可用存储、USB/网络 ADB、可抓 logcat；若为车机/8155P 实车，需单独授权，不在本轮范围。
4. **安装与 native**：`adb install`（或 `adb install -r` 视签名一致性），确认 APK 签名与设备安装校验；加载真实 `libonnxruntime.so`/`libsherpa-onnx-jni.so` 等，记录成功/失败、模型加载、native 崩溃日志与内存/线程状态。
5. **语音闭环**：真实 ASR 识别、TTS 播放、AudioFocus 获取/丢失/恢复、蓝牙/USB/车机音频切换、来电/导航播报打断与恢复；录制日志与音频证据，逐项给出 PASS/FAIL 与原始证据。
6. **安全**：验证 Android Keystore、HTTPS/TLS、API Key 加密清除、日志脱敏、配置导出脱敏在真实 Android 环境的行为；不得以 JVM mock 替代。
7. **结论**：全部满足、无 P0/P1 阻塞、外部审查签署后，方可重新评级并讨论下一阶段；本轮任务完成即停止。

## 4. 结论

- 外部独立审查：**BLOCKED / NOT_SIGNED**。
- ARM64 准入：**BLOCKED**；条件 2、3、4 通过（4 为测试签名 SIMULATED）；条件 1、5、6、7、8 未完成/阻塞，6–8 明确 **NOT_TESTED**。
- 不放行 RC4、不申请 ARM64 测试、不进入 8155P 实车测试。