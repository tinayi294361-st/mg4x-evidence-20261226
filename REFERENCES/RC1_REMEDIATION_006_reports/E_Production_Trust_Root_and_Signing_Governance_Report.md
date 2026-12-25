# E. 生产信任根设计与验证报告 / 正式签名治理方案（006）

**状态：设计/接口与模拟测试 PASS；真实生产信任根与生产签名 `NOT_CONFIGURED`（未建立、未验证）**  
**边界：本轮不执行密钥轮换、不发布 APK、不将 DEV 公钥或 RC1 测试证书认定为生产证书、不使用 CN=probe。**

## E-1 证书与密钥分类（明确区分）

| 对象 | 标识 / 用途 | 是否生产 | 证据 |
|---|---|---|---|
| RC1 测试签名证书 | Subject `CN=MG4X AI Copilot 2.0 RC Test Signing, O=MG4X, C=CN`，cert SHA-256 `0c13b1f66ad1486245a7f3c3522e976c70b7ecfb1b2b62f00d9cb82b29512fb8` | **否**，仅 RC1 测试/冻结基线使用；RC1 冻结后不得重签，也不能作为生产证书升级链 | `release-pipeline/manifest/release_manifest.json`；A 报告 |
| 005 DEV 发布授权公钥（Ed25519） | `release-pipeline/trust/release_authorization_public_DEV_005.pem`；公钥指纹 `71200335afde57c5f2a7e2aaec6477a01bcfc581024944d8c8971e9de1ee0377`；PEM SHA-256 `ce6c67c199033a207a716f56fa0df8079c6b217315922728f6f3a2dba10be20b` | **否**，DEV/隔离测试锚；对应临时私钥已删除；`trust_policy.py` 明确禁止用于 PRODUCTION 策略 | `trust_policy.py`、`trust/README.md` |
| 006 CI 临时测试 APK 签名证书 | Subject `CN=MG4X Review006 Temporary Test Signing ONLY, O=MG4X Review-Only, C=CN`；cert SHA-256 `cfc57314daaed9ec463ea8d602fdfe056312ebc3a8e995533eba6891c7e36308`；RSA 2048、有效期 30 天；临时 keystore 已删除 | **否**，仅验证 16KB/签名流水线；测试 APK 59,252,233 bytes，**未发布** | `evidence/ci_006_report.json`、`logs/30_ci_006_test_pipeline.log` |
| 006 CI 临时发布授权密钥 | Ed25519；公钥指纹 `16fb0d89f3e606b64d4a2e81e06d6e56d67db738c0df55beaa3d1006a6849a65`；私钥位于临时 `test-signing-keys/`，运行后已删除 | **否**，CI test-only 自验证 | `ci_006_work/logs/auth_keygen.log`、`ci_006_work/auth-verify/trust/*.public.pem` |
| 生产 APK 签名证书 | 未配置 | **未建立（NOT_CONFIGURED）** | 无生产 HSM/KMS、无生产证书、无私钥 |
| 生产发布授权信任锚（Ed25519） | `release-pipeline/trust/production_trust_policy.json`：`mode=PRODUCTION`、`trust_root_status=NOT_CONFIGURED`、pinned fingerprint/PEM 为空、custody provider `NOT_CONFIGURED` | **未建立（NOT_CONFIGURED）** | 文件原文；`test_repo_production_policy_is_not_configured_and_fails_closed` |
| CN=probe | 已明确禁止：`PROBE_CERT_SHA256=2b2329...15b1d`、subject `CN=probe` 在 `release_authorization.py` 中永久拒绝；RC2/RC3 为 QUARANTINED 永久拒绝 | 禁止 | `release_authorization.py` L23–24、L119–120、L197–200 |

## E-2 已实现的 006 信任策略与授权验证

### E-2-1 授权绑定与过期

