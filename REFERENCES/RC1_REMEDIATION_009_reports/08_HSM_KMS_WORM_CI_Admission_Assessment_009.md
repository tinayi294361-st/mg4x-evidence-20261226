# H. HSM/KMS、远程 WORM 与生产 CI 准入评估

- 生成时间：2026-12-26（UTC+8）
- 阶段：009 仅完成**真实部署前准入评估与治理设计**；**未接入生产 HSM/KMS，未写入生产 WORM，未配置生产签名密钥，未发布 APK**。
- 证据：`release-pipeline/trust/production_trust_policy.json`、`trust/remote_audit_anchor.json`、`trust/release_authorization_public_DEV_005.pem`、`injector/trust_policy.py`、`injector/remote_audit_anchor.py`、`injector/governance.py`、`injector/release_authorization.py`、`ci/release_006_pipeline.py`、`tools/check_16kb_alignment.py`、`tools/align_apk_16k.py`、`tests/test_governance*.py`、`evidence/probes/runtime_policy_probe_009.json`。
- 执行边界：未连接任何 HSM/KMS/WORM/签名服务；未调用生产密钥；未修改 trust 配置文件；未生成/签名 APK。

## 1. 当前配置事实（只读）

| 配置 | 当前值 | 状态 |
|---|---|---|
| `production_trust_policy.json` | `mode=PRODUCTION`；`trust_root_status=NOT_CONFIGURED`；`anchor_public_key_path=""`；`anchor_key_fingerprint_sha256=""`；`anchor_pem_sha256=""`；`custody.provider=NOT_CONFIGURED`；`key_id=""`；`attestation=""`；`dev_anchor_fingerprint_forbidden=71200335...0377` | **NOT_CONFIGURED** |
| `trust/release_authorization_public_DEV_005.pem` | DEV/TEST ONLY；指纹 `71200335afde57c5f2a7e2aaec6477a01bcfc581024944d8c8971e9de1ee0377`；PEM SHA-256 `ce6c67c199033a207a716f56fa0df8079c6b217315922728f6f3a2dba10be20b`；私钥已删除（README 声明） | PASS（仅 DEV，不可生产） |
| `remote_audit_anchor.json` | `enabled=false`；`status=NOT_CONFIGURED`；`url=""`；`namespace=mg4x-injector-release-audit`；`token_env=MG4X_REMOTE_AUDIT_ANCHOR_TOKEN`；`timeout_sec=5`；`ca_file=""` | **NOT_CONFIGURED** |
| 生产签名证书/私钥 | 未配置；仓库无生产 HSM/KMS 连接器/凭证 | **NOT_CONFIGURED** |
| 生产发布 manifest | `release_manifest.json`：RC1 FROZEN、RC2/RC3 QUARANTINED；无 APPROVED 条目；`generated_utc=2026-12-25T13:40:00Z` | PASS（状态字段）/ 无生产发布 |
| CI production 模式 | `--mode production` 缺 HSM/KMS 连接器时 `production_sign=NOT_CONFIGURED`，`report.status=NOT_CONFIGURED`，返回码 3，拒绝回退测试证书 | **PASS（失败关闭）** / NOT_CONFIGURED（真实签名） |
| CI test 模式 | 临时自签测试证书（CN 标明 Test ONLY）、DEV policy、localhost HTTPS anchor；`SIMULATED/TEST only`，不得当生产 | **SIMULATED** |
| 现场注入器 | 旧 `proxy_server.py`（`4C73...89D3`）完全不使用这些信任策略/远程锚/授权机制 | FAIL（现场未治理） |

## 2. HSM/KMS 准入评估

