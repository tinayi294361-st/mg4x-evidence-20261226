# MG4X-RC1-REMEDIATION-005 最终报告

**任务：发布信任链重建与核心安全缺陷修复（RC1 冻结基线之外的 005 修复分支）**

## 0. 最终结论

**最终评级：C（仍有关键治理或发布阻塞）。**

- **不能评 A**：A 要求工程审查和发布链均通过且可申请 ARM64 测试；当前 **外部独立审查未签署（BLOCKED/NOT_SIGNED）**、**Windows 现场注入器仍是未治理旧版（R1 现场未闭环）**、**生产签名治理仅方案未实施**、**ARM64 准入第 6–8 项 NOT PASS**。
- **不宜评 B**：并非“仅有非关键问题”；K1 外部审查缺失、现场治理未部署、生产信任锚缺失均属关键治理/发布阻塞。
- **未评 D**：在本次可审查的 005 范围内，004 遗留的代码级安全缺陷均已修复并有 T1/T2/治理测试与隔离实例证据；RC1 冻结基线与受保护分支未改，未发现新的严重安全漏洞或基线可信度破坏。若后续外部审查发现隐藏缺陷，评级需重新评估。
- **任务边界**：未修改 RC1 APK / `SHA256SUMS`、未修改稳定分支/Launcher 5.2/Control 1.36、未修改 RC1 修复分支旧提交；未生成 RC4、未发布 APK、未执行密钥轮换、未部署现场注入器、未执行车辆控制、未进入 8155P 实车；未把同环境复核表述为外部独立审查；未把 JVM fake backend 表述为真实 native 释放验证。
- **下一步**：任务完成后停止，等待下一阶段授权（外部独立审查、现场治理部署、生产信任锚/签名接入、真实 ARM64 设备准入均需单独授权）。

## 1. 交付物索引（A–K）

| 交付 | 文件 | 状态 |
|---|---|---|
| A | `reports/A_Release_Authorization_Signing_Design_Implementation.md` | 实现与隔离验证完成；生产信任锚未建立 |
| B | `reports/B_Audit_Log_Concurrency_Safety_Report.md` | 并发链实现/测试完成；本地 anchor 回放局限需生产加强 |
| C | `reports/C_Windows_Injector_Field_ReadOnly_Survey_Report.md` | 只读调查完成；现场未治理、未修改 |
| D | `reports/D_Governed_Injector_Independent_Deployment_Validation_Report.md` | 独立目录 19/19 通过；非现场/非生产/非外审 |
| E | `reports/E_Gateway_REAL_MODEL_Truthfulness_Fix_Report.md` | 修复 + 12 项 Gateway 测试；JVM 本地 HTTPS 测试 |
| F | `reports/F_Endpoint_Credential_Redaction_Fix_Report.md` | 修复 + userinfo/密钥脱敏测试 |
| G | `reports/G_Sherpa_Lifecycle_Fix_Report.md` | 修复 + 18 项 JVM 生命周期测试；native 未证 |
| H | `reports/H_ABI_Fail_Closed_Fix_Report.md` | fail-closed + ABI 矩阵测试；真机未证 |
| I | `reports/I_External_Independent_Review_Signoff_Report.md` | **BLOCKED / NOT_SIGNED（无外部签署）** |
| J | `reports/J_Git_Diff_Raw_Logs_Evidence_Package_Report.md` | 提交/diff/日志/证据包清单完成 |
| K | `reports/K_ARM64_Admission_Checklist.md` | 1 未签署、4 部分、5 NOT PASS、6–8 NOT PASS |
| 补充 | `reports/16KB_APK_Alignment_Verification_005.md` | 005 副本 16KB/临时签名验证通过；临时证书、非发布 |
| 补充 | `reports/SIGNING_AND_16KB_VERIFIABLE_PLAN_005.md` | 正式签名治理 + 16KB 流水线可验证方案（仅方案） |
| 补充 | `reports/ISSUES_AND_PRIORITIES_005.md` | 全部已关闭/开放问题与优先级 |

## 2. 任务对象与代码状态