- `release_authorization.py` `REQUIRED_FIELDS`（13 项）：`authorization_id`、`candidate_id`、`apk_sha256`、`package_name`、`version_code`、`version_name`、`git_commit`、`git_tag`、`signer_cert_sha256`、`authorized_at`、`expires_at`、`authorized_by`、`purpose`。
- 新增 `_parse_iso_utc`：`authorized_at`/`expires_at` 必须是带时区 ISO-8601；`check_payload_expiry` 要求 `expires_at > authorized_at`，当前 UTC `>= expires_at` 拒绝；`verify_authorization_document(..., now=None)` / `verify_release_authorization(..., now=None)` 传递 `now`。
- `authorize_release.py sign` 新增 `--expires-at`（缺省 `authorized_at + 24h`），签名前执行有效期检查，拒绝签出已过期/无效窗口授权。
- 所有身份绑定字段必须与 manifest 一致且 APK 文件实际 SHA-256 与授权 payload 完全一致；manifest `APPROVED` 本身不作为许可依据。
- 说明：`release_manifest.json` 声明 `authorization_max_validity_hours: 24`，但当前代码只强制 `expires_at > authorized_at` 且未过期，未单独强制“≤ 24h”上限；若签署者签出更长有效期会被接受。此项为策略一致性缺口（见 J 问题 006-P2-09），建议生产前在验证器强制上限或修正 manifest 声明。

### E-2-2 信任根策略 `trust_policy.py`

- 策略文件要求 `schema_version=1`；`mode ∈ {DEV, PRODUCTION, PRODUCTION_SIMULATED}`。
- `DEV_ANCHOR_FINGERPRINT` / `DEV_PEM_SHA256` 为 005 DEV 锚；若待验证公钥为 DEV 锚而策略 `mode != DEV`，直接抛 `TrustPolicyError("DEV test anchor is forbidden for production trust policy")`。
- `DEV`：`trust_root_status=CONFIGURED` 且公钥指纹等于 pinned 的 DEV/默认 DEV 指纹才接受，返回 `production_configured=False`。
- `PRODUCTION`：`trust_root_status` 必须为 `CONFIGURED`，否则 `ProductionTrustRootNotConfigured`；要求非空的 `anchor_key_fingerprint_sha256` 与 `anchor_pem_sha256` 且与实际公钥完全一致；要求 `custody.provider`、`custody.key_id`（及建议的 `attestation`）非空；不接受 `PRODUCTION_SIMULATED` 的 `allow_simulation=True` 旁路（生产调用默认 `allow_simulation=False`）。
- `PRODUCTION_SIMULATED`：仅显式 `allow_simulation=True`（测试）接受，且返回 `production_configured=False, simulated=True`；生产调用 `governance.validate_rules_authorized` / `Rules` / `governance_cli` 不传 `allow_simulation`，因此默认拒绝。
- 注入器接入：`governance.validate_rules_authorized(..., trust_policy_path=...)` 先调用 `validate_anchor`，再进行签名授权验证；`Rules.__init__` / `verify_for_serve` / `open_verified_for_serve` / `apply_rule_switch` / CLI `--trust-policy` 均传参；启动/校验失败 fail-closed（退出码 2 / HTTP 503）。
- **残余部署风险（J 已记录）**：`--trust-policy` / `PROXY_TRUST_POLICY` 仍是可选项；未提供时 `Rules` 回落到 005 legacy DEV/隔离模式（不执行 `validate_anchor`）。生产部署必须强制提供 `PRODUCTION` 策略文件；建议下一版把生产启动改为缺失策略即拒绝。当前因 `production_trust_policy.json` 为 `NOT_CONFIGURED`，一旦显式传入即拒绝。

### E-2-3 生产 HSM/KMS 接口与验证边界

