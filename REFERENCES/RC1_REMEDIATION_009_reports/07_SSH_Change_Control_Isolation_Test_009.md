# G. SSH 与现场变更控制隔离测试报告

- 生成时间：2026-12-26（UTC+8）
- 测试性质：**独立目录隔离验证（SIMULATED）**；只验证控制模型，不是 Windows 现场验证，不是生产 WORM/HSM 验证。
- 测试工具：`release-pipeline/tests/change_control_validation_009.py`（分支 `feature/rc1-remediation-009`，commit `8bf1158940279ab49d2ab1c9afd22c3c95bbeeae`；仅新增测试 harness，未修改任何生产代码）。
- 隔离工作目录：`/home/user/Doubao/chats/38461947471314178/RC1_REMEDIATION_009/isolated_change_control_20261226/`
- 结果文件：`validation_report_009.json`；执行日志：`logs/03_isolated_validation_009.log`。
- 既有治理回归：`logs/04_existing_governance_tests_009.log`，`python3 -m unittest -v test_governance.py test_governance_006.py`，**Ran 43 tests in 2.798s OK**（含少量 ResourceWarning，不影响判定）。

## 1. 测试环境与现场环境区别（必须明示）

| 维度 | 本隔离测试 | 真实 Windows 现场 |
|---|---|---|
| 主机 | Linux VM（`vefaas-...-sandbox`，x86_64） | Windows 主机 `YI`（Tailscale `yi`） |
| 目录 | `RC1_REMEDIATION_009/isolated_change_control_20261226/` 新建独立目录 | `C:\Users\29436\MG4-APK-Injector`；**未使用、未写入** |
| 身份 | 合成身份 registry：`fp_alice`→alice、`fp_bob`→bob、`fp_shared`→共享、`fp_unknown`→未知；Linux `nobody`(uid 65534) 做低权限拒绝测试 | Windows 本地账户 `29436`、Administrators、SYSTEM、`CodexSandboxUsers`、未知 SID |
| 公钥/签名 | 临时生成的 Ed25519 **测试授权钥匙**（非 SSH 私钥、非生产密钥）；授权签名用于测试规则/发布门 | 真实现场旧注入器无授权签名；真实 SSH 公钥 `Hv0w...` 未用于本测试 |
| SSH/Tailscale | **未使用真实 SSH 私钥，未连接 muse，未修改/使用真实 Tailscale 配置**；身份映射用本地合成 registry 模拟 | sshd PID 5892、muse `100.101.178.3`、Tailscale 账户 |
| 远端锚 | 进程内 `InMemoryWormAnchor` / 本地 mock HTTPS（`local_https_anchor.py`） | 无远程 WORM 服务（`remote_audit_anchor.json` `NOT_CONFIGURED`） |
| 服务 | Python mock 服务，仅测试进程内信号/权限；`sudo -n -u nobody` | 旧 `proxy_server.py` PID 43988 + `MG4APKProxy` 计划任务 |
| 结果属性 | **全部 SIMULATED**；12/12 PASS 只证明“在受控隔离模型中控制成立/失败关闭成立” | 现场权限、服务控制、审计归因 **NOT_TESTED**；现场治理 **FAIL** |

> 边界声明（报告内原话）：`Isolated Linux VM simulation only. No Windows field/task/ACL/SSH/Tailscale or production WORM/HSM was accessed or changed. PASS here is SIMULATED, not a real field or production verification.`

## 2. 12 场景验证结果