| 评估项 | 要求（准入最低线） | 009 证据/现状 | 结论 |
|---|---|---|---|
| 责任主体 | 明确密钥管理负责人/托管机构，双人复核，离岗交接 | 记录中无生产 HSM/KMS 责任主体；`custody.provider/key_id/attestation` 均空 | **NOT_CONFIGURED** |
| 管理权限 | 最小权限+双人控制；管理员不能单独导出/签名 | 无真实 KMS/HSM 用户、角色、策略可查 | **NOT_CONFIGURED** |
| 密钥创建权限 | 仅授权管理员在 HSM/KMS 内生成，禁止导入外部明文 | 无创建记录/服务；`production_trust_policy` 空 | **NOT_CONFIGURED** |
| 签名权限 | 仅 CI 服务账户/发布授权流程可调用签名，需审批/授权记录 | 无真实签名权限；CI production 直接拒绝 | **NOT_CONFIGURED** |
| 导出限制 | 私钥 `non-exportable`；无明文导出接口/备份导出需双人 | 无真实服务可验证 | **NOT_CONFIGURED** |
| 审计能力 | 每次签名/管理操作有不可否认审计日志，可导出并关联发布 ID/commit/APK | 无真实 KMS 审计 | **NOT_CONFIGURED** |
| 密钥撤销 | 泄露/过期/人员变更可立即撤销；撤销后新发布拒绝、旧授权失效 | 无真实撤销接口/流程演练 | **NOT_CONFIGURED** |
| 备份与恢复 | HSM 备份加密、双人、异地、恢复演练有记录，防止丢失/勒索 | 无真实服务与记录 | **NOT_CONFIGURED** |
| 故障恢复策略 | KMS/HSM 不可用/超时/返回异常时 fail-closed，绝不回退测试密钥/旧行为 | 代码层：`production_trust_policy NOT_CONFIGURED` 调 `validate_anchor` 抛 `ProductionTrustRootNotConfigured`；CI production 返回 3；**但 `Rules.__init__` 运行时未强制 policy 为 PRODUCTION（探针 accepted DEV policy），且现场旧注入器无此机制** | **PASS（部分代码失败关闭）** / **FAIL（运行时 policy 模式强制缺失）** / NOT_TESTED（真实故障切换） |
| DEV / PRODUCTION 公钥隔离 | DEV 公钥不得被 PRODUCTION 策略接受；不同 mode 策略文件与指纹钉扎；生产运行不得通过环境变量/配置误指 DEV | `production_trust_policy` 明确禁 DEV 指纹 `71200335...`；`trust_policy.validate_anchor` 在 production NOT_CONFIGURED 时拒绝；**但运行时 Rules 对 `mode=DEV` 策略无拒绝**（探针 accepted=true），dev policy 可被误指/配置绕过；CI test 模式临时证书与生产分离 | **PASS（策略文件/CI）** / **FAIL（运行时隔离缺口，P1）** |
| 密钥生命周期 | 创建→启用→轮换→归档→销毁全周期记录；有效期与发布授权 24h 绑定 | 设计存在（007 24h 授权上限/过期/拒绝）；无真实 KMS 生命周期台账 | **DESIGN_ONLY / NOT_CONFIGURED** |

**HSM/KMS 结论**：**NOT_CONFIGURED（未接入）**。无真实服务、凭证、管理权限、签名权限、审计/撤销/备份证据；不得将 DEV key/隔离测试钥匙冒充生产根。设计可保留，生产准入 **BLOCKED**。

## 3. 远程 WORM / 审计锚准入评估

| 评估项 | 要求 | 009 证据/现状 | 结论 |
|---|---|---|---|
| 远程服务存在性与端点 | 真实独立 WORM/受控日志服务；HTTPS；证书校验；无重定向降级 | `remote_audit_anchor.json` `enabled=false/status=NOT_CONFIGURED/url=""`；009 隔离测试用 `InMemoryWormAnchor`/本地 mock | **NOT_CONFIGURED / DESIGN_ONLY** |
| 远程写入权限 | 仅注入器/发布服务持最小写令牌；令牌可轮换、不落盘明文/不入日志 | 无真实服务/凭证；`token_env` 仅占位 | **NOT_CONFIGURED** |
| 远程读取权限 | 校验者/审查者只读；与写者角色分离 | 无真实角色/策略 | **NOT_CONFIGURED** |
| 管理员修改权限 | 平台管理员也不能静默改写/删除已写审计；需多方/双人；变更留审计 | 无真实 WORM 保留锁/不可变策略 | **NOT_CONFIGURED** |
| 保留期限 | 至少覆盖发布审计追溯期（建议 ≥1 年，按组织合规确定）；到期前不可删 | 无真实配置 | **NOT_CONFIGURED** |
| 删除保护 | Object Lock/WORM/legal hold；删除需双人+留痕，运行账户无删权 | 无真实服务 | **NOT_CONFIGURED** |
| 旧日志整体回放检测 | 本地哈希链+head 只是本地；需远程锚按最新 seq/hash 拒绝回退/分叉/截断 | 009 隔离场景 09：本地回滚后本地链仍 valid，但远程锚报 `AuditAnchorMismatch` 并 `DENY`（**SIMULATED PASS**）；真实服务未接 | **SIMULATED PASS** / NOT_CONFIGURED（真实） |
| 锚点不可用 fail-closed | 超时/断网/5xx/证书错 → 停止发布/启动拒绝（exit 2/HTTP 503）；不得本地降级继续 | 007 代码审查：remote anchor HTTPS-only、禁重定向、fail-closed；但 009 探针发现 `apply_rule_switch` 在 publish 失败时已写新 rules+local audit，不回滚（P2 不一致态） | **PASS（启动/serve 失败关闭）** / **FAIL（rule switch 失败非原子，P2）** / NOT_TESTED（真实服务） |
| 远程审计内容 | 绑定 authorization_id、candidate、APK SHA、commit、tag、signer、时间、主体、操作、结果 | 本地 audit 设计包含这些字段（测试/设计）；远程锚仅设计 | **DESIGN_ONLY** |

