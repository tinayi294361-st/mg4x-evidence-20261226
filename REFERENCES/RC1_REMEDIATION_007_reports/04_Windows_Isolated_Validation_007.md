# 04. Windows 隔离实例验证报告（007）

**状态：隔离实例验证 PASS（35/35）；现场部署 BLOCKED（未授权，未执行）**  
**边界：验证目录是独立隔离副本，不是现场目录；验证完成不改变现场旧版仍可投递的事实。**

## 1. 验证环境与路径

| 项 | 值 |
|---|---|
| 代码来源 | VM 007 分支 `86073c0` 的 `release-pipeline/`（`release_pipeline_007_code.zip` SHA-256 `6e44c626467ae929806e2fc51b220bc5eb2b40bd88f240b8d0b223b70174fa92`） |
| Windows 代码目录 | `C:\Users\29436\MG4X-Injector-007-Validation\src\release-pipeline` |
| 隔离实例目录 | `C:\Users\29436\MG4X-Injector-007-Validation\instance-007` |
| 密钥目录（注入器外） | `C:\Users\29436\MG4X-Injector-007-Validation\keys-007` |
| 解释器 | `C:\Users\29436\AppData\Local\Programs\Python\Python312\python.exe` |
| 原始输出 | `evidence/windows_validation_007/windows_validation_007.log`、`evidence/windows_validation_007/validation_summary_007.json`、`evidence/windows_validation_007_artifacts.zip`（SHA-256 `c1869a17d26eeaf9c343c9611c91ca028f7f729cab1d257ac938188b220d7d3e`） |

脚本先拒绝写入 `C:\Users\29436\MG4-APK-Injector`；所有合成 APK、策略、证书、审计、规则与本地 HTTPS 锚均在 `instance-007` 与 `keys-007` 内生成，运行后校验现场核心文件哈希/mtime 未变。

## 2. 验证结果（35/35 PASS，0 FAIL）

### A. 密钥与正常授权路径
1. `generate_key_outside_injector`：Ed25519 密钥生成在注入器目录外；私钥 119 bytes，指纹 `979e3b9e...625fa`。
2. `wrong_key_generated`：生成错误公钥用于负向测试。
3. `sign_valid_candidate_authorization_with_expiry`：短期测试授权签名成功，绑定合成 APK SHA `2e77cd6f...b334d`。
4. `tool_verify_signed_candidate`：`authorize_release.py verify` 通过。
5. `cli_verify_signed_candidate_with_policy_and_https_anchor`：`governance_cli.py verify` 通过，输出 `trust_policy_enforced=true`、`remote_anchor_enforced=true`。
6. `rule_switch_signed_backup_audit_actor_hashes_anchored`：`apply-rules` 成功，审计含操作者 `win-validation-agent`、旧/新规则哈希、candidate、authorization_id、APK 哈希；远端 head 增长。
7. `rule_switch_backup_created`：生成 `store_rules.json.bak-governed-*` 备份。
8. `audit_chain_and_remote_anchor_status_valid`：23 条审计链有效，`chain_valid=true`，head `a02f355e...46009`。
9. `audit_records_each_decision_type`：`verify_ok/verify_rejected/rule_change/startup/serve_verified/serve_refused` 均存在。
10. `audit_rejected_count_matches_negative_cases`：`verify_rejected=17`、`verify_ok=1`。
11. `local_and_remote_anchor_heads_match_after_runtime_test`：本地/远端/status 三方 head 一致。