- 仓库提供 `production_trust_policy.json` 模板，字段包含 pinned fingerprint/PEM、custody provider/key_id/attestation、禁止 DEV 锚备注；没有真实生产公私钥/凭据。
- 验证器只信任外部提供的公钥 + pinned 策略；不接受本地 manifest `APPROVED` 作为授权依据；注入器目录不含私钥（Windows 隔离 `no_private_key_material_in_instance_injector` 与 CI 临时密钥目录检查）。
- CI `production` 模式检查 `MG4X_HSM_SIGNING_ENDPOINT`、`MG4X_HSM_SIGNING_TOKEN`、`MG4X_HSM_KEY_ID`；缺失即 `NOT_CONFIGURED` 并退出 3，拒绝回退到临时测试证书。当前仅有阻断门，**尚无真实 HSM/KMS 签名调用实现**（P1，生产前必须接入）。

## E-3 正式签名治理方案（仅方案，未执行）

### E-3-1 角色与密钥持有

1. **APK 签名权威**：由组织级 Android 发布签名密钥对 APK 签名；私钥只存在于 FIPS 140-2/3 Level 3（或等效）HSM/KMS 内，禁止导出、禁止入库、禁止出现在注入器主机/APK/普通项目目录。
2. **发布授权权威**：独立于 APK 签名密钥的 Ed25519 发布授权密钥；建议同样由 HSM/KMS 托管或离线受控签名机持有；授权团队负责批准候选与授权 payload。
3. **托管与双人控制**：密钥导入/生成采用密钥仪式（key ceremony），2-of-3 或 3-of-5 分权审批；记录密钥 ID、指纹、PEM/BLOB 校验值、custodian、启用/禁用状态；HSM/KMS 启用审计日志并导出到受控日志/WORM。
4. **公钥分发**：生产信任锚公钥必须通过带外/受审变更渠道注入，`production_trust_policy.json` 至少固定 `anchor_key_fingerprint_sha256` + `anchor_pem_sha256` + `custody.provider/key_id/attestation`；与 DEV 测试锚物理/逻辑隔离。
5. **访问权限**：仅签名服务主体（CI workload identity / OIDC 短期令牌或 mTLS）可调用 HSM 的“签名”操作，不可导出私钥；人工仅在双人批准后获得受限签名操作授权；所有签名调用记录 actor、workload、时间、摘要、密钥 ID。

### E-3-2 CI/CD 安全调用流程

1. 受保护分支 + 受保护 tag 触发流水线（禁止 PR/未审分支发布）；锁定源码 commit、构建环境与工具版本，生成可复现构建记录。
2. Android Release 构建（Gradle 8.2 / JDK17 / SDK33）。
3. ZIP/ELF 16KB 对齐检查与副本重排，内容一致性校验（构建→ZIP 对齐，顺序不可颠倒）。
4. CI 通过 OIDC/短期工作负载令牌请求 HSM/KMS 对对齐后的 APK 签名（仅提交 SHA-256 摘要，不传输私钥）；拒绝任何本地测试证书回退。
5. `apksigner verify`（v2/v3，证书链/摘要校验）；记录证书 DN、SHA-256、签名方案版本。
6. 签名后再次执行 16KB ELF/ZIP 与内容一致性检查（确认签名块未改变条目偏移与内容）。
7. 生成签名后 APK SHA-256 与大小；制品仓库不可变存储。
8. 由发布授权服务用 Ed25519 私钥（HSM/KMS）签发 detached authorization（13 字段含 `expires_at`，最长 24h 策略）；写入审计/远程锚。
9. 注入器/发布系统以 pinned 生产公钥 + 生产 trust policy 验证授权、APK 哈希、身份绑定、有效期；失败默认拒绝。
10. 生成证据包（报告、JSON、日志、SHA-256 清单）并归档到不可篡改/WORM 存储。

### E-3-3 私钥丢失或泄漏应急方案

