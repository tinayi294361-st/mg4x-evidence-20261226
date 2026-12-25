# I. DSH/第三方独立审查材料包、工程代码审查与签署模板

- 生成时间：2026-12-26（UTC+8）
- 审查状态：**BLOCKED / NOT_SIGNED（无真实审查机构/审查人签署）**
- 审查包目录：`evidence/independent_review/`；签署模板：`evidence/independent_review/SIGNATURE_TEMPLATE_009.md`；材料索引：`evidence/independent_review/README_INDEX_009.md`。
- 009 未修改生产代码；工程代码审查为只读 + 隔离探针，缺陷报告见 J；未伪造任何第三方意见或签名。

## 1. 送审材料清单（12 项）

| # | 要求材料 | 009 实际产物/位置 | 状态 |
|---:|---|---|---|
| 1 | RC1 冻结基线 | `01_Baseline_and_Protection_Record_009.md`；`evidence/independent_review/baseline_009.json`；tag `v2.0.0-rc1` @ `c591455...`；APK SHA `bf2c...f1e6` | PASS（基线） |
| 2 | 005–008 所有提交和 diff | `evidence/independent_review/commits_005_009.json`（7 commits：005 `d2d496c`；006 `d6ca691`、`54361e4`、`d834abc`；007 `86073c0`；008 `2912dd9`；另附 009 `8bf1158`）；`diffs/<commit12>.patch` 7 份；`diffs/diff_005_parent_to_008.patch`；`diffs/diff_008_to_009.patch` | PASS（只读生成，未改分支） |
| 3 | 007、008 证据包 | `RC1_REMEDIATION_007_Evidence.zip`（SHA-256 `4071e380...9c260`）；`RC1_REMEDIATION_008_Evidence.zip`（SHA-256 `2723ebb0...2c23`）；均未修改 | PASS（冻结） |
| 4 | Windows SSH 入口归因 | `02_SSH_Identity_Attribution_009.md`、`03_Muse_SSH_PublicKey_Session_Evidence_Matrix_009.md`、`evidence/analysis/identity_matrix_009.json`、`openssh_combined_summary_009.json`、`timeline_009.json` | PASS（材料）/ 自然人 UNKNOWN |
| 5 | 历史 RC2 投递责任链 | `04_RC2_Full_Download_Delivery_Chain_009.md`、`evidence/analysis/proxy_serve_events_009.json`、`48_proxy_log_snapshot_0055.log` | PASS（完整下载证实）/ 主体 UNKNOWN |
| 6 | Windows ACL 与权限矩阵 | `05_Windows_ACL_Unknown_SID_Change_Capability_009.md`、`evidence/analysis/acl_permission_matrix_009.json`、`acl_records_normalized_009.json` | PASS（矩阵）/ 现场 FAIL |
| 7 | 密钥资产清单 | `06_TLS_Private_Key_Asset_Inventory_009.md`、`evidence/analysis/secret_asset_inventory_009.json`（12 项，内容零接触） | PASS（清单）/ 风险开放 |
| 8 | 隔离测试报告 | `07_SSH_Change_Control_Isolation_Test_009.md`、`evidence/isolated_change_control/validation_report_009.json`、`logs/03_isolated_validation_009.log` | PASS（12/12 SIMULATED） |
| 9 | HSM/KMS 方案 | `08_HSM_KMS_WORM_CI_Admission_Assessment_009.md` §2；`production_trust_policy.json` `NOT_CONFIGURED` | NOT_CONFIGURED / DESIGN_ONLY |
| 10 | WORM 方案 | 同上 §3；`remote_audit_anchor.json` `enabled=false/NOT_CONFIGURED` | DESIGN_ONLY / NOT_CONFIGURED |
| 11 | 16KB 与签名 CI 证据 | 同上 §4；`ci/release_006_pipeline.py`；006/008 既有 16KB/签名/授权测试证据（历史证据，保留在 007/008 证据包）；009 43/43 tests PASS | PASS（代码/既有 SIMULATED 测试）；production NOT_CONFIGURED |
| 12 | 全部开放 P0/P1 问题 | `10_Issues_Priorities_Responsibility_009.md`；`00_FINAL_REPORT_009.md` §二 | 已列，开放 |

**补充证据**：009 完整证据 zip `RC1_REMEDIATION_009_Evidence.zip`（顶层 `.sha256` 提供最终哈希）；Windows 只读快照 zip `D06D...B49B`；009 归一化分析 7 文件；代码探针结果；日志 01–06。

### 1.1 提交链核对（005–008 完整）

