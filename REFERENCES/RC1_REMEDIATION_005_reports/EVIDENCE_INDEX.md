# EVIDENCE INDEX — MG4X-RC1-REMEDIATION-005 证据索引

- 任务：发布信任链重建与核心安全缺陷修复（RC1 冻结基线之外）
- 修复分支：`feature/rc1-remediation-005` @ `d2d496c62e7e53bcc60aa769e40d3b454fa8e366`
- 证据根目录：`/home/user/Doubao/chats/38461947471314178/RC1_REMEDIATION_005`（`<OUT>`）
- 完整校验清单：`<OUT>/SHA256SUMS.txt`（覆盖所有报告、日志、补丁与 JSON/metadata 证据，不含证据 zip 自身）
- 证据包：`<OUT>/RC1_REMEDIATION_005_Evidence.zip`（不含大体积临时 APK 与解压目录；临时测试签名 APK 非发布物）

## 1. 报告（`reports/`）

| 文件 | 内容 | 对应交付 |
|---|---|---|
| `00_FINAL_REPORT.md` | 最终结论（评级 C）、10 项验收、问题/证据汇总 | 最终报告 |
| `A_Release_Authorization_Signing_Design_Implementation.md` | Ed25519 发布授权签名设计/验签/拒绝矩阵/验证结果 | A |
| `B_Audit_Log_Concurrency_Safety_Report.md` | 线程/进程锁、哈希链、head、并发与篡改测试、残余局限 | B |
| `C_Windows_Injector_Field_ReadOnly_Survey_Report.md` | Windows 现场只读快照（22:58–22:59、23:03 复核）、历史投递 | C |
| `D_Governed_Injector_Independent_Deployment_Validation_Report.md` | 独立目录治理版实例 19/19 验证（非现场/非生产） | D |
| `E_Gateway_REAL_MODEL_Truthfulness_Fix_Report.md` | REAL_MODEL 真实性、TLS/HTTP 降级防护、残余 API 面 | E |
| `F_Endpoint_Credential_Redaction_Fix_Report.md` | endpoint userinfo/query 脱敏、Keystore、日志/错误/导出去敏 | F |
| `G_Sherpa_Lifecycle_Fix_Report.md` | finish 异常释放、并发、幂等、多实例、JVM 状态机限制 | G |
| `H_ABI_Fail_Closed_Fix_Report.md` | ABI 策略矩阵、preflight fail-closed、真机未证 | H |
| `I_External_Independent_Review_Signoff_Report.md` | **BLOCKED / NOT_SIGNED**，无外部审查签署 | I |
| `J_Git_Diff_Raw_Logs_Evidence_Package_Report.md` | 提交元数据、基线保护、日志/补丁/证据包说明 | J |
| `K_ARM64_Admission_Checklist.md` | 8 项准入条件逐项状态（6–8 NOT PASS） | K |
| `16KB_APK_Alignment_Verification_005.md` | 005 副本 ELF/ZIP 16KB、临时测试签名、verify、内容一致性 | 验收项 10 补充 |
| `SIGNING_AND_16KB_VERIFIABLE_PLAN_005.md` | 正式签名治理与 16KB 流水线可验证顺序 | 验收项 10 补充 |
| `ISSUES_AND_PRIORITIES_005.md` | 已关闭/开放问题与 P0–P3 优先级 | 问题清单 |
| `EVIDENCE_INDEX.md` | 本索引 | 索引 |

## 2. 原始日志（`logs/`）

| 日志 | 用途 | 关键结果 |
|---|---|---|
| `01_baseline.log` | 005 启动基线检查 | 基线/分支/哈希记录 |
| `02_final_git_protection.log` | 最终 Git/refs/RC1 哈希复核 | 005 HEAD `d2d496c6`，主仓/受保护 refs/RC1 未变，工作树 clean |
| `10_governance_tests_initial.log` | governance 首轮 | 21 项（历史失败记录） |
| `10_governance_tests_final.log` | governance 最终 | 22/22 OK，1.373s；SHA-256 `8a144db4...a0a93` |
| `gov_tests.log` | 较早 governance 日志 | 22/22 |
| `t1_sherpa3.log` | T1 Java 全量 | 220/220，0 failures，0 skipped；SHA-256 `deec37c7...2130f` |
| `t2_build.log` | T2 Android 构建 | `BUILD SUCCESSFUL in 41s`；未签名 APK `e3e1d48c...15fb` |
| `50_windows_field_and_validation_evidence_005.log` | Windows 现场/隔离验证汇总 | 只读快照 + 验证事实 |
| `51_windows_field_readonly_detail_005.log` | Windows 现场只读细节 | 现场无治理文件、APK 哈希、进程/任务、备份/历史 |
| `52_windows_governance_tests_pass.log` | Windows governance 测试 | 22/22 通过 |
| `53_windows_governance_tests_first_attempt.log` | Windows governance 首轮 | 失败记录（`test_open_fd_is_fixed_during_serve` 平台断言） |
| `54_windows_instance_validation_final.log` | 隔离实例验证最终 | 19/19 PASS，`VALIDATION_EXIT=0`，FIELD_BEFORE=AFTER |
| `55_windows_instance_validation_first_attempt.log` | 隔离实例验证首轮 | 失败记录（断言名/路径） |
| `56_windows_validation_summary.json` | 19 项检查结果 | `passed=19, failed=0` |
| `57_windows_validation_audit.jsonl` | 隔离实例审计链 | seq 1–4，`chain_valid=true`，head `5e10ce24...f9c5` |
| `58_windows_field_copilot_history_005.log` | 现场历史/备份/23:03 复核 | 19:46/19:56 RC1/RC2 投递、22:44 AmapCar；关键哈希未变 |
| `60_16k_005_build_sha256.log` | 未签名 APK 哈希 | `e3e1d48c...15fb` |
| `61_16k_005_before_check.log` | 对齐前 16KB 检查 | ELF ok=true，ZIP ok=false，ok=false（退出 1） |
| `62_16k_005_align.log` | 对齐执行 | `align_apk_16k.py --in-apk --out-apk` |
| `63_16k_005_aligned_sha256.log` | 对齐后哈希 | `7c005c41...8911` |
| `64_16k_005_after_align_check.log` | 对齐后检查 | ok=true，4 `.so` offset mod 0 |
| `65_16k_005_keygen.log` | 临时测试密钥生成 | 临时测试密钥（验证后删除） |
| `66_16k_005_test_cert.log` | 临时测试证书 | Subject `CN=MG4X Review005 NonProduction 16KB Validation ONLY...`，SHA-256 `4690d503...9016` |
| `67_16k_005_sign.log` | 临时签名命令日志 | 测试签名生成 |
| `68_16k_005_verify.log` | apksigner 验证 | rc=0，v1=false、v2=true、v3=true，signer DN/SHA-256 |
| `69_16k_005_signed_sha256.log` | 临时签名 APK 哈希 | `a74b68d5...6875` |
| `70_16k_005_signed_check.log` | 签名后 16KB 检查 | ELF ok=true，ZIP ok=true，ok=true |
| `release_pipeline_005.zip` | 发送 Windows 验证的源码包 | SHA-256 `542fd761...ee6aeb` |