| 项 | 值 |
|---|---|
| 修复分支 | `feature/rc1-remediation-005`（工作树 `/home/user/Doubao/chats/38461947471314178/MG4X-NavVoice-Lab-wt/remediation005`） |
| HEAD 提交 | `d2d496c62e7e53bcc60aa769e40d3b454fa8e366` |
| 父提交 / 004 整合 | `a2c9d116bcb1db82dac34e384aa36ee001726758` |
| 提交信息 | `fix(rc1-remediation-005): signed release auth, concurrent audit chain, real-model evidence, endpoint redaction, sherpa lifecycle and ABI fail-closed` |
| 工作树 | clean（`logs/02_final_git_protection.log`） |
| 变更 | 27 files changed, 2451 insertions(+), 394 deletions(-) |
| 完整 diff | `patches/005_remediation_full.patch` SHA-256 `56d0a81ec6762d178e2fc9c2fa96eebb9caf280fe18ed91c1525f0b086c555aa` |
| 证据包 | `RC1_REMEDIATION_005_Evidence.zip`（SHA-256 见 `SHA256SUMS.txt` 及交付消息） |

基线保护（`logs/02_final_git_protection.log`）：
- 主仓 `feature/ai-copilot-2.0-rc` @ `c591455aeb0f6362a4360c93101017e9e83bb735`；tag `v2.0.0-rc1` 同提交；主仓 clean。
- RC1 APK SHA-256 `bf2c7fe9db3b6d8e4a67f8967f8c59612029534a8b51b3f9b625b1692dd4f1e6` 未变；RC1 `SHA256SUMS` `cd1ff6e253323e7bdb140389262f89f7b16fd05fa81920fb784cf03b2e9c79a6` 未变。
- 004 证据包 `64c46f13699264f142e7379c6dcd20a94ddddb9eb51c975f7e404a4005bee1a5` 未变；受保护分支头 `c253c2e`、`c1c6bca`、`a2c9d11`、`e2a4873`、`b4e560b`、`87db5f9` 未变。
- 未新增私有签名密钥入库；仓库既有 `copilot-core/src/test/resources/test-tls.p12` 为基线测试 TLS fixture（非 APK 发布证书）；005 DEV 公钥为公钥、私钥未入库。

## 3. 最终验收 10 项逐项结论与原始证据

| # | 验收要求 | 结论 | 原始证据 |
|---:|---|---|---|
| 1 | 发布授权不能靠本地清单绕过 | **PASS（代码/测试/隔离实例）** | A 报告；`logs/10_governance_tests_final.log` 22/22；`logs/52_windows_governance_tests_pass.log` 22/22；`logs/54_windows_instance_validation_final.log` 19/19；`logs/56_windows_validation_summary.json`；`test_manifest_approved_without_signature_is_rejected`、`replace_apk_or_copy_old_authorization_rejected`、`rc2_rc3_and_probe_cert_always_rejected` |
| 2 | 审计并发与哈希链通过 | **PASS（并发测试）/ P1 生产加强** | B 报告；`logs/10_governance_tests_final.log`（22 项含 12 线程 ×20、4 进程 ×25、删/改/重排/重复/旧日志/崩溃半写/缺 head/损坏停服）；`logs/57_windows_validation_audit.jsonl`。残余：本地 `.head`+旧日志完整回放自洽，生产需远程/WORM anchor（B §B-3） |
| 3 | 未知 APK 默认拒绝 | **PASS（代码/测试/隔离实例）** | A 报告；`test_replace_apk_or_copy_old_authorization_rejected`、`test_rules_tamper_rejected`；Windows `unknown_apk_isolated_rejected`、`tampered_apk_rejected`、`tampered_rules_hash_rejected`（`logs/54`） |
| 4 | fake transport 不能声明 REAL_MODEL | **PASS（JVM T1）** | E 报告；`GatewaySecurityTest` 12 项纳入 `logs/t1_sherpa3.log` 220/220；`fakeAndSimulatedTransportsAreNeverRealModel`、`httpsRealTransportReturnsRealModelWithVirtualKey`；残余 `AiResponse` public 构造器属同进程 API 面（E §E-4） |
| 5 | endpoint userinfo 不泄漏 | **PASS（JVM T1）** | F 报告；`endpointUserinfoAndMalformedUrisNeverLeakInSummariesExportsOrDiagnostics`、`logsErrorsAndConfigExportNeverLeakSecrets`、`apiKeyEncryptedAtRestClearedAndUnusableAfterClear`；`logs/t1_sherpa3.log` |
| 6 | Sherpa 失败释放状态准确 | **PASS（JVM 状态机）/ native 未证** | G 报告；`SherpaLifecycleEngineTest` 18 项（含 `finishNormalReleaseFailureIsNotReportedAsSuccess`、`finishExceptionStillReleasesStreamAndPreservesOriginalException`、`releaseWaitsForInFlightDecodeThenReleasesOnce`、`releaseRejectsConcurrentOpenSessionAndNeverLeaksStream`、`initializeFailureNeverAutoRetriesAndExplicitRetryNeedsConfirmedCleanup`、`initCleanupReleaseFailureBlocksExplicitRetry`）；`logs/t1_sherpa3.log`。真实 native 见 K 第 7 项 NOT PASS |
| 7 | ABI 异常 fail-closed | **PASS（JVM T1）/ 真机未证** | H 报告；`abiPolicyMatrix`、`abiPreflightFailsClosedWithoutCreatingBackendOrStreams`；`logs/t1_sherpa3.log`；真机见 K 第 6–7 项 NOT PASS |
| 8 | 外部独立审查签署完成 | **NOT PASS / BLOCKED** | I 报告 `Reviewer=NOT_ASSIGNED`、`Status=BLOCKED/NOT_SIGNED`、`Signature=NONE`；无 DSH/第三方签署；同环境复核不能替代 |
| 9 | 新候选包来源/源码/commit/tag/哈希一致 | **PARTIAL / N/A（无新发布候选/RC4）** | J 报告；Git HEAD `d2d496c6` 与父 `a2c9d11...`/diff hash；T2 未签名 APK `e3e1d48c...15fb`、对齐 `7c005c41...8911`、临时测试签名 `a74b68d5...6875`（`logs/60`/`63`/`69`），仅 005 构建副本；本轮禁止生成 RC4/发布，故不存在可发布的新候选包；RC1 基线未变 |
| 10 | 正式签名和 16KB 发布流程有可验证方案 | **PARTIAL（16KB 流程验证 PASS；生产签名/CI 接入未完成）** | `reports/SIGNING_AND_16KB_VERIFIABLE_PLAN_005.md`、`16KB_APK_Alignment_Verification_005.md`；`logs/60`–`70`；`evidence/16k_005/*.json`；004 F；生产 HSM/KMS/CI 未建、临时测试证书非生产；K 第 4–5 项 |