| 阶段 | 分支/引用 | 提交 | 父提交 | 说明 |
|---|---|---|---|---|
| 005 | `feature/rc1-remediation-005` tip | `d2d496c62e7e53bcc60aa769e40d3b454fa8e366` | `a2c9d11`（RC1 后代） | 1 commit；27 文件 +2451/-394 |
| 006 | `feature/rc1-remediation-006` | `d6ca691777ab` | `d2d496c` | release governance closure |
| 006 | 同上 | `54361e499518` | `d6ca691` | 223 JVM test results |
| 006 | 同上 tip | `d834abc3911d11b6b1ef07b07285720f7cc302ba` | `54361e4` | CI test signing fix |
| 007 | `feature/rc1-remediation-007` tip | `86073c09401e4bbe814446228aab24a7a438d6fa` | `d834abc` | enforce trust policy/remote anchor/24h |
| 008 | `feature/rc1-remediation-008` tip | `2912dd9859d7df395e2cdb593101e3c922fc46c5` | `86073c0` | 008 isolated harness（672 行） |
| 009 | `feature/rc1-remediation-009` tip | `8bf1158940279ab49d2ab1c9afd22c3c95bbeeae` | `2912dd9` | 009 isolated harness（638 行） |

> 005 分支父提交是 `a2c9d11`（RC1 的后代，中间包含 001–004 历史）；`diff_005_parent_to_008.patch` 为 `a2c9d11..2912dd9` 累计 diff；逐提交 patch 更细。审查人可自行重放 `git log --reverse a2c9d11..2912dd9` 核对 7 个提交（含 006 三个提交）。

## 2. 工程代码审查（009 只读 + 隔离探针）

**范围**：`feature/rc1-remediation-009` 工作树（HEAD `8bf1158`，与 008 基线相比仅新增测试 harness，无生产代码改动）。`logs/04_existing_governance_tests_009.log`：43/43 PASS（Python 治理测试）。`logs/05_runtime_policy_probe_009.log`：隔离探针 3 项残余。JVM 223 测试结果是 006 历史证据，009 未重跑 JVM。

| # | 审查点 | 009 结论 | 状态 | 证据/说明 |
|---:|---|---|---|---|
| 1 | 005–007 fail-closed 逻辑是否完整 | 主要路径完整：启动/serve/go CLI 强制 trust policy；trust policy `NOT_CONFIGURED` 拒绝；remote anchor 缺失/不一致 fail-closed；审计缺失阻断；无法验证的 transport 不产 REAL_MODEL；ABI 未知拒绝；CI production 缺配置返回 3 | **PASS（主路径）** / 有 P1/P2 残余 | `test_governance*.py` 43/43 PASS；探针 `production_not_configured rejected=true`；残余见 #2/#3 与 J |
| 2 | 运行时 trust policy 是否仍有绕过路径 | **有配置绕过面**：`Rules.__init__` 调 `tp.validate_anchor` 但丢弃返回值/分类；`production` 策略被拒，`DEV` 策略（`production_configured=false`）仍被运行时接受；若生产误指 `PROXY_TRUST_POLICY` 到 DEV policy，DEV 测试钥匙可进入 | **FAIL（P1 残余）** | `evidence/probes/runtime_policy_probe_009.json` `runtime_accepts_dev_policy.accepted=true`；`proxy_server.py` Rules 构造；未在本阶段修改 |
| 3 | 24 小时授权有效期是否真正强制 | 是：manifest policy `require_authorization_expiry=true`、`authorization_max_validity_hours=24`；`governance` 校验过期与 max validity；测试 `test_validity_max_24h_enforced_by_api_and_governance` PASS | **PASS** | 43/43 测试；代码审查 `release_authorization.py`/`governance.py` |
| 4 | 发布授权是否绑定 APK、commit、tag 和签名证书 | 是：签名 payload 绑定 `authorization_id`、`candidate_id`、`apk_sha256`、`package_name`、`version_code`、`version_name`、`git_commit`、`git_tag`、`signer_cert_sha256`、`authorized_at`、`expires_at`、`authorized_by`、`purpose`；manifest 同字段校验；每条 serve 前 SHA 校验（治理版） | **PASS**（但 rules/patch 变更未纳入签名 payload → J P1-04） | `release_manifest.json policy.authorization_payload_binds`；测试 10 旧授权对新 APK 拒绝（SIMULATED） |
| 5 | fake transport 是否可能产生 REAL_MODEL | 否：`OpenAiCompatAiGateway` 明确 simulated 不产 REAL_MODEL；`OpenAiCompatTransport` 要求真实 HTTP result 且 requestId/responseRequestId 非空才算 verifiedReal；fake/custom transport 不满足；仅真实 response 可进 REAL_MODEL | **PASS**（主逻辑）；**P2 证据强度**：`OpenAiCompatClient` 服务器未返回 response id 时 `respId=requestId` 回退，削弱“响应端独立 ID”证明力（非伪造 REAL_MODEL） | 代码审查 `OpenAiCompatClient.java:214`、`OpenAiCompatTransport.java:71-76` |
| 6 | 日志是否泄露 endpoint userinfo 或凭据 | 005 已加强 endpoint 脱敏/凭据保护；现有日志/代码审查未发现打印 userinfo/Token；测试覆盖保留；009 未发现新的泄露路径 | **PASS（代码/既有测试）**；009 未重跑 JVM Gateway 测试 → 部分 NOT_TESTED | 005 commit；`OpenAiCompat*`/Gateway 代码；43 tests 仅 Python 治理 |
| 7 | Sherpa native 生命周期是否有遗漏 | 005 修复了剩余生命周期/所有权/ABI 问题；`SherpaLifecycleEngine` 与测试（005 +203 行测试）存在；009 静态审查未见新增遗漏；009 未在真机/native 运行 | **PASS（静态代码）** / **NOT_TESTED（真机/native）** | 005 commit；223 JVM 历史结果保留未重跑 |
| 8 | ABI 未知或异常是否 fail-closed | 是：`AbiPolicy` 对未知/异常/非受支持 ABI fail-closed；`AbiPolicyTest` 存在；009 静态审查结构成立；未做 ARM64/实机 | **PASS（静态代码）** / NOT_TESTED（ARM64/设备） | `AbiPolicy.java`；005 commit +49/-；009 未运行 ARM64 |
| 9 | Windows 治理版注入器是否有未授权投递路径 | 治理版代码（007 工作树）在启动/serve 强制 trust policy、manifest state/signer/authorization/每次 SHA、rule switch 签名+审计；静态审查**未发现直接绕过治理版 serve 的路径**；但 009 探针发现运行时 DEV policy 接受、patch/rules 未签名绑定、rule switch 远端锚失败非原子（J） | **PASS（治理版主路径）** / 残余 P1/P2；现场旧注入器仍 **FAIL**（未部署治理版） | 009 工作树 `governance.py`/`proxy_server.py`；现场 `55_proxy_server_snapshot.py` 为旧版 |
| 10 | 16KB 检查是否发生在签名之后 | 是：`release_006_pipeline.py` 顺序 pre-align → ZIP realign → post-align/content consistency → sign → `apksigner verify` → **post-sign 16KB + content consistency** → signed SHA → Ed25519 授权；post-sign 失败阻断 | **PASS（代码顺序）**；production NOT_CONFIGURED | `ci/release_006_pipeline.py` 步骤注释与代码；test 模式 SIMULATED |