## 3. 补丁（`patches/`）

| 文件 | 内容 | SHA-256 |
|---|---|---|
| `005_remediation_full.patch` | `git diff --binary a2c9d11..d2d496c6` 完整 005 代码 diff | `56d0a81ec6762d178e2fc9c2fa96eebb9caf280fe18ed91c1525f0b086c555aa` |
| `005_remediation_commit.patch` | `git format-patch -1` 提交 patch | `6a90e78dfd3e8d789008ebea3e15dcc2a97563904b496be756a26bde00a7cb0f` |
| `005_diffstat.txt` | `git diff --stat` | 见 `SHA256SUMS.txt` |
| `005_changed_files.txt` | `git diff --name-status`（27 文件） | 见 `SHA256SUMS.txt` |

## 4. 证据文件（`evidence/`）

- `git_commit_metadata.txt`：branch/commit/parent/tree/subject/diff patch 哈希。
- `16k_005/16k_before.json`：对齐前 4 个 `.so` ELF/PT_LOAD/ZIP data offset 详情。
- `16k_005/16k_after_align.json`：对齐后详情（offset mod 16384=0）。
- `16k_005/16k_signed.json`：临时测试签名后详情（仍 aligned）。
- `16k_005/entry_consistency.json`：21/21/24 条目清单与内容一致性（`dex_consistent=true`、`resources_consistent=true`、`native_libs_consistent=true`、`content_diff...=[]`、`order_aligned_vs_signed=false`）。
- 本地 `evidence/16k_005/*.apk`、`*.idsig`、`extract_before/after/signed/`：仅临时核验副本，**不发布、不放入证据 zip**；其中 `005-aligned-signed-TEST-ONLY.apk` 由临时非生产测试证书签名，不是 RC4/发布物。

## 5. 关键哈希速查

| 对象 | SHA-256 |
|---|---|
| 005 HEAD commit | `d2d496c62e7e53bcc60aa769e40d3b454fa8e366` |
| 005 完整 diff | `56d0a81ec6762d178e2fc9c2fa96eebb9caf280fe18ed91c1525f0b086c555aa` |
| RC1 APK（未动） | `bf2c7fe9db3b6d8e4a67f8967f8c59612029534a8b51b3f9b625b1692dd4f1e6` |
| RC1 SHA256SUMS（未动） | `cd1ff6e253323e7bdb140389262f89f7b16fd05fa81920fb784cf03b2e9c79a6` |
| T2 未签名 005 APK | `e3e1d48cfa178325d5a03e090ab9d3eb8fd86ad6867bd941706e64fdd9de15fb` |
| 16KB 对齐后未签名 005 APK | `7c005c41f944ccb09b6a8601145d7733a3ff66876be7c1cb00574aa111cb8911` |
| 临时测试签名 005 APK（非发布） | `a74b68d56987eb9407071267e5b25d3588185e8f5a5e747048f196a1d1016875` |
| 005 DEV 公钥 PEM | `ce6c67c199033a207a716f56fa0df8079c6b217315922728f6f3a2dba10be20b` |
| 005 DEV 公钥指纹 | `71200335afde57c5f2a7e2aaec6477a01bcfc581024944d8c8971e9de1ee0377` |
| Windows 隔离实例审计记录摘要 | `5e10ce24b6272d6c7b286c6792ac56a4f68d27a9548300dc1baf2d91a683f9c5` |

## 6. 复核边界

- 本索引所列均为当前 VM/Windows 本地证据；未包含外部独立审查签署（`I` 为 `BLOCKED/NOT_SIGNED`）。
- 未执行 T3/T4/T5；未部署 Windows 现场；未生成 RC4、未发布 APK、未轮换密钥。
- 所有校验以 `SHA256SUMS.txt` 为准；若重建证据 zip，请重新生成清单并在交付消息中记录 zip SHA-256。