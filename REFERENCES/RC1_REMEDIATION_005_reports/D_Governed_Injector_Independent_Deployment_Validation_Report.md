# D. 治理版注入器独立部署验证报告（MG4X-RC1-REMEDIATION-005）

- **状态：在独立目录/独立临时密钥/合成测试 APK 上 19/19 通过；不是现场部署，不是生产验证，不构成外部独立审查。**
- 验证脚本：`release-pipeline/tests/windows_instance_validation.py`（随提交 `d2d496c62e7e53bcc60aa769e40d3b454fa8e366` 入库）
- 验证环境：Windows 环境 `client:582478:1470518639728419`，独立根目录 `C:\Users\29436\MG4X-Injector-005-Validation`，未写入现场 `C:\Users\29436\MG4-APK-Injector`
- 原始记录：`logs/54_windows_instance_validation_final.log`（SHA-256 `465e0d678776d70131eec66091e44bcead1965c870f95d51a1bc6c091af4b5af`）、`logs/56_windows_validation_summary.json`、`logs/57_windows_validation_audit.jsonl`；首轮失败记录 `logs/55_windows_instance_validation_first_attempt.log` 保留。

## D-1. 测试环境与材料

| 项目 | 内容 |
|---|---|
| 上送包 | `release_pipeline_005.zip`（同 `logs/release_pipeline_005.zip`），SHA-256 `542fd761d287ad30d8c4ba4e05dc5d52a322bed275211452c1763366c9ee6aeb`，上传 URL `https://aka.doubaocdn.com/s/zqYggDUXLz` |
| 实例目录 | `C:\Users\29436\MG4X-Injector-005-Validation\instance-005b`（独立于现场） |
| 临时签名密钥 | Ed25519 开发密钥生成于注入器目录之外；公钥指纹 `1ae10db7d5bda421b236fb26b735166a2ca22a08ab0d6f1727eed0f49095ffe4`；验证结束删除 `keys-dev-005`、`keys-dev-005b` 中全部临时私钥 |
| 测试 APK | 脚本合成的非发布测试 APK（非 RC1/RC2/RC3/RC4，不用于真实分发）；配合同步生成的签名授权、rules、manifest |
| 隔离断言 | 脚本拒绝写入现场 `C:\Users\29436\MG4-APK-Injector`；现场两次快照哈希未变（见 C 报告） |

## D-2. 19 项验证内容与结果

| # | 验证项（`logs/56_windows_validation_summary.json` 的 `checks[].name`） | 结果 |
|---:|---|---|
| 1 | `generate_key_outside_injector`：在注入器目录外生成临时 Ed25519 密钥，公钥指纹 `1ae10db7...95ffe4` | PASS |
| 2 | `wrong_key_generated`：生成错误公钥/私钥 | PASS |
| 3 | `sign_valid_candidate_authorization`：签名授权 `AUTH-WIN-VALIDATION-005` 绑定合成 APK | PASS |
| 4 | `cli_verify_signed_candidate`：治理 CLI `verify` 通过并输出授权 ID | PASS |
| 5 | `tool_verify_signed_candidate`：`authorize_release.py verify` 通过 | PASS |
| 6 | `wrong_public_key_rejected`：错误公钥验签拒绝 | PASS |
| 7 | `tampered_apk_rejected`：APK 篡改拒绝 | PASS |
| 8 | `tampered_rules_hash_rejected`：规则 apk_sha256 与 manifest 不一致拒绝 | PASS |
| 9 | `unknown_apk_isolated_rejected`：未知 APK 路径隔离拒绝 | PASS |
| 10 | `unauthorized_candidate_rejected`：未授权候选拒绝 | PASS |
| 11 | `rule_switch_signed_backup_audit_actor_hashes`：`apply-rules` 写 `rule_change`，含 actor、old/new rules SHA-256、authorization 绑定、备份路径、`requires_process_restart=true` | PASS |
| 12 | `rule_switch_backup_created`：生成 `store_rules.json.bak-governed-20261225-145835-22856` | PASS |
| 13 | `runtime_rules_startup_serve_open_fd_audit`：重启加载、`startup`、open fd `serve_verified` 审计 | PASS |
| 14 | `audit_chain_status_valid`：审计链 4 条、`chain_valid=true`、`head_record_sha256=5e10ce24...f9c5` | PASS |
| 15 | `audit_log_preserved_sequence`：事件序列 `['rule_change','startup','serve_verified','serve_verified']` | PASS |
| 16 | `post_switch_rules_verify_ok`：切换后规则/候选复验通过 | PASS |
| 17 | `signer_refuses_private_key_inside_injector`：签名工具拒绝私钥位于仓库 injector 路径内 | PASS |
| 18 | `no_private_key_material_in_instance_injector`：实例 injector 目录仅 4 个脚本，无私钥材料 | PASS |
| 19 | `field_has_no_release_manifest_and_unchanged_by_validation`：现场无 manifest 且验证前后现场文件哈希一致 | PASS |

**补充**：脚本另会生成合成非发布测试 APK 并配合同步 manifest/rules；`logs/56_windows_validation_summary.json` 末尾 `passed=19, failed=0`；`logs/54...` 记录 `FIELD_BEFORE`/`FIELD_AFTER` 现场哈希一致。

**实际审计记录**：`logs/57_windows_validation_audit.jsonl`，`seq` 1–4，链校验 `chain_valid=true`；记录摘要 `5e10ce24b6272d6c7b286c6792ac56a4f68d27a9548300dc1baf2d91a683f9c5`；规则切换备份 `store_rules.json.bak-governed-20261225-145835-22856`。

## D-3. 首轮失败与修复（保留真实性）

首轮 harness 断言不匹配（事件名 `rule_change` 与脚本预期不一致、old/new 字段名、签名工具检查的是 `release-pipeline/injector` 路径而非任意部署副本路径）导致首轮未全过；已修正验证脚本断言并在最终运行 19/19 通过。首轮原始日志 `logs/55_windows_instance_validation_first_attempt.log` 保留，不删除。

同时确认了 A 报告 P3 残余：签名工具的“私钥不得位于 injector”检查只覆盖其仓库布局路径；对 relocated 部署副本不覆盖，生产必须依赖 HSM/KMS/主机隔离而非该路径检查。

## D-4. 结论

- 治理版注入器在 Windows 独立实例中具备：签名授权校验、APK SHA-256 绑定、未知/未授权/篡改拒绝、规则切换审计（含旧/新哈希与 actor/备份）、审计链启动/服务校验、CLI 验证；功能层面满足发布链治理预期。
- **不构成**：现场部署完成、生产信任锚验证、外部独立审查、真实 ARM64/车机运行测试。
- 下一步（需单独授权）：按现场备份与回滚方案部署到 `C:\Users\29436\MG4-APK-Injector` 并做部署后只读核验；同时配置生产信任锚与远程锚点。

## D-5. 证据

- `logs/54_windows_instance_validation_final.log`
- `logs/55_windows_instance_validation_first_attempt.log`
- `logs/56_windows_validation_summary.json`
- `logs/57_windows_validation_audit.jsonl`
- `logs/release_pipeline_005.zip`（SHA-256 `542fd761...ee6aeb`）
- 脚本：`release-pipeline/tests/windows_instance_validation.py`