**代码审查缺陷记录**（不改生产代码，纳入 J）：
- P1：运行时接受 `DEV` 策略（`Rules.__init__` 丢弃 `validate_anchor` 分类；探针 accepted=true）。
- P1：`validate_rules_authorized` 未将 rules/patch 哈希纳入签名 payload；探针篡改 patch 后仍 ACCEPTED（不能替换 APK 文件，serve 仍受 manifest APK 路径/SHA 约束）。
- P2：`apply_rule_switch` 在 `publish_local_head` 失败前已写新 rules + 本地 audit，失败不回滚（探针 rules SHA 变化、audit 1→2）。
- P2：`governance.SERVABLE_STATES` 含 `CANDIDATE` 与 APPROVED-only 描述/manifest notes 口径不一致；`trust/README.md` 仍写“无 policy 回退 005 legacy”，与 007 `governance.py` 强制 policy 不一致。
- P2：`OpenAiCompatClient` 缺响应 request id 回退本地 `requestId`，`OpenAiCompatTransport` 仅判非空，REAL_MODEL 响应端证据强度变弱。
- P2：旧 `proxy.log` 不记录客户端 IP/PID/授权主体/每请求 SHA，导致 RC2 执行主体不可追（已体现在 D/E）。

## 3. 独立审查签署模板（字段覆盖检查）

`evidence/independent_review/SIGNATURE_TEMPLATE_009.md` 包含全部要求字段：

| 009 要求字段 | 模板位置 | 状态 |
|---|---|---|
| 审查机构或个人 | §1 | 空白待填 |
| 审查人员身份 | §1 | 空白待填 |
| 审查时间 | §2（开始/完成日期 UTC+8） | 空白待填 |
| 审查范围 | §2（勾选+说明+不在范围） | 空白待填 |
| 审查基线 | §3（RC1/005–009/007/008 证据包/009 zip） | 预填基线值，zip hash 待填 |
| 证据包 SHA-256 | §3（009 zip；009 Windows zip 已填） | 部分待填 |
| 发现的问题 | §5（P0/P1/P2/P3） | 空白待填 |
| 最终意见 | §5（通过/有条件/不通过/仅审阅 + 风险等级 + 下阶段意见） | 空白待填 |
| 签署信息 | §1/§5（签名/签章/数字签名 + 日期） | 空白；**NOT_SIGNED** |

**模板状态**：模板已生成并可交付审查人；**无真实审查人身份、日期、意见、签名 → BLOCKED / NOT_SIGNED**。009 未填写任何签名栏，未使用任何伪造审查人名称/日期。

## 4. 外部独立审查评级与结论

- **外部独立审查评级：BLOCKED / NOT_SIGNED**（与 008 持平，不提升）。
- 审查材料准备完成度：PASS（12 项材料、7 个提交 diff、签署模板、核验命令齐全）。
- 真实审查：**BLOCKED / NOT_SIGNED**（无真实 DSH/第三方签署；不得伪造）。
- 审查通过前，不得申请 RC4、不得发布 APK、不得进入 ARM64/实车准入；等待用户明确授权下一阶段并落实真实独立审查人。