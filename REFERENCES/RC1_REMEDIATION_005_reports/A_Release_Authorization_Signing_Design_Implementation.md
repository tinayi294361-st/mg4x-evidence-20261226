# A. 发布授权签名设计与实现报告（MG4X-RC1-REMEDIATION-005）

- **状态：实现完成并通过本环境 T1/Windows 隔离验证；生产信任锚尚未建立（待审批/待外部独立审查）。**
- 对应提交：`feature/rc1-remediation-005` @ `d2d496c62e7e53bcc60aa769e40d3b454fa8e366`（父提交 `a2c9d116bcb1db82dac34e384aa36ee001726758`）
- 本轮未生成生产证书、未轮换密钥、未发布 APK、未覆盖 Windows 现场。

## A-1. 要解决的 004 遗留问题

004 治理版只有本地明文 `release_manifest.json` / `store_rules.json` 与 `APPROVED` 状态检查；任何能写本机文件的人都可以把候选改为 `APPROVED` 或替换规则，注入器无法区分发布者授权和本地编辑。005 的目标是：**本地清单与规则不再被信任为发布授权来源，必须额外提供由受控发布信任锚签发的授权，并绑定 APK 哈希、包身份与源码提交。**

## A-2. 设计与实现

### A-2-1. 信任锚与签名工具（私钥不进入注入器）

| 项 | 实现 / 证据 |
|---|---|
| 公钥 | `release-pipeline/trust/release_authorization_public_DEV_005.pem`，Ed25519；SubjectPublicKeyInfo DER SHA-256 指纹 `71200335afde57c5f2a7e2aaec6477a01bcfc581024944d8c8971e9de1ee0377`，PEM 文件 SHA-256 `ce6c67c199033a207a716f56fa0df8079c6b217315922728f6f3a2dba10be20b`（`trust/README.md`） |
| 性质 | **DEV/TEST ONLY**：临时生成的测试锚，私钥生成于仓外临时目录并在复制公钥后删除；不是生产信任锚，不能用于生产发布 |
| 签名工具 | `release-pipeline/tools/authorize_release.py`：可 `generate-key` / `sign`；只输出公钥/授权 JSON，不部署到注入器；拒绝把私钥写入 `release-pipeline/injector` 路径（本环境布局编译期路径检查） |
| 注入器角色 | 只包含验签模块 `release-pipeline/injector/release_authorization.py`，**不包含签名代码与私钥**；公钥由 `--authorization-pubkey` / `PROXY_AUTHORIZATION_PUBKEY` 或只读供给路径传入 |

### A-2-2. 授权载荷（12 个必填字段，任一缺失/格式错误拒绝）

Ed25519 detached 签名，签名输入为 `json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)` UTF-8 字节。必填字段：

1. `authorization_id`
2. `candidate_id`
3. `apk_sha256`（64 位小写 hex）
4. `package_name`
5. `version_code`（正整数）
6. `version_name`
7. `git_commit`（40 位小写 hex）
8. `git_tag`
9. `signer_cert_sha256`（64 位小写 hex）
10. `authorized_at`（ISO-8601 UTC）
11. `authorized_by`
12. `purpose`

`release_authorization.py` 还检查 `signature_algorithm` 必须为 `Ed25519`，签名值有效 base64 且验签通过；`authorized_at` 不能为 `REPLACE_ME` 等占位值。

### A-2-3. 注入器运行时校验（fail-closed）

新增 `release_authorization.py` 与改造后的 `governance.py`：