**WORM 结论**：**DESIGN_ONLY / NOT_CONFIGURED**。隔离测试只证明本地+内存锚模型能检测整体回放；不等于真实远程 WORM 接入。真实保留/删除保护/管理员限制/高可用/灾难恢复均未配置，生产准入 **BLOCKED**。

## 4. 生产 CI 准入评估（含 16KB 与签名顺序）

现有 `release_006_pipeline.py`（test/production 模式）步骤顺序（代码审查）：

1. `build_release`：构建 unsigned release APK（production 需要真实构建；009 未重新构建生产包）。
2. `pre_align_elf_pt_load_check`：检查 ELF PT_LOAD 16KB 对齐；不对齐直接 FAIL（ZIP realign 不能修 ELF）。
3. `pre_align_zip_elf_check`：记录/检查 ZIP 中 ELF 对齐。
4. `zip_realign_16kb`：复制并做 ZIP 16KB realign（不修改原始 unsigned/RC1）。
5. `post_align` + `content_consistency_pre_vs_aligned`：re-align 后再次 16KB 检查与内容一致性（除签名条目外 payload 相同）。
6. **签名步骤**：production 模式缺少 HSM/KMS 连接器/凭证 → `production_sign=NOT_CONFIGURED`，`report.status=NOT_CONFIGURED`，返回 **3**，**不创建/不使用测试证书**。
7. test 模式：生成临时自签测试证书/keystore → `apksigner sign` → 输出仅测试 `signed-test-only-006.apk`（`SIMULATED/TEST only`，不发布）。
8. `apksigner verify --verbose --print-certs`：验证签名；失败阻断。
9. **post-sign 16KB 检查 + content consistency**：签名之后再次检查 ZIP + ELF 16KB 对齐及签名前后 payload 一致（签名条目除外）。
10. `signed_apk_sha256`：记录签名后 APK SHA-256。
11. Ed25519 发布授权：test 模式生成隔离测试授权 key 并验证（`SIMULATED`）；production 尚未接真实生产信任根/WORM。
12. 任一步骤失败：`report.status=FAIL/ NOT_CONFIGURED`，非零退出/阻断，不生成发布声明。

| CI 评估项 | 009 结论 | 状态 |
|---|---|---|
| 构建 | 代码存在；009 未做生产构建/未发布 APK；既有构建/测试证据保留 | NOT_TESTED（009 未重跑）/ PASS（既有代码） |
| 16KB ELF 对齐 | 检查函数存在且在 pre-align 与 post-sign 执行；失败阻断；006/008 隔离测试已证明（历史证据） | **PASS（代码/既有 SIMULATED 测试）**；009 未重跑生产构建 |
| APK ZIP 对齐 | realign + post-align 检查；失败阻断 | **PASS（代码/既有测试）** |
| 正式签名 | 无生产 HSM/KMS 连接器/证书；production 返回 3 | **NOT_CONFIGURED** |
| `apksigner verify` | test 模式执行并阻断失败；production 未运行 | **PASS（test 模式 SIMULATED）** / NOT_TESTED（production） |
| SHA-256 | 签名后计算并记录；test 模式验证；production 未运行 | **PASS（test 模式）** / NOT_TESTED（production） |
| Ed25519 发布授权 | DEV/test 隔离签名验证；生产公钥/信任根 NOT_CONFIGURED | **PASS（DEV/隔离）** / **NOT_CONFIGURED（PRODUCTION）** |
| 生产公钥验证 | 无生产 trust anchor | **NOT_CONFIGURED** |
| 远程 WORM 锚 | 无真实服务 | **NOT_CONFIGURED** |
| 发布审计 | 本地/隔离 audit 有记录；远程锚/WORM 未接 | **PASS（隔离）** / NOT_CONFIGURED（生产） |
| 生产配置缺失拒绝发布 | production 模式返回 3，不回退测试证书/DEV key | **PASS（代码审查）** |
| 16KB 检查在签名之后 | 步骤 9 位于 apksigner sign / verify 之后（另有 pre-align / post-align 前序检查） | **PASS（代码顺序）** |
| 任一步骤失败阻断发布 | 每步失败返回非零/状态阻断；009 隔离场景 08/09 验证缺审计/回放阻断（SIMULATED） | **PASS（代码/隔离）** / NOT_TESTED（production 端到端） |