## 4. 工程修复摘要

1. **发布链（A/B/D）**：新增 Ed25519 发布授权签名与注入器验签（`release-pipeline/injector/release_authorization.py`、`release-pipeline/tools/authorize_release.py`），授权绑定 12 个字段（APK SHA-256、包名/版本/versionCode、git commit/tag、signer cert 指纹、授权时间/主体/用途），缺失公钥/错签/改 APK/复制旧授权/规则篡改/RC2/RC3/probe 证书全部拒绝；Manifest `APPROVED` 单独不再生效；`SERVABLE_STATES=("APPROVED","CANDIDATE")` 仅对已签名授权且非隔离状态生效（设计取舍见 A/O-14）。审计改为线程锁 + 文件锁 + 哈希链 + `.head`，每次服务前校验 + open fd 固定；规则切换备份、actor、old/new 哈希与授权绑定、需重启。Windows 独立实例 19/19 通过；现场仍为未治理旧版（C 报告）。
2. **Gateway（E/F）**：只有内置 `OpenAiCompatTransport` 且 REAL + 可追溯证据才产生 `REAL_MODEL`，fake/simulated 降级；强制 HTTPS、禁止生产自定义 TLS、阻断 HTTPS→HTTP 重定向；真实请求带 requestId/responseRequestId/responseSha256/httpStatus/environment；endpoint 展示只保留 scheme/host/port/path（丢弃 userinfo/query/fragment），非法 URI 显示 `INVALID_ENDPOINT`；Keystore 加密/清除、日志/错误/导出脱敏；12 项测试通过。
3. **Sherpa / ABI（G/H）**：finish 异常仍释放并保留原异常；正常 finish 释放失败不报成功、不计 completed；close/cancel 幂等；release 与 decode/openSession 并发锁序与快照；多实例 decodingMethod 非 static；初始化失败不自动重试，显式重试要求清理成功；ABI 仅允许 primary arm64 且无 x86/x86_64/未知项，翻译层/未知 bridge fail-closed 不建 backend 不 decode；18 项生命周期+ABI 测试通过（T1 220/220）。
4. **16KB（补充报告）**：005 未签名构建副本（仅 4 个 arm64 `.so`）按正确顺序验证：对齐前 ELF ok=true / ZIP ok=false；`align_apk_16k.py --in-apk/--out-apk` 后 ZIP 4 个 offset 全部 mod 16384=0；临时非生产测试证书签名后 `apksigner verify` rc=0（v1=false、v2=true、v3=true）；签名后 16KB ok=true；对齐前后 21 条目内容一致，签名后新增 3 个 META-INF 条目、21 个 payload 内容一致；SHA-256 链：`e3e1d48c...15fb → 7c005c41...8911 → a74b68d5...6875`。未修改 RC1 原始 APK、未发布。
5. **测试与构建（J）**：T1 `build_and_test.sh` 220/220、0 failures、0 skipped（`logs/t1_sherpa3.log` SHA-256 `deec37c7...2130f`）；T2 `:android-app:assembleRelease` `BUILD SUCCESSFUL in 41s`（`logs/t2_build.log` SHA-256 `917e96ba...5ea1`）；治理 VM 22/22（`logs/10...` SHA `8a144db4...a0a93`）、Windows 22/22（`logs/52...`）、隔离实例 19/19（`logs/54...`）；首轮失败日志 `10_...initial`、`53`、`55` 保留。