### B. 强制参数与 fail-closed（缺失 policy / anchor / 生产配置）
12. `cli_rejects_missing_trust_policy`：CLI 缺 `--trust-policy` 参数解析即拒绝（usage error）。
13. `cli_rejects_missing_remote_anchor_config`：CLI 缺 `--remote-anchor-config` 拒绝。
14. `apply_rules_without_remote_anchor_rejected`：`apply-rules` 缺 remote anchor 参数拒绝。
15. `production_trust_policy_not_configured_fails_closed`：仓库生产策略返回 `production trust root NOT_CONFIGURED`。
16. `repo_remote_anchor_not_configured_fails_closed`：仓库远程锚 `NOT_CONFIGURED`，拒绝 local-only。
17. `runtime_startup_requires_trust_policy`：`Rules` 缺 trust policy 启动失败，`startup_refused` 已审计。
18. `runtime_startup_requires_remote_anchor_config`：`Rules` 缺 remote anchor config 启动失败，`startup_refused` 已审计。
19. `runtime_production_policy_not_configured_refused`：`Rules` 传入仓库生产策略拒绝启动。
20. `runtime_anchor_unavailable_fails_serve_and_startup`：本地 HTTPS 锚停用后 serve 与 startup 均因 `remote audit anchor unavailable: URLError` 拒绝。

### C. 授权/身份/APK/规则负向拒绝
21. `wrong_public_key_rejected_and_audited`：非 DEV 策略指纹公钥拒绝。
22. `expired_authorization_rejected_and_audited`：`2020-01-02T00:00:00Z` 过期授权拒绝。
23. `over_24h_authorization_rejected_and_rejection_anchored`：`24h31m > 24h` 拒绝并锚定拒绝事件。
24. `missing_expires_at_rejected`：缺 `expires_at` 拒绝。
25. `tampered_signature_rejected`：签名被改拒绝。
26. `identity_binding_mismatches_rejected`：身份绑定字段不匹配全部拒绝（`accepted=[]`）。
27. `tampered_apk_rejected_and_audited`：APK 篡改后 SHA 不匹配拒绝并审计。
28. `old_authorization_replay_after_apk_replacement_rejected`：换 APK 后旧授权重放因 `apk_sha256` 不匹配拒绝。
29. `tampered_rules_hash_rejected`：规则 `apk_sha256` 篡改拒绝。
30. `unknown_apk_default_rejected`：规则指向未在 manifest 中的未知 APK 拒绝。
31. `missing_authorization_rejected_and_audited`：缺授权记录拒绝并审计。

### D. 运行时 serve/open-fd/过期/密钥隔离/现场只读
32. `runtime_rules_with_policy_and_anchor_startup_serve_openfd_refused`：带 DEV policy+本地 HTTPS 锚正常启动、serve 成功；打开 APK fd 后篡改文件字节，再次 serve 被拒绝（`actual=4fbb34... expected=2e77cd...`）。
33. `runtime_startup_expired_denied_and_startup_refused_audited`：过期授权启动被拒，写入 `startup_refused`，链有效。
34. `no_private_key_material_in_instance_injector`：隔离注入器目录无 `.pem/.key` 文件（私钥在目录外 `keys-007`）。
35. `field_directory_unchanged_by_validation`：现场 `proxy_server.py`、`store_rules.json`、`proxy.log` 在验证前后 `sha256/size/mtime_ns` 完全相同（`proxy_server.py` `4c73b0a0...89d3`、`store_rules.json` `7d8b6c99...6528c`、`proxy.log` `b32b1db5...e7a5`）。之后现场在 23:50 又被外部流程更新为 v404，属于现场外部活动，与本隔离验证无关。

## 3. 测试边界与结论

- **证明**：007 强制 fail-closed 逻辑在 Windows 真实文件系统/进程环境下可执行；CLI 缺参数拒绝、生产策略 NOT_CONFIGURED 拒绝、本地 HTTPS anchor 不可用拒绝、24h 超限拒绝、篡改/重放/未知 APK 拒绝、审计哈希链与远端 head 对齐、隔离目录无密钥泄露。
- **未证明 / 未执行**：
  - 未部署/替换现场 `C:\Users\29436\MG4-APK-Injector`；
  - 使用的 APK 是合成测试文件（3,440 bytes），不是 RC 候选或真实 Android 包；
  - 本地 HTTPS 锚是测试替身，不是生产 WORM 服务；
  - 未测试 Windows 计划任务/服务方式启动治理版（隔离脚本直接调用 Python 子进程与模块）；
  - 未验证真实 HSM/KMS、真实远程锚 TLS 证书链、真实 ARM64 Android 运行。
- **结论**：隔离实现 PASS，现场部署 BLOCKED 等待授权。