- **疑似泄漏**：立即冻结生产签名与发布授权通道；启用事件响应，吊销/禁用相关 HSM key/工作负载凭据；停止注入器服务（远程审计锚不可用 fail-closed）；保全审计日志/HSM 审计记录/远程锚证据；评估已发布制品。
- **确认泄漏/丢失**：
  - 不可再用于新版本；发起密钥吊销/替换流程，生成新密钥对并重新走带外信任锚 provisioning；
  - 对已发布版本发布安全公告，必要时发布由新 key 签名的修复版本；
  - 若使用 APK Signature Scheme v3 轮换，需原签名密钥参与签名 lineage；若原密钥丢失/泄漏无法完成合法轮换，则无法原地升级，只能通知用户卸载/重装（数据备份/迁移指引）或使用新 applicationId 的新产品线；
  - 所有恢复动作双人复核并记录审计。
- **发布授权 Ed25519 私钥泄漏**：通过受控策略更新替换公钥/指纹，撤销旧授权，缩短 `expires_at`；重签受影响授权；检查审计链与远程锚是否匹配，必要时冻结服务。

### E-3-4 升级兼容与合法密钥迁移

- Android 原地升级要求：同一 `applicationId`（`com.mg4x.copilot`）、签名证书与已安装版本兼容、`versionCode` 单调递增、`versionName` 与 commit/tag 可追溯。
- **RC1 测试证书安装的设备**：RC1 测试证书（`0c13b1...`）不是生产证书，不能自动升级到生产证书；测试设备应先备份/卸载测试版，再安装生产签名包；生产发布不得复用 RC1 测试证书。
- **合法密钥迁移**：Android 官方 APK Signature Scheme v3 signing-certificate-lineage 机制允许在同一 applicationId 下由旧密钥签署 lineage 后轮换到新密钥（需要旧 key 仍可用并受控）；必须在受支持 Android 版本（Android 9+ / API 28+ 对 v3 rotation 的支持；本包 minSdk 26，须评估 Android 8 设备兼容性与降级策略）和真实设备上验证。不得用自创/未签名 lineage 或 CN=probe 迁移。
- **若不满足 lineage 条件**：不得伪造升级兼容；选择保持原生产密钥长期受控使用，或发布新包名产品线并要求迁移；需在发布说明中明确。
- 生产密钥轮换不改变信任根策略“DEV 与生产隔离”原则；轮换后更新 pinned 策略并双人复核。

## E-4 验证结果（原始证据）

| 验证项 | 结果 | 证据 |
|---|---|---|
| 生产策略仓库状态 `NOT_CONFIGURED` 且 fail-closed | PASS | `test_repo_production_policy_is_not_configured_and_fails_closed`；VM 14/14；Windows 14/14 |
| DEV 公钥用于生产策略被拒绝 | PASS | `test_dev_public_key_forbidden_for_production_policy` |
| PRODUCTION_SIMULATED 仅显式测试开关接受、生产调用拒绝 | PASS | `test_production_simulated_requires_explicit_test_switch` |
| DEV 策略 pinned 测试公钥隔离验证接受 | PASS（仅 DEV 隔离） | `test_dev_mode_policy_accepts_explicit_dev_anchor`；Windows 隔离 `isolated_dev_trust_policy_accepts_pinned_key` |
| 生产策略 NOT_CONFIGURED 在 Rules/CLI 拒绝 | PASS（fail-closed） | Windows 隔离 `production_trust_policy_not_configured_fails_closed`；`evidence/windows006/instance_006_validation_summary_006.json` |
| 授权过期/缺 expires/窗口非法拒绝 | PASS | 006 tests；Windows 隔离 `expired_authorization_rejected_and_audited`、`missing_expires_at_rejected`、`runtime_startup_expired_denied_and_startup_refused_audited` |
| 13 字段身份绑定与 APK 哈希 | PASS | 006 tests `test_identity_bindings_reject_mismatched_signed_authorization`；Windows 隔离 `identity_binding_mismatches_rejected`（6 项） |
| 生产 HSM/KMS 真实签名与信任根建立 | **NOT_CONFIGURED** | `production_trust_policy.json`；`ci_006_production_mode_report.json`；无生产凭据 |

**证据边界**：以上 PASS 仅针对验证器逻辑、策略隔离与模拟/隔离测试；不能表述为“生产信任根已建立”或“生产签名已验证”。