## 5. 关键开放问题与原始证据（摘要，完整见 `ISSUES_AND_PRIORITIES_005.md`）

| 优先级 | 问题 | 原始证据 |
|---|---|---|
| P0 | 外部独立审查未签署（H/I、验收项 8） | `reports/I_...md`：`BLOCKED/NOT_SIGNED`，无签名；本报告不伪造 |
| P0 | Windows 现场仍是未治理旧版，且历史已投递 RC2；本轮只读未部署 | `reports/C_...md`；`logs/50`、`51`、`58`：`proxy_server.py` SHA `4c73b0a0...89d3`，无 manifest/audit/trust；19:56:41 serve RC2 |
| P1 | 生产信任锚/HSM/KMS/CI 签名未建立，仅 DEV 公钥与方案 | `reports/A_...md`、`SIGNING_AND_16KB...md`、`logs/54`（临时密钥已删） |
| P1 | 本地 `.head` + 旧日志完整回放自洽，需远程/WORM anchor | `reports/B_...md`；`test_replay_old_log_and_partial_write_detected` |
| P1 | 16KB/签名流程未接 CI，仅手动副本、临时测试证书 | `reports/16KB_..._005.md`；`logs/60`–`70` |
| NOT PASS | K 第 6–8 项：无真实 ARM64 设备、未做真实 Sherpa native、未做 ASR/TTS/AudioFocus 真实闭环 | `reports/K_...md`；T3/T4/T5 未执行 |
| P2 | Sherpa 半构造 native 对象不可释放、backend release 失败不重试 | `reports/G_...md` §G-4 |
| P2 | `AiResponse` public 构造器可被同进程手工实例化；Gateway 本身不再由 fake transport 产 REAL_MODEL | `reports/E_...md` §E-4；`AiResponse.java` |
| P2 | ABI 真机反射/属性/实际加载 ABI 未验证；Endpoint path 保留、Redaction 模式、Keystore 真机行为待验证 | `reports/H_...md`、`F_...md` |
| P3 | 签名工具路径检查仅仓库布局；`SERVABLE_STATES` 含 CANDIDATE 取舍；Windows open-fd 测试 POSIX 断言；META-INF v1 差异；abiFilters 仅 arm64；现场 MITM 证书卫生 | A/B/C/16KB/ISSUES 报告与 `logs/58` |

## 6. 终审建议

1. **暂停申请真实 ARM64 测试**，直到：外部独立审查完成签署（K1）、生产信任锚/签名治理实施、现场治理版经授权部署并复验、K 第 6–8 项真机条件具备。
2. 后续工作按 `ISSUES_AND_PRIORITIES_005.md` 的建议关闭顺序执行；任何现场部署、密钥轮换、APK 发布、RC4 生成、车辆控制均需新授权。
3. 本任务到此停止，等待下一阶段授权。

## 7. 证据包

- 报告：`reports/`（本报告 + A–K + 16KB + 签名/16KB 方案 + 问题清单 + `EVIDENCE_INDEX.md`）
- 原始日志：`logs/`（01、02、10、gov_tests、t1、t2、50–58、60–70、release_pipeline_005.zip）
- Patch：`patches/005_remediation_full.patch`、`005_remediation_commit.patch`、`005_diffstat.txt`、`005_changed_files.txt`
- 证据文件：`evidence/git_commit_metadata.txt`、`evidence/16k_005/*.json`
- 复核清单：`SHA256SUMS.txt`；打包：`RC1_REMEDIATION_005_Evidence.zip`