| # | 验证场景（harness 名称） | 结果 | 关键观测/断言 | 状态 |
|---:|---|---|---|---|
| 01 | 不同账户访问权限差异（`different_accounts_have_different_permissions`） | PASS | `nobody_read_ok=True`；`nobody_write_ok=False errno=13`；哈希未变 `hash_unchanged=True`；owner 可写 `owner_write_ok=True` | **SIMULATED PASS** |
| 02 | 不同公钥映射不同审计主体（`different_public_keys_map_to_different_audit_subjects`） | PASS | `alice=fp_alice/alice`、`bob=fp_bob/bob`；审计主体 `['alice','bob']` 区分 | **SIMULATED PASS** |
| 03 | 共享公钥不能冒充不同自然人（`shared_public_key_cannot_impersonate_different_person`） | PASS | `identity_status=SHARED_KEY`；`subject=UNKNOWN_SHARED_KEY`；发布门 `DENY reasons=['identity_not_unique_or_UNKNOWN']` | **SIMULATED PASS** |
| 04 | 未授权修改文件被拒绝（`unauthorized_modification_of_file_denied`） | PASS | `ok=False errno=13 PermissionError`；`hash_unchanged=True` | **SIMULATED PASS** |
| 05 | 未授权重启服务被拒绝（`unauthorized_service_restart_denied`） | PASS | `ok=False errno=1 PermissionError`；`service_alive=True` | **SIMULATED PASS** |
| 06 | 未授权覆盖配置被拒绝（`unauthorized_config_replacement_denied`） | PASS | 文件写 `nobody_write_ok=False`；哈希未变；治理层拒绝 `authorization signature verification failed`；规则/审计未变 | **SIMULATED PASS** |
| 07 | 文件变更能关联进程和审计事件（`file_change_associated_with_process_and_audit_event`） | PASS | 合法 `apply_rule_switch`：`rule_change pid=3394`（与 harness PID 同）；旧/新 SHA 记录；`audit_valid=True`；重启事件 ID `3704cff6-...`；审计含 `pid/os.getpid`、新旧 SHA、备份、restart | **SIMULATED PASS** |
| 08 | 审计记录缺失时发布流程拒绝（`missing_audit_records_blocks_release`） | PASS | 缺审计 `missing_gate=DENY reasons=['audit_records_missing']`；正常 `present_gate=ALLOW` | **SIMULATED PASS** |
| 09 | 审计日志整体回放能够被识别（`audit_log_wholesale_replay_detected`） | PASS | 本地哈希链回滚后仍 `local_chain_after_rollback_valid=True`；但远程锚 `replay_gate=DENY reasons=['remote_anchor_check_failed:AuditAnchorMismatch']`；恢复后 `ALLOW`；`head_seq=1` | **SIMULATED PASS** |
| 10 | 旧授权不能对新文件生效（`old_authorization_does_not_apply_to_new_file`） | PASS | 旧授权 expected `22146ce8...` 对新 APK actual `ad7d5239...` 被拒（`APK SHA-256 mismatch`）；发布门 DENY；恢复后匹配 | **SIMULATED PASS** |
| 11 | 文件 ACL 被意外扩大时能够检测（`unexpected_acl_broadening_detected`） | PASS | 0644→0666 后 `drift=True`；发布门 `DENY reasons=['acl_integrity_failed']` | **SIMULATED PASS** |
| 12 | UNKNOWN 主体不能自动获得发布权限（`unknown_subject_cannot_get_release_permission`） | PASS | `identity_status=UNKNOWN`；`subject=UNKNOWN_SUBJECT`；发布门 `DENY reasons=['identity_not_unique_or_UNKNOWN']` | **SIMULATED PASS** |

**汇总**：`total=12; pass=12; fail=0; unknown=0`。`boundary`: Linux VM simulation only；`field_touched` 应为 false（harness 记录）；`real_ssh_or_tailscale_used` 应为 false。测试结束后 harness 已停止 mock 服务（最终重跑确认 mock PID 3395 退出）。

## 3. 与 009 要求的逐项对应

| 009 验证要求 | 覆盖场景 | 结果属性 |
|---|---|---|
| 1. 不同账户访问权限差异 | 01 | SIMULATED PASS |
| 2. 不同公钥对应不同审计主体 | 02 | SIMULATED PASS |
| 3. 共享公钥无法冒充不同自然人身份 | 03 | SIMULATED PASS |
| 4. 未授权修改文件被拒绝 | 04 | SIMULATED PASS |
| 5. 未授权重启服务被拒绝 | 05 | SIMULATED PASS |
| 6. 未授权替换配置被拒绝 | 06 | SIMULATED PASS |
| 7. 文件变更能够关联进程和审计事件 | 07 | SIMULATED PASS |
| 8. 审计记录缺失时发布流程拒绝执行 | 08 | SIMULATED PASS |
| 9. 审计日志整体回放能够被识别 | 09 | SIMULATED PASS |
| 10. 旧授权不能对新文件生效 | 10 | SIMULATED PASS |
| 11. 文件 ACL 被意外扩大时能够检测 | 11 | SIMULATED PASS |
| 12. UNKNOWN 主体不能自动获得发布权限 | 12 | SIMULATED PASS |

