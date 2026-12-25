# 05. 生产信任根 / HSM / KMS 责任与配置设计（007）

**状态：设计文档 PASS；真实生产信任根、HSM/KMS 签名器、生产证书与远程 WORM 服务 `NOT_CONFIGURED`。**  
**边界：仅方案，不执行密钥生成/轮换/导入，不申请/使用生产证书，不将 RC1 测试证书认定为正式生产证书，不使用 CN=probe。**

## 1. 当前事实

| 对象 | 当前状态 | 证据 |
|---|---|---|
| RC1 APK 签名证书 | 测试/冻结基线证书，Subject `CN=MG4X AI Copilot 2.0 RC Test Signing, O=MG4X, C=CN`，证书 SHA-256 `0c13b1f66ad1486245a7f3c3522e976c70b7ecfb1b2b62f00d9cb82b29512fb8` | `release-pipeline/manifest/release_manifest.json`；RC1 已冻结，不得重签或改 APK |
| 005 DEV 发布授权公钥 | Ed25519 测试锚，指纹 `71200335afde57c5f2a7e2aaec6477a01bcfc581024944d8c8971e9de1ee0377`；禁用于 PRODUCTION | `release-pipeline/trust/release_authorization_public_DEV_005.pem`、`trust_policy.py` |
| 007 CI 临时测试 APK 签名证书 | Subject `CN=MG4X Review006 Temporary Test Signing ONLY, O=MG4X Review-Only, C=CN`，证书 SHA-256 `727c50154570eead4b7641e2c1500e2de2db4bc23ade94d0017fff078f8cafe0`；临时 keystore 已删除；APK 未发布 | `evidence/ci_007_test_report.json` |
| 生产 APK 签名密钥/证书 | **不存在 / NOT_CONFIGURED** | 无 HSM/KMS 凭据、无生产 keystore |
| 生产发布授权信任锚（Ed25519） | `production_trust_policy.json`：`mode=PRODUCTION`, `trust_root_status=NOT_CONFIGURED`, anchor/custody 为空 | `release-pipeline/trust/production_trust_policy.json` |
| 远程审计 WORM/受控日志锚 | `remote_audit_anchor.json`: `enabled=false`, `status=NOT_CONFIGURED`；无真实端点/凭据 | `release-pipeline/trust/remote_audit_anchor.json` |
| CN=probe 证书 | 永久禁止（`PROBE_CERT_SHA256=2b2329...15b1d`） | `release_authorization.py` |

## 2. 正式签名体系与职责分离

### 2.1 两类独立密钥（不得混用）

1. **Android APK 发布签名密钥（RSA/ECDSA）**
   - 用途：对最终对齐后的 APK 做 APK Signature Scheme v2/v3 签名，提供 Android 平台安装/升级校验。
   - 私钥：仅存在 FIPS 140-2/3 Level 3（或组织认可等效）HSM/KMS 内，标记不可导出（non-exportable）；禁止导出到文件/CI 工作区/注入器主机/仓库。
   - 公钥/证书：导出证书链用于 `apksigner verify` 与发布清单 `signer_cert_sha256`，不构成秘密。
2. **发布授权密钥（Ed25519）**
   - 用途：签发 detached `release authorization`（绑定 candidate、APK SHA、package/version、git commit/tag、signer cert SHA、时间窗、操作者、目的）。
   - 私钥：独立 HSM/KMS 密钥或隔离离线签名机；与 APK 签名密钥由不同 custodian/权限域控制，避免单一失陷同时伪造 APK 与授权。
   - 生产信任策略固定其公钥指纹与 PEM SHA-256；005 DEV 公钥禁止用于 `PRODUCTION`。

### 2.2 托管责任（RACI 建议）

| 角色 | 责任 |
|---|---|
| 发布负责人（Release Owner） | 批准候选版本、授权 payload、发布窗口；不得单独接触私钥 |
| 密钥保管人（Key Custodian A/B） | HSM/KMS 密钥生成/导入仪式、访问策略、双人审批；至少 2-of-3 分权 |
| 平台/CI 管理员 | 配置 workload identity/OIDC 与签名服务账户、日志汇聚、锁定受保护分支/tag |
| 安全审计（独立） | 审阅 trust policy、密钥 ceremony 记录、HSM 审计日志、远程锚完整性；出具审查签署 |
| 注入器运维 | 仅持有验证公钥/策略/锚配置与 token 环境变量，不持有签名私钥 |
| 应急负责人 | 泄漏/丢失时执行冻结、吊销、替换、公告与复盘 |

要求：生产密钥生成/轮换/策略变更必须工单 + 双人复核 + 审计留痕；HSM/KMS 自带审计日志需实时导出到受控日志/WORM，并由非密钥持有人复核。