- **强制签名**：`verify_release_authorization()` 要求提供公钥文件；公钥缺失/不可读/非法一律 `GovernanceError`，不存在 `--no-signature` 之类的绕过开关。
- **永久拒绝**：`RC2-QUARANTINED`、`RC3-QUARANTINED`、`FROZEN` / `QUARANTINED` 状态、`CN=probe` 证书主体，以及 `CN=probe` 指纹 `2b232959e69fa0630e953f9b787f74e7b25b15a4c210abcc36f2977926b15b1d`；即使持有合法签名也不能授权这些候选。
- **清单 `APPROVED` 不再单独生效**：`release_manifest.json` 中 `policy` 记录 `require_signed_release_authorization=true`、`forbid_manifest_approved_only=true`；只把状态改成 `APPROVED` 而无合法签名授权，`test_manifest_approved_without_signature_is_rejected` 验证拒绝。
- **设计取舍（需审阅确认）**：`governance.py` 的 `SERVABLE_STATES=("APPROVED","CANDIDATE")`。这是 005 “不信任 manifest `APPROVED`、由签名授权决定可服务性”的设计结果：`CANDIDATE` 或 `APPROVED` 只要有合法签名授权且所有字段/哈希匹配可服务；`FROZEN` / `QUARANTINED` 永远拒绝。它与 004 “必须 manifest `APPROVED`”的状态门禁不同，审阅时需确认这一策略取舍。
- **授权绑定**：验签后逐字段比对 manifest 的 `candidate_id`、`application_id`、`version_code`、`version_name`、`git_commit`、`git_tag`、`apk_sha256`、`signer_cert_sha256`；`apk_sha256` 另必须与磁盘 APK 实际 SHA-256 一致；不匹配拒绝。
- **规则与清单一致性**：`validate_rules_authorized()` 要求 `verify_file=True`（禁止关闭文件校验）、`rules.candidate_id` 显式存在、`rules.apk_path` 与 manifest 一致、`rules.apk_sha256` 与 manifest 一致、所有 `serve[*].file` 必须等于同一 APK、`patch` 规则不得引用本地文件、规则与清单路径必须同时提供；元数据缺失/规则指向其他 APK 一律拒绝。
- **每次服务前复核**：`proxy_server.Rules` 初始化与 `open_verified_for_serve` 都执行审计链 `assert_valid` + 授权校验 + 文件哈希校验；`open_verified_apk` 对同一打开 fd 计算 SHA-256 并返回该 fd，封堵 verify→open 路径替换 TOCTOU；失败默认拒绝并返回 HTTP 503 + 记录 `serve_refused`。
- **启动失败关闭**：`proxy_server.main()` 捕获 `GovernanceError` 后退出码 2，不启动服务。
- **CLI**：`governance_cli.py verify` / `apply-rules` 强制 `--authorization-pubkey`；`status`/`verify` 验证审计链；无效链返回非零。
- **规则切换**：`apply_rule_switch()` 要求正确的 `authorization_id` 与候选；校验当前审计链；备份旧规则；写 `rule_change` 审计事件（`old_rules_sha256`、`new_rules_sha256`、`old_candidate_id`、`new_candidate_id`、`actor`、`backup_path`、`authorization_id`、`authorization_sha256`、`requires_process_restart=true`），审计追加失败时恢复旧规则；不热加载，需重启。

## A-3. 验证结果

| 验证 | 结果 | 原始日志 |
|---|---|---|
| VM governance 单元测试 | 22/22 OK，1.373s | `logs/10_governance_tests_final.log`（SHA-256 `8a144db42a7df501ae0a4458b9d1ee0b8832f50c13d16a72a2fce88d6a7a0a93`） |
| Windows 治理单测（独立目录） | 22/22 通过 | `logs/52_windows_governance_tests_pass.log` |
| Windows 隔离实例端到端验证 | 19/19 通过 | `logs/54_windows_instance_validation_final.log`、`logs/56_windows_validation_summary.json`、`logs/57_windows_validation_audit.jsonl` |
| 首轮失败记录（保留真实性） | VM 首轮 21 项；Windows 首轮断言路径/事件名不匹配 | `logs/10_governance_tests_initial.log`、`logs/53_windows_governance_tests_first_attempt.log`、`logs/55_windows_instance_validation_first_attempt.log` |