**CI 结论**：生产 CI 准入 **BLOCKED / NOT_CONFIGURED**；现有 pipeline 在 production 模式正确拒绝运行（不回落测试证书），测试模式仅 SIMULATED。未接入真实 HSM/KMS、生产签名证书、生产 Ed25519 信任根、远程 WORM；不允许发布 APK 或生成 RC4。

## 5. 准入阻断清单与准入门槛

### 5.1 必须满足（全部满足前不得进入生产发布）

- [ ] 生产 HSM/KMS 服务、责任主体、双人管理、密钥创建/签名权限、非导出策略、审计导出、撤销、备份恢复演练；`production_trust_policy.json` 由授权方配置为 `CONFIGURED` 并钉扎真实公钥指纹/PEM SHA；`custody` 填真实 provider/key_id/attestation。
- [ ] 运行时强制 `mode=PRODUCTION`（拒绝 DEV/测试策略进入生产路径）；修补 009 探针发现的 P1 运行时缺口，并加测试。
- [ ] 远程 WORM/审计锚真实服务、HTTPS 证书校验、角色分离、保留期、删除保护、管理员不可静默改写；注入器/CLI 在锚不可用时 fail-closed（含 `apply_rule_switch` 原子性或回滚修复）。
- [ ] CI production 模式使用真实 HSM/KMS 连接器完成构建→pre-align→realign→content consistency→正式签名→`apksigner verify`→post-sign 16KB→SHA-256→Ed25519 生产授权→远程 WORM 锚→审计。
- [ ] 发布 manifest 中目标 release 为 APPROVED 且字段完整（candidate/apk_sha256/commit/tag/signer_cert_sha256/authorization_id/expires_at ≤24h 等）；RC2/RC3 继续 QUARANTINED，RC1 保持冻结。
- [ ] Windows 现场完成治理（迁移治理版注入器、收窄 ACL、移除未知 SID、关闭 SSH 暴露/弱配置、启用审计）；不得以测试证书/DEV key 回退。
- [ ] 真实独立审查签署（DSH/第三方）通过，ARM64/真实设备条件另行授权测试。

### 5.2 责任主体（准入前需落到人名/团队/系统）

| 职责 | 当前状态 |
|---|---|
| 生产 HSM/KMS 所有者/管理员 | **NOT_CONFIGURED**（UNKNOWN/未指定） |
| 生产签名审批/发布负责人 | **NOT_CONFIGURED** |
| 远程 WORM 服务所有者/审计保管人 | **NOT_CONFIGURED** |
| Windows 现场治理负责人（ACL/SSH/注入器） | **UNKNOWN/未指定** |
| 密钥资产责任人（9 私钥+2 JSON） | **UNKNOWN** |
| 独立审查机构/审查人 | **UNKNOWN / BLOCKED / NOT_SIGNED** |

## 6. 结论

- **HSM/KMS：NOT_CONFIGURED**（无真实接入；设计/失败关闭代码部分 PASS，运行时 DEV policy 强制缺口 P1 FAIL）。
- **远程 WORM：DESIGN_ONLY / NOT_CONFIGURED**（仅 InMemory/隔离模拟回放检测 PASS；真实服务未接）。
- **生产 CI：NOT_CONFIGURED / BLOCKED**（test 模式 SIMULATED PASS；production 正确 fail-closed 返回 3；16KB 检查位于签名之后；无法发布）。
- **生产信任链评级：C**（与 008 持平；无任何真实生产资源接入，未提升）。
- 本阶段不申请 RC4、不发布 APK、不接入生产密钥/HSM/KMS/WORM；等待下一阶段明确授权。