## 3. 私钥存储、访问权限与主机边界

- **HSM/KMS**：生产 APK 签名私钥与授权 Ed25519 私钥不落地明文；仅通过受认证的签名 API 调用（速率限制、来源 IP/VPC、mTLS/OIDC、操作审批）；禁止 `ExportKey`/备份导出到普通介质；若必须备份，使用 HSM 内 wrapped backup + quorum。
- **CI 工作区**：不得挂载生产 keystore；签名只提交 APK 摘要/对齐产物给 HSM/KMS，取回签名块或签名后 APK；临时测试 keystore 只能在隔离目录并运行后销毁（现有 test-only 流程保持）。
- **发布授权**：由独立发布授权服务/人工双人审批调用 HSM 签发 Ed25519 detached 授权；私钥同样不可导出。授权默认有效期 ≤24h，按 007 强制上限执行。
- **注入器主机**：仅保存验证公钥、生产 trust policy、remote anchor config 与受保护的 anchor token；不得存任何 APK 签名私钥或授权签名私钥（Windows 隔离 35 项已验证注入器实例目录无私钥材料）。
- **凭据保护**：`MG4X_HSM_SIGNING_TOKEN`、`MG4X_REMOTE_AUDIT_ANCHOR_TOKEN` 等不得写入仓库/日志/证据包；使用 CI secret store 或 OS 凭据管理器，最小权限、短期轮换。
- **远程锚接口**：HTTPS-only（TLS 1.2+，固定 CA，禁重定向）、Bearer token 来自环境变量/密钥库；服务端 append-only/WORM，拒绝回滚、同 seq 冲突、旧 head 覆盖；可用性失败必须 fail-closed（007 代码已强制）。

## 4. 生产信任根 provisioning 配置清单（待授权执行）

### 4.1 HSM/KMS 侧输入（预填字段）

| 配置项 | 要求 | 当前值 |
|---|---|---|
| `MG4X_HSM_SIGNING_ENDPOINT` | 审批后的 KMS/HSM signing endpoint（mTLS/OIDC） | 未配置 |
| `MG4X_HSM_SIGNING_TOKEN` | 短期 workload token/OIDC 交换，不入库 | 未配置 |
| `MG4X_HSM_KEY_ID` | 生产 APK 签名 key ID（不可导出，启用审计） | 未配置 |
| 发布授权 HSM/KMS key | Ed25519 key ID/别名、双人审批策略 | 未配置 |
| APK 签名证书 | 由 HSM 公钥签发的正式证书；Subject 不含 probe/Review/Test 字样 | 未生成 |
| 远程锚服务 | HTTPS URL、namespace、CA 文件、token 环境名、WORM 保留期/审计导出 | 未部署 |

### 4.2 `production_trust_policy.json` 目标形态（不预先伪造值）

- `mode = "PRODUCTION"`
- `trust_root_status = "CONFIGURED"`（仅在真实 HSM/KMS + 双人仪式完成后）
- `anchor_public_key_path`：生产 Ed25519 公钥 PEM 路径
- `anchor_key_fingerprint_sha256`：实际公钥 PEM 指纹（公开值）
- `anchor_pem_sha256`：公钥 PEM 文件 SHA-256
- `custody.provider`：如 `cloud-kms`/`pkcs11-hsm`（实际签约服务）
- `custody.key_id`：实际 key ID/ARN
- `custody.attestation`：KMS/HSM 证明/配置指纹/审计记录 ID
- 不得保留 `NOT_CONFIGURED`/空值；DEV 指纹继续被 `trust_policy.py` 拒绝。

### 4.3 配置流程（需新授权，本轮不执行）

1. 安全评审并批准密钥方案/云账号/HSM 规格/责任矩阵。
2. 双人 ceremony 生成或导入 APK 签名密钥与 Ed25519 授权密钥；登记 key ID、指纹、PEM SHA、custodian。
3. 配置 HSM/KMS IAM：仅 CI workload identity 与发布授权服务可 `Sign`，禁止导出；启用审计与告警。
4. 部署远程 WORM/append-only 锚服务（HTTPS、认证、保留策略、服务端防回滚）；配置 CA 与 token 环境。
5. 更新 `production_trust_policy.json`、`remote_audit_anchor.json`（实际值由授权变更提交并双人复核；不得在未授权时改）。
6. 真正实现 `release_006_pipeline.py` 的 production 分支 HSM 签名适配（当前仅检查环境变量缺失即 `NOT_CONFIGURED`，尚无真实签名调用实现）。
7. 隔离环境执行一次全链演练：构建→16KB→HSM 签名→`apksigner verify`→生产授权签发/验证→真实远程锚写入→审计与证据归档→故障注入 fail-closed。
8. 外部独立审查验证配置与演练证据后，才可讨论正式发布准入。

