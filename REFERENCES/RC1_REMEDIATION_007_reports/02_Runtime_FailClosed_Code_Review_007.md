# 02. 运行时 Fail-Closed 强制化代码审查（007）

**范围**：`release-pipeline/injector/{release_authorization.py,trust_policy.py,remote_audit_anchor.py,governance.py,proxy_server.py,governance_cli.py}`、对应测试与 CI 适配。  
**方法**：独立阅读 007 diff（`patches/007_code.patch`）+ 运行测试。测试在第 3 节列示。应用层 Sherpa/Gateway/ABI 未在 007 修改，006 结论与残余项继续适用。

## 1. 关键修复确认

### 1.1 24 小时最大授权有效期 — PASS（代码 + 测试）
- `release_authorization.py` 新增 `DEFAULT_MAX_VALIDITY_HOURS = 24`。
- `check_payload_expiry(payload, now=None, max_validity_hours=None)`：
  - 拒绝 `bool`、非数字、`<= 0` 的上限；
  - 解析 `authorized_at`/`expires_at` 为带时区 UTC 时间；
  - 拒绝 `expires_at <= authorized_at`；
  - 强制 `expires_at - authorized_at <= max_validity_hours`（默认 24h），超限抛出明确错误 `authorization validity window exceeds maximum ...`；
  - 继续拒绝已过期授权。
- `verify_authorization_document` / `verify_release_authorization` 增加 `max_validity_hours` 并向 `check_payload_expiry` 透传。
- `governance._manifest_max_validity_hours`：默认 24；拒绝非法、非数字、bool、`<=0` 或 `>24` 的 manifest 策略值；传给 `_resolve_authorization`。
- `tools/authorize_release.py` 在签名前调用 `check_payload_expiry(payload)`，因此未指定 `--expires-at` 时默认 `+24h`，指定超过 24h 时在签名前拒绝。
- 测试覆盖：超 24h 拒绝且拒绝事件锚定、恰好 24h 接受、`authorization_max_validity_hours=48` 拒绝、API 与 governance 双重强制。

**结论**：24h 策略已从"文档声明"变为验证器强制，且默认不可绕过；传参只允许收紧（正数）而不允许关闭。

### 1.2 Trust policy 删除可选回落 — PASS（代码 + 测试）
- `trust_policy.load_policy` / `validate_anchor`：空或非字符串路径直接 `TrustPolicyError`。
- `governance.validate_rules_authorized`：
  - 解析 `authorization_pubkey`（参数或 `PROXY_AUTHORIZATION_PUBKEY`），缺失即失败；
  - **强制** `trust_policy_path` 非空，先 `tp.validate_anchor(effective_pubkey, trust_policy_path)`，再解析授权；不再存在"未传 policy 则跳过"的分支；
  - 任何 policy 校验异常（`TrustPolicyError`/`OSError`）转为 `GovernanceError`，在运行时拒绝启动/serve。
- `validate_rules_for_candidate`、`startup_audit`、`apply_rule_switch` 均增加并传递 `trust_policy_path`。
- `proxy_server.Rules.__init__`：`self.trust_policy_path` 缺失直接抛出 `GovernanceError("trust policy path is required; legacy no-policy startup is removed")`。

**结论**：运行时与 CLI 不再存在 trust policy 漏配后回落 legacy 的路径；`production_trust_policy.json` 仍 `NOT_CONFIGURED`，显式传入即拒绝（隔离验证已证）。

### 1.3 Remote audit anchor 删除可选回落 — PASS（代码 + 测试）
- `remote_audit_anchor.load_remote_anchor_config`：空/非字符串路径拒绝。
- `verify_local_against_remote` / `publish_local_head`：`anchor is None` 直接 `RemoteAnchorConfigError`，无本地-only 回落。
- `governance.apply_rule_switch`：
  - 强制 `trust_policy_path` 非空、`remote_anchor is not None`；
  - 先验证新规则与授权，再备份旧规则、原子替换规则、追加 `rule_change` 审计（含 actor、旧/新规则哈希、candidate、authorization_id、APK SHA）；
  - 审计后调用 `publish_local_head` 到远端锚；失败抛 `GovernanceError`。
- `proxy_server.Rules.__init__`：
  - 缺少 `remote_anchor_config` 且未注入 `remote_anchor` 直接拒绝启动；
  - 构造 `HttpWormAnchorClient`；启动前 `verify_local_against_remote(..., allow_empty_bootstrap=True)`；
  - 启动成功追加 `startup` 审计后 `_anchor_publish()`；
  - `_anchor_verify/_anchor_publish` 在 `remote_anchor is None` 时抛错，不再静默跳过；
  - 每次 `verify_for_serve` / open-fd serve 前后保持锚校验/发布；拒绝事件记录 `serve_refused` 后 best-effort 同步锚。