## 4. 重要限制（不能写成现场验证）

- **不代表 Windows NTFS ACL/计划任务/服务控制已经过测试**：本测试用 Linux 文件读写权限和进程信号模拟，Windows 现场 `CodexSandboxUsers`、未知 SID、`29436` 的实际服务控制与文件写入仍需现场授权后验证。
- **不代表真实 SSH 身份链已解决**：身份 registry 是合成数据，测试只证明“共享公钥必须归 UNKNOWN 并阻断发布”“不同公钥应映射不同审计主体”的模型正确；真实 Windows OpenSSH 当前无会话级主体审计，`administrators_authorized_keys` 内容 BLOCKED。
- **不代表远程 WORM 已接入**：场景 09 使用 `InMemoryWormAnchor` / 本地 mock；真实远程服务 `NOT_CONFIGURED`，保留期限/删除保护/管理员权限均未配置。
- **不代表生产签名已接入**：测试使用临时 Ed25519 授权钥匙；生产 HSM/KMS/签名证书均 `NOT_CONFIGURED`。
- **未触碰现场/真实 SSH/Tailscale**：未连接 `muse`/`yi`，未修改真实 Tailscale 配置，未使用真实 SSH 私钥，未触碰 `C:\Users\29436\MG4-APK-Injector`。
- **测试工作目录含测试用私钥** `isolated_change_control_20261226/keys/authorization_009_test_only.private.pem`（mode 0600，仅测试、非 SSH/非生产）；最终证据 zip 将**排除**该测试私钥与 `field/` 含私钥目录，单独打包不含私钥的验证结果。

## 5. 同轮代码审查探针（独立于 12 场景）

`tools/probe_runtime_policy_009.py` 在独立复制目录 `evidence/probes/work_runtime_policy/` 运行，输出 `evidence/probes/runtime_policy_probe_009.json`：
1. `production_not_configured`：被拒 `ProductionTrustRootNotConfigured`（fail-closed）。
2. `dev_policy_api_result`：`mode=DEV, production_configured=false`；`runtime_accepts_dev_policy: accepted=true` → P1 配置绕过面。
3. `unsigned_patch_rule_change_accepted: accepted=true` → P1 签名未绑定 rules/patch。
4. `remote_anchor_publish_failure_leaves_new_rules: rules_changed_despite_failure=true; audit 1→2` → P2 fail-closed 不一致态。
这些是**代码审查发现**，不是现场验证，也不因 12/12 隔离 PASS 而被掩盖。

## 6. 复现命令

```bash
BASE=/home/user/Doubao/chats/38461947471314178
WT="$BASE/MG4X-NavVoice-Lab-wt/remediation009"
cd "$WT"
git rev-parse HEAD   # 8bf1158940279ab49d2ab1c9afd22c3c95bbeeae

# 1) 既有治理回归
cd "$WT/release-pipeline"
/opt/python3.12/bin/python3 -m unittest -v test_governance.py test_governance_006.py

# 2) 009 隔离测试（用新 work-dir，避免覆盖原始证据目录）
/opt/python3.12/bin/python3 tests/change_control_validation_009.py \
  --release-pipeline "$WT/release-pipeline" \
  --work-dir "$BASE/RC1_REMEDIATION_009/isolated_change_control_recheck_$$" \
  --unauthorized-user nobody
```

（完整 CLI 参数以 harness argparse 为准；原始 009 运行日志见 `logs/03_isolated_validation_009.log`。）

## 7. 结论

- **隔离控制模型：PASS（12/12，SIMULATED）**；控制拒绝、审计关联、回放检测、旧授权失效、ACL 漂移检测、UNKNOWN 主体阻断均在模拟环境成立。
- **现场 SSH/变更控制：NOT_TESTED**（009 未对现场实施任何测试或更改）；现场治理评级 **D / FAIL**。
- 本测试不能替代 Windows 现场验证，也不能替代生产 HSM/KMS/WORM 接入验证。