## 5. CI/CD 安全调用签名流程（目标）

1. 仅受保护分支 + 受保护 tag 触发；PR/未审分支不允许调用生产签名 profile。
2. 锁定 commit/工具版本（Gradle 8.2、JDK17、SDK33、apksigner 0.9），记录构建环境与输入哈希。
3. Release 构建；`check_16kb_alignment` 预检；在副本上 ZIP 对齐；内容一致性校验。
4. CI 通过 OIDC/短期 workload token 请求 HSM/KMS 对对齐副本签名；只允许摘要/签名调用，无密钥导出；任何缺失凭据/服务错误即终止，禁止回退临时证书。
5. `apksigner verify --verbose --print-certs`（v2/v3 通过，记录 DN/证书 SHA/方案版本）。
6. 签名后再次 16KB ELF/ZIP 对齐 + 内容一致性检查（防止签名过程破坏对齐/内容）。
7. 计算签名后 APK SHA-256 与大小，写入不可变制品库；不得发布未通过授权验证的 APK。
8. 由发布授权服务（Ed25519 HSM）生成 ≤24h 的 detached authorization，绑定 13 个字段；发布前向受控审计/WORM 锚写入。
9. 注入器以生产 policy + 远程锚 + 公钥验证规则/授权/APK SHA；每次 serve 重验证并锚定决策；失败默认拒绝。

## 6. 丢失/泄漏应急方案

- **疑似泄漏**：立即冻结生产签名与授权服务、禁用相关 workload/OIDC token、按事件响应保全 HSM/KMS/远程锚/CI 日志、停止发布通道（注入器因锚/策略失败应 fail-closed）、评估所有已发布制品与影响面。
- **确认私钥泄漏或不可恢复丢失**：
  - 停止使用旧密钥；生成/导入新生产密钥并重新执行信任根 provisioning（新 key ID/指纹/策略双人审批）。
  - 对已发布制品发布安全公告；根据影响评估是否要求卸载/重装或下线。
  - **Android APK 合法密钥轮换**：APK Signature Scheme v3 signing-certificate-lineage，需要旧签名密钥在线参与签发 lineage；若旧 key 丢失/不可控，则无法生成合法 lineage，**不得伪造**。此时只能：保持旧 key 受控长期使用（若未丢失）、或使用新 applicationId/包名发布并要求用户迁移、或对测试/内部设备卸载重装。
  - **授权 Ed25519 私钥泄漏**：通过受控 release 更新 `production_trust_policy` 新公钥指纹并双人复核；撤销旧授权（max 24h 自然过期 + 立即停止接受），审计旧授权使用记录并重签。
- 所有恢复动作须双人复核、工单、审计与复盘。

## 7. 升级兼容与合法迁移

- 同一 `applicationId`（`com.mg4x.copilot`）的 Android 原地升级要求签名证书与已安装版本兼容（Android v2/v3；`versionCode` 递增）。
- **RC1 测试证书安装的设备**：RC1 证书（`0c13b1...`）不是生产证书，不能直接升级到生产签名 APK；测试设备需卸载/清除测试版后安装生产包，或使用独立测试包名；RC1 原 APK 保持冻结不改。
- **同一生产密钥后续版本**：只要生产密钥持续受控，版本沿用同一证书并单调递增 `versionCode`；每次仍需新的签名授权 + 16KB/对齐验证 + 远程锚。
- **生产密钥轮换**：仅在受支持 Android 版本（v3 rotation/lineage）和真实设备验证通过后使用；本包 minSdk 26 需评估 Android 8 设备对 v3 rotation 的兼容与回退策略；不能把 v2-only/无 lineage 当作合法迁移。
- 本轮不执行轮换，不生成生产证书；上述为设计与准入前置条件。

## 8. 验证边界

| 已做 | 未做 |
|---|---|
| 验证器策略校验、DEV/PRODUCTION 隔离、`NOT_CONFIGURED` fail-closed、24h 强制、信任策略不可选回落 | HSM/KMS 真实配置、生产 APK 签名、生产授权签名、生产证书签发 |
| CI test 模式 16KB+临时证书签名+授权验证 SIMULATED | CI production 真实签名（当前退出 3） |
| 远程锚强制接入与本地 HTTPS 模拟 | 真实 WORM 服务部署与网络/证书验证 |

**结论**：007 已把"生产信任根不可缺省"写入代码，但真实生产信任根与签名能力仍 `NOT_CONFIGURED`；不能宣称正式签名治理已完成。