**关键拒绝场景测试（`release-pipeline/tests/test_governance.py`，22 项）**：
`test_manifest_approved_without_signature_is_rejected`、`test_valid_signed_candidate_serves_and_approved_flag_not_trusted`、`test_missing_public_key_fails_closed`、`test_tampered_signature_and_wrong_public_key_rejected`、`test_replace_apk_or_copy_old_authorization_rejected`、`test_rules_tamper_rejected`、`test_rc2_rc3_and_probe_cert_always_rejected`、`test_manifest_metadata_and_rules_basic_checks_preserved`、`test_open_fd_is_fixed_during_serve`、`test_rule_switch_requires_signed_auth_backup_and_audit`、`test_patch_rule_file_reference_rejected`、`test_authorization_tool_refuses_private_key_inside_injector` 等。

**Windows 隔离实例独立验证（`windows_instance_validation.py`）**：在 `C:\Users\29436\MG4X-Injector-005-Validation` 部署提取副本（拒绝写入现场 `C:\Users\29436\MG4-APK-Injector`），临时 Ed25519 密钥生成于注入器目录外、验证后删除；合成非发布测试 APK；覆盖签名授权、CLI verify、错误公钥拒绝、APK 篡改拒绝、规则哈希篡改拒绝、未知 APK 隔离拒绝、未授权候选拒绝、`apply-rules` 审计切换（备份 + actor + old/new rules SHA-256）、启动/服务 open fd/审计链、status、私钥拒绝写入注入器目录，共 19 项全过。审计链 `seq` 1–4、`chain_valid=true`，记录摘要 `5e10ce24b6272d6c7b286c6792ac56a4f68d27a9548300dc1baf2d91a683f9c5`。

## A-4. 审查结论与残余风险

**已确认修复（本环境可验证的范围）**：发布授权不再能靠本地 manifest `APPROVED` 或改规则绕过；未签名/错签/错公钥/缺失公钥/APK 被替换/旧授权复制/RC2/RC3/probe 证书均默认拒绝；每次服务前有 SHA-256 与审计链校验。

**残余问题**：
1. **P1（生产前必需）**：当前信任锚是 DEV 测试公钥；生产 HSM/KMS 信任锚、双人控制、公钥 out-of-band 供给尚未建立，不能把当前公钥视为生产锚。
2. **P2**：本地 `release_manifest.json`、`store_rules.json`、审计日志与 `.head` 仍是本机文件；签名授权保护 APK 身份与发布决策，但如果攻击者同时替换历史审计和 `.head`，本地链自洽性无法独立发现（见 B 报告）；生产需要远程/WORM anchor 或定期外部锚定。
3. **P3（工具路径防护局限）**：`authorize_release.py` 只拒绝把私钥写进其自身布局下的 `release-pipeline/injector` 目录；部署到任意路径（如 Windows 实例副本）时不能靠该路径检查阻止私钥落盘。运行纪律必须是**签名机/HSM 与注入器主机分离，注入器主机永不产生或保存私钥**。
4. **P0（治理阻塞，非代码缺陷）**：外部独立审查尚未签署（K1 `BLOCKED/NOT_SIGNED`），Windows 现场仍是未治理版本；详见 I/C/K 报告。

## A-5. 证据

- 代码：`release-pipeline/injector/release_authorization.py`、`release-pipeline/injector/governance.py`、`release-pipeline/injector/governance_cli.py`、`release-pipeline/injector/proxy_server.py`、`release-pipeline/tools/authorize_release.py`
- 清单与信任锚：`release-pipeline/manifest/release_manifest.json`、`release-pipeline/trust/README.md`、`release-pipeline/trust/release_authorization_public_DEV_005.pem`
- 测试与日志：`logs/10_governance_tests_final.log`、`logs/52_windows_governance_tests_pass.log`、`logs/54_windows_instance_validation_final.log`、`logs/56_windows_validation_summary.json`、`logs/57_windows_validation_audit.jsonl`
- 完整 diff：`patches/005_remediation_full.patch`