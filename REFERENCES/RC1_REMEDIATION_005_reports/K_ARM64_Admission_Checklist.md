# K. 下一阶段 ARM64 准入检查表（MG4X-RC1-REMEDIATION-005）

- 评估对象：005 提交 `d2d496c62e7e53bcc60aa769e40d3b454fa8e366`（分支 `feature/rc1-remediation-005`）及发布链/签名治理状态。
- **当前结论：不允许申请真实 ARM64 Android 测试（未达 A 级）。第 6–8 项明确 NOT PASS；第 1 项外部独立审查未签署；第 4 项仅临时测试签名验证，生产签名未接入；第 5 项未完成。**
- 测试等级说明：允许/已执行 T0（静态/只读审查）、T1（JVM/宿主参数测试）、T2（Android 构建）；T3 仅真实可用时；T4/T5 未执行，禁止用翻译层/模拟器冒充 ARM64 真机。

| # | 准入条件 | 状态 | 原始证据与说明 |
|---:|---|---|---|
| 1 | 代码审查通过 | **BLOCKED / NOT_SIGNED（外部未签署）** | 本环境复核已完成：`reports/00_FINAL_REPORT.md`、A–H 各报告、`patches/005_remediation_full.patch`；但任务要求外部独立审查签署，`reports/I_External_Independent_Review_Signoff_Report.md` 为 `BLOCKED / NOT_SIGNED`，无 DSH/第三方签署。不得把同环境复核当外部签署。 |
| 2 | JVM 测试通过 | **PASS（T1，含限制说明）** | `logs/t1_sherpa3.log`：`build_and_test.sh` 全量 `total=220, failures=0, skipped=0`；分类 `voice_core_and_round6=126, host_adapters=6, copilot_core=34, proto_a_navbridge=41, proto_b_voicecoop=13`；`SherpaLifecycleEngineTest` 18 项、`GatewaySecurityTest` 12 项、`CopilotCoreTest` 均通过。另有 Python governance 22/22（`logs/10_governance_tests_final.log`、Windows `logs/52_windows_governance_tests_pass.log`）与 Windows 隔离实例 19/19（`logs/54...`）。限制：Sherpa 为 JVM FakeBackend 状态机测试，不是 native 释放验证。 |
| 3 | Android 构建通过 | **PASS（T2，仅未签名构建）** | `logs/t2_build.log`：`gradle --offline --no-daemon :android-app:assembleRelease` → `BUILD SUCCESSFUL in 41s`，38 tasks executed；输出 `android-app/build/outputs/apk/release/android-app-release-unsigned.apk`，59189327 bytes，SHA-256 `e3e1d48cfa178325d5a03e090ab9d3eb8fd86ad6867bd941706e64fdd9de15fb`。该 APK 未签名、未发布、非 RC4。 |
| 4 | 16KB 对齐与签名验证通过 | **PARTIAL（16KB/临时测试签名 PASS；生产签名/流水线接入 NOT PASS）** | 005 副本复测（未改 RC1）：`logs/60`–`70`、`evidence/16k_005/16k_*.json`、`entry_consistency.json`、`reports/16KB_APK_Alignment_Verification_005.md`。对齐前 ELF 16KB ok=true、ZIP 16KB ok=false；对齐后 `7c005c41...8911` 双 ok；临时非生产测试证书签名后 `a74b68d5...6875`，`apksigner verify` rc=0，v2=true、v3=true、v1=false，签名后 16KB 仍 ok=true。**限制**：使用 `CN=MG4X Review005 NonProduction 16KB Validation ONLY` 临时测试证书（非生产），验证私钥已删；005 未接入自动化 Gradle/CI 发布流水线，只是手动核验。 |
| 5 | 正式签名治理完成 | **NOT PASS（仅方案）** | `reports/SIGNING_AND_16KB_VERIFIABLE_PLAN_005.md` 汇总 004 F 生产签名治理方案与 005 16KB 可验证顺序；但生产证书/HSM/KMS/双人控制/CI 签名服务均未建立，未执行密钥轮换；仓库只有 DEV 测试公钥（`release-pipeline/trust/release_authorization_public_DEV_005.pem`），不得当生产证书。 |
| 6 | 真实 ARM64 Android 设备准备完成 | **NOT PASS** | 当前无真实 ARM64 Android 设备；未连接 8155P 实车或真实手机；Windows/VM 主机不是 Android ARM64 设备。 |
| 7 | 真实 Sherpa native 运行验证完成 | **NOT PASS** | 未执行真实 `libsherpa-onnx-jni.so`/`OnlineRecognizer` 初始化、decode、finish、release 验证；JVM FakeBackend 18 项只证明状态机与调用契约，不能证明 native 无 UAF/泄漏。`AndroidSherpaBackend` 半构造 native 对象清理限制仍待真机/仪器测试确认。 |
| 8 | ASR/TTS/AudioFocus 真实语音闭环通过 | **NOT PASS** | 未在真实 ARM64 设备上完成麦克风 ASR → 路由/对话 → TTS → AudioFocus 抢占/恢复闭环；无真实音频/声学/车机环境验证；不得用 JVM/模拟器结果替代。 |

## K-1. 附加条件（准入前必须解决）

- **外部独立审查签署**（工作包 H / I）：需真实 DSH/第三方独立环境只读重跑并签署；当前 `BLOCKED/NOT_SIGNED`。
- **Windows 现场注入器治理部署**：现场仍是 `proxy_server.py` SHA-256 `4c73b0a0...89d3` 的未治理旧版（与原始副本一致），无 manifest/audit/trust，且历史已投递 RC2；必须在下一阶段获批后按备份/回滚方案部署治理版并验证（本轮禁止部署）。
- **生产信任锚与远程/WORM 审计锚**：当前仅 DEV 公钥与本地 `.head`；生产前需 HSM/KMS 生产签名和远程/不可变审计锚，修复 `.head` 与旧日志同步回滚不可检测的局限。
- **16KB/正式签名 CI 接入**：把“构建 → ZIP 对齐 → 签名 → `apksigner verify` → 签名后 16KB 检查 → SHA-256 → manifest/授权”固化为流水线门禁，禁止签名后改包。
- **构建 ABI 说明**：005 `android-app/build.gradle` 的 `abiFilters 'arm64-v8a'` 使本次 APK 仅含 4 个 `lib/arm64-v8a/*.so`；`release_manifest.json` 中 RC1 仍记录 4 ABI/16 个 `.so`（RC1 为冻结历史基线）。真实设备准入需确认目标设备实际加载 arm64 库并符合设备支持表。

## K-2. 原始证据索引

- T1：`logs/t1_sherpa3.log`（SHA-256 `deec37c7...2130f`）
- T2：`logs/t2_build.log`（SHA-256 `917e96ba...5ea1`）
- Governance：`logs/10_governance_tests_final.log`、`logs/52_windows_governance_tests_pass.log`
- 16KB：`logs/60`–`70`、`evidence/16k_005/*.json`、`reports/16KB_APK_Alignment_Verification_005.md`
- 现场只读：`logs/50`、`51`、`58`
- 外部审查：`reports/I_External_Independent_Review_Signoff_Report.md`
- 最终报告与评级：`reports/00_FINAL_REPORT.md`