- `governance_cli`：
  - `verify`：`--trust-policy`、`--remote-anchor-config`、`--audit` 必填；先校远端锚，再验证 rules/授权；成功写 `verify_ok` 并发布 head；失败写 `verify_rejected` + best-effort publish，返回 2；
  - `apply-rules`：`--trust-policy`、`--remote-anchor-config`、`--audit` 必填；切换前先校远端锚，再调用 `apply_rule_switch`；
  - `status`：`--remote-anchor-config` 必填，强制 `verify_local_against_remote` 并输出 `remote_anchor_enforced=true`。

**结论**：007 之后运行时/CLI 不存在"未配置远程锚仍仅本地校验"的合法路径；真实远程锚未配置时 fail-closed。

### 1.4 其他安全属性复核 — PASS（代码层）
- `validate_rules_authorized` 继续拒绝 RC2/RC3（`BLOCKED_CANDIDATES`）、`FROZEN/QUARANTINED`、CN=probe 证书指纹、`verify_file=False`、APK 路径越界、serve 文件与 manifest 不一致、patch 规则引用本地文件、APK SHA 不匹配、授权身份字段不匹配。
- `open_verified_apk` 仍对**同一打开 fd**做 SHA-256 并与授权/清单比对，serve 使用该 fd，未退化为先校验后按路径重开。
- `AuditLog` 仍保持哈希链 + 进程内/跨进程锁 + `.head` 锚；CLI 决策/启动/投递/拒绝全部记录。
- `local_https_anchor.py` 仅为测试/CI 替身；未引入生产代码后门；生产 remote config 仍 `enabled=false/NOT_CONFIGURED`。

## 2. 代码审查发现的残余问题（不构成本轮关键代码缺陷）

1. **P2 — 规则切换与远端锚发布非原子**：`apply_rule_switch` 在本地规则替换并追加审计后才调用 `publish_local_head`；若远端锚发布失败，本地规则已变更、本地审计链已前进、远端锚停留旧 head，命令返回错误。后续任何启动/verify/status 会因 head 不匹配 fail-closed，不会未授权服务；但需人工用可达锚发布本地 head 修复。建议后续增加"审计链锚定恢复/只读诊断"流程，并记录前后哈希/操作者；当前行为已如实记录，不构成绕过。
2. **P3 — `NaN` 上限输入**：`_manifest_max_validity_hours` 对 Python `json` 可解析的 `NaN` 未显式 `math.isfinite` 拒绝；下游 `datetime.timedelta(hours=nan)` 会抛 `ValueError` 并 fail-closed（CLI 捕获返回 2；Rules 捕获记 `startup_refused`），不存在绕过，但错误类型不够规范。建议后续显式拒绝非有限数。
3. **P3 — CLI 配置错误审计缺口**：`verify` 中 `_remote_client(args.remote_anchor_config)` 位于内部 `try` 之前；若 anchor config 本身无效，返回 2 但不会写 `verify_rejected`。属于配置错误路径，建议后续统一审计。
4. **P3 — `SERVABLE_STATES` 仍含 `CANDIDATE`**：设计允许带签名授权的 CANDIDATE 服务；`APPROVED` 字段本身仍不可作为授权。与 006 记录一致，需治理方明确是否要求仅 APPROVED（当前未改策略，避免破坏既有兼容性）。
5. 以上均为非关键残余；未发现 007 改动引入可绕过 007 强制策略、远端锚、24h 上限或 APK 哈希绑定的缺陷。

## 3. 测试执行结果与证据

| 测试 | 结果 | 时间 | 证据 |
|---|---|---|---|
| `release-pipeline/tests/test_governance_006.py` | **17/17 PASS**（1.229s） | 2026-12-25 | `logs/10_governance_007_tests.log` |
| `release-pipeline/tests/test_governance.py` | **26/26 PASS**（2.080s） | 2026-12-25 | `logs/11_governance_005_regression.log` |
| JVM 全量 `scripts/build_and_test.sh` | **223/223 PASS**（failures=0, skipped=0） | 2026-12-25 | `logs/20_junit_all_007.log` |
| Windows 隔离实例 `windows_instance_validation_007.py` | **35/35 PASS**（VM 模拟 35/35；Windows 实机隔离 35/35） | 2026-12-25 | `evidence/windows_validation_007/validation_summary_007.json` |
| 16KB/签名 CI test 模式 | **SIMULATED PASS**（退出 0） | 2026-12-25T15:50:33Z 完成 | `logs/30_ci_007_test_pipeline.log`、`evidence/ci_007_test_report.json` |
| 16KB/签名 CI production 模式 | **NOT_CONFIGURED**（退出 3） | 2026-12-25T15:50:33Z | `logs/31_ci_007_production_mode_block.log`、`evidence/ci_007_production_report.json` |

JVM 分布：`voice_core_and_round6=126`、`host_adapters=6`、`copilot_core=37`、`proto_a_navbridge=41`、`proto_b_voicecoop=13`，合计 223。

**测试边界**：治理测试与 Windows 隔离使用合成 APK 与本地测试 HTTPS 锚；不证明真实 WORM 服务、生产 HSM/KMS、真实 ARM64 native/Keystore/TLS 行为。测试结果不能替代外部独立审查或现场部署验证。