# MG4X AI Copilot — REMEDIATION 007 总报告
## P0 风险隔离与发布信任链强制化

- 生成时间：2026-12-25（UTC+8）
- 唯一冻结基线：RC1 `v2.0.0-rc1` @ `c591455aeb0f6362a4360c93101017e9e83bb735`
  - RC1 APK SHA-256：`bf2c7fe9db3b6d8e4a67f8967f8c59612029534a8b51b3f9b625b1692dd4f1e6`（未变，两份交付副本一致）
- 005 基线：`feature/rc1-remediation-005` @ `d2d496c62e7e53bcc60aa769e40d3b454fa8e366`（未改）
- 006 基线：`feature/rc1-remediation-006` @ `d834abc3911d11b6b1ef07b07285720f7cc302ba`（未改）
- 007 分支：`feature/rc1-remediation-007` @ `86073c09401e4bbe814446228aab24a7a438d6fa`（1 个提交，工作树 clean；未合并）
- **最终评级：C（仍有关键治理/发布阻塞；P0 未关闭，不具备申请 RC4 或 ARM64 测试准入的条件）**
- 007 证据包：`RC1_REMEDIATION_007_Evidence.zip`（46 条目，约 193 KB；排除 `ci007_*_work` 大目录；清单见 `SHA256SUMS_007.txt`）；证据包自身 SHA-256 见外置 `RC1_REMEDIATION_007_Evidence.zip.sha256`
- 任务完成后停止，等待下一阶段授权。本轮未修改 RC1/稳定分支/Launcher 5.2/Control 1.36/既有修复提交，未生成 RC4，未发布 APK，未执行密钥轮换，未部署/覆盖现场注入器，未做车辆控制或 8155P 实车测试。

## 一、评级结论

| 类别 | 007 评级/状态 | 依据 |
|---|---|---|
| 工程代码 | **B** | 007 强制 fail-closed 代码完成并经 VM 223/223 JVM、43/43 治理 Python、Windows 真实隔离实例 35/35 验证；未修改 Sherpa/Gateway/ABI 应用代码，前序结论保持；残余 P2/P3 见 `10_Issues_and_Priorities_007.md` |
| 发布治理 | **C** | P0 未关闭：Windows 现场仍为未治理旧版且调查期间持续被外部流程改写（现场已从 v403 变更为 v404，PID 32380→35324），历史确实投递 RC2 两次；外部独立审查 `BLOCKED/NOT_SIGNED`。P1：生产 HSM/KMS 信任根与真实远程 WORM 锚仍 `NOT_CONFIGURED`，现场宽 ACL、无授权脚本、`certs\keys` 明文密钥风险未治理 |
| 外部审查 | **BLOCKED / NOT_SIGNED** | 无 DSH/第三方审查主体、时间、范围、结论与签署；内部复核不替代外部审查 |
| ARM64 准入 | **BLOCKED** | 条件 1 未满足；条件 2–4 通过（JVM/构建/16KB+测试签名 SIMULATED）；条件 5 仅方案与接口，生产治理 `NOT_CONFIGURED`；条件 6–8 无真实 ARM64 设备/native/语音闭环，全部保持 `BLOCKED/NOT_TESTED`，不得标 PASS |
| 真实设备运行 | **NOT_TESTED / BLOCKED** | 无真实 ARM64 设备；未进行 MG4X 车机/8155P 安装或车辆控制 |

## 二、007 已完成的代码修复（仓库内，提交 `86073c0`）

1. **24 小时授权有效期强制化**
   - `release_authorization.py`：新增 `DEFAULT_MAX_VALIDITY_HOURS = 24`；`check_payload_expiry` 默认强制 `expires_at - authorized_at <= 24h`，拒绝非法/非正数上限；`verify_authorization_document` / `verify_release_authorization` 透传上限。
   - `governance.py`：新增 `_manifest_max_validity_hours`，读取 manifest 策略且拒绝超过 24h 的策略值，传递到授权验证。
   - `authorize_release.py` 未改代码，但签名前调用 `check_payload_expiry`，因此 `--expires-at` 超过 24h 会在签名前被拒绝。

2. **删除 trust policy 可选回落**
   - `trust_policy.py`：`load_policy`、`validate_anchor` 空/非字符串路径直接失败（`legacy no-policy mode is removed`）。
   - `governance.py`：`validate_rules_authorized` 强制要求 `trust_policy_path` 并先校验公钥指纹/策略锚；`validate_rules_for_candidate`、`startup_audit`、`apply_rule_switch` 全部传递/强制。
   - `proxy_server.py` `Rules.__init__`：缺少 `trust_policy_path` 直接拒绝启动。

3. **删除 remote audit anchor 可选回落**
   - `remote_audit_anchor.py`：空路径、`anchor=None` 直接失败，不再允许本地-only 校验/发布。
   - `governance.py` `apply_rule_switch`：强制非空 `remote_anchor`，规则切换审计追加后调用 `publish_local_head`；失败抛 `GovernanceError`。
   - `proxy_server.py`：缺少远程锚配置直接拒绝启动；启动/每次 serve 前后均校验/发布远端 head；`_anchor_publish/_anchor_verify` 在无锚时抛错。
   - `governance_cli.py`：`verify/apply-rules/status` 的 `--trust-policy`、`--remote-anchor-config`、`--audit` 均改为必填；verify 成功/拒绝均写审计并尽力同步远端锚；status 强制远端比对并输出 `remote_anchor_enforced=true`。

4. **测试与 CI 适配**
   - 新建 `tests/local_https_anchor.py`：仅测试/CI 使用的本地 HTTPS WORM 测试替身（自签证书、Bearer token、append-only head 冲突/回滚拒绝），用于走真实 `HttpWormAnchorClient` TLS 路径，不改变生产 fail-closed。
   - `test_governance.py` 26/26、`test_governance_006.py` 17/17 通过（共 43 项）；新增缺失 policy、缺失 remote anchor、>24h 拒绝、恰好 24h 接受、manifest `authorization_max_validity_hours=48` 拒绝等用例。
   - 新建 `tests/windows_instance_validation_007.py`（599 行），VM Linux 模拟 35/35、Windows 真实隔离实例 35/35 均通过。
   - `ci/release_006_pipeline.py`：test manifest 增加 `authorization_max_validity_hours: 24`；verify 步骤启动临时本地 HTTPS anchor 并传入 `--remote-anchor-config`，报告增加 `remote_anchor_test_only/head`、`trust_policy_enforced`、`authorization_max_validity_hours`；production 模式仍因无 HSM 配置 `NOT_CONFIGURED`。

## 三、验证结果与原始证据

| 验证项 | 结果 | 原始证据 |
|---|---|---|
| 007 提交与工作树 | PASS（`86073c0`，clean；未合并） | `logs/01_baseline.log`；git 现场只读输出 |
| 治理 Python 测试 | PASS 43/43（26 + 17） | `logs/10_governance_007_tests.log`、`logs/11_governance_005_regression.log` |
| JVM 全量测试 | PASS 223/223（voice_core 126、host 6、copilot 37、proto-a 41、proto-b 13） | `logs/20_junit_all_007.log` |
| Windows 隔离实例验证 | PASS 35/35，现场目录前后哈希未变 | `logs/02_windows_field_survey_007.log`、`evidence/windows_validation_007/validation_summary_007.json`、`evidence/windows_validation_007/windows_validation_007.log` |
| 16KB + 测试签名 CI | `SIMULATED` PASS（4 个 `.so` 均 16KB 对齐；签名后仍对齐；`apksigner verify` rc=0） | `logs/30_ci_007_test_pipeline.log`、`evidence/ci_007_test_report.json` |
| production CI | `NOT_CONFIGURED`（缺 HSM 环境变量，退出 3，拒绝测试证书回退） | `logs/31_ci_007_production_mode_block.log`、`evidence/ci_007_production_report.json` |
| Windows 现场只读调查 | 只读调查 PASS；治理状态 **FAIL** | `logs/02_windows_field_survey_007.log` |
| 外部独立审查 | **BLOCKED / NOT_SIGNED** | 无第三方主体/签署 |
| 生产信任根/HSM/KMS | **NOT_CONFIGURED**（仅设计） | `05_Production_Trust_Root_and_HSM_KMS_Design_007.md` |
| 真实 ARM64 6–8 | **BLOCKED / NOT_TESTED** | `09_External_Review_and_ARM64_Admission_007.md` |

## 四、本轮发现的关键事实（原始证据）

### 1. Windows 现场仍是旧版，且处于持续外部改写中（P0）
- 现场 `C:\Users\29436\MG4-APK-Injector\proxy_server.py`：29,187 bytes，mtime `2026-12-21 21:37:48`，SHA-256 `4c73b0a0d54faf5def65c780e14e98269c83b2bd69539cf49ea16c09a91189d3`；治理标记命中 **0**。
- 无 `release_manifest.json`、无 `injector_audit.jsonl`、无 `trust/`。
- 23:38 调查时 `store_rules.json` SHA-256 `7d8b6c99...` 指向 `MG4X-AmapCar-0.5.3-v403`，PID `32380`；23:51 复核时变为 `15ebfc85...` 指向 `MG4X-AmapCar-0.5.4-v404`，PID `35324`，`proxy.log` 由 345,403 bytes/3,206 行增长到 347,934 bytes/3,231 行。**现场由外部流程持续换 APK、改规则、杀进程重启。**
- `proxy.log`（3,231 行节选）：RC1 在 `19:46:34` 命中 2 次；**RC2（QUARANTINED）在 `19:56:41` 命中 2 次**；RC3 仅 `20:05:25` 启动 APK，无 serve 命中行。
- 计划任务 `\MG4APKProxy` Running，LastRun 23:50:18，LastTaskResult `267009`；执行 Python312 `proxy_server.py`，工作目录现场。
- 现场目录、脚本、规则、日志、`certs`、`certs\keys` 均继承 `YI\CodexSandboxUsers:(I)(OI)(CI)(M)` 与另一 SID `(I)(OI)(CI)(M)`；存在 `update_rules.py`、`restart_proxy.ps1`、`start_proxy_task.ps1`、`setup.ps1`、`switch_*.py/ps1` 等无授权改写/重启脚本。
- `certs\keys` 元数据（仅列目录/大小/时间，**未读内容、未算哈希**）：`_recovery.json` 5,682 bytes、`_secrets.json` 1,307 bytes，8 个 306-byte `.key.pem`（`EM_DV_TLS_CA___G3B/G3C`、`EM_EV_TLS_CA___G3B/G3C`、`EM_OV_CS_CA___G3B/G3C`、`EM_OV_TLS_CA___G3B/G3C`），mtime 均为 `2026-11-10 08:05:20`。文件名显示为 TLS CA 相关私钥，但未读取内容，不能确认有效性/用途/关联服务；明文密钥 + 宽 ACL + 同目录 `_secrets.json`/`_recovery.json` 已构成现场主机高风险项。

### 2. 外部独立审查仍未发生（P0）
无 DSH/第三方审查主体、无时间、范围、结论、签署证据；本轮材料可审计，但不能将内部复核描述为外部独立审查。

### 3. 生产信任根与真实远程锚仍未建立（P1）
`production_trust_policy.json` 保持 `mode=PRODUCTION`、`trust_root_status=NOT_CONFIGURED`；`remote_audit_anchor.json` 保持 `enabled=false/status=NOT_CONFIGURED`；production CI 明确退出 3。007 仅完成强制接入、隔离模拟与治理方案设计，未执行 HSM/KMS 配置或密钥轮换。

### 4. 工程修复的边界
- Windows 35/35 验证的是隔离目录内的治理版；**不是现场部署**。使用的"APK"为合成测试 APK（3,440 bytes），不是 RC 候选包；本地 HTTPS 锚是测试替身，不是真实 WORM 服务。
- JVM 223/223 不涵盖真实 ARM64 Sherpa native、Keystore、真实 TLS 或 ASR/TTS/AudioFocus 闭环；这些仍为 `NOT_TESTED/BLOCKED`。
- 007 未改 Sherpa/Gateway/ABI 应用源码，前序 006 残余问题（半构造 native 对象、真机反射/Keystore 行为、Endpoint path 等）继续按原优先级跟踪。

## 五、最终结论与下一步授权边界

**总体评级 C。** 007 关闭了代码层的"策略/锚可漏配回落"与"24h 未强制"两项 P1/P2 工程缺口，但发布治理仍被以下 P0/P1 阻塞：

1. **P0** Windows 现场旧注入器仍可未授权投递，且正在被外部流程持续换包；需单独授权做现场隔离/停用旧任务/部署治理版与 ACL/脚本治理，本轮禁止操作现场。
2. **P0** 外部独立审查未签署（`BLOCKED/NOT_SIGNED`）。
3. **P1** 生产信任根/HSM/KMS 与真实远程 WORM 审计锚 `NOT_CONFIGURED`；正式签名治理只是方案。
4. **P1** 现场 `certs\keys` 明文 TLS 私钥/`_secrets.json`/`_recovery.json` 与宽 Modify ACL 未治理。
5. **P1** ARM64 准入条件 5–8 未满足；无真实 ARM64 设备，6–8 不得标 PASS。

**当前不申请 RC4，不进入 ARM64/8155P 实车测试，不发布 APK。** 待获得明确授权后，再处理现场隔离与部署、生产信任根 provisioning 和真实外部审查；本阶段任务完成即停止。

## 六、交付物索引

- `01_Baseline_and_Change_Record.md`：基线与 007 变更记录
- `02_Runtime_FailClosed_Code_Review_007.md`：代码修复与测试审查
- `03_Windows_Field_ReadOnly_Survey_007.md`：Windows 现场只读调查
- `04_Windows_Isolated_Validation_007.md`：Windows 隔离验证（35/35）
- `05_Production_Trust_Root_and_HSM_KMS_Design_007.md`：生产信任根/HSM/KMS 责任与配置设计
- `06_Field_ACL_and_PrivateKey_Risk_Review_007.md`：宽 ACL、无授权脚本、`certs\keys` 私钥风险审查
- `07_Injector_Repo_vs_Field_Diff_007.md`：仓库治理版 vs 现场注入器差异
- `08_16KB_Signing_CI_Verification_007.md`：16KB 对齐与签名 CI 复验
- `09_External_Review_and_ARM64_Admission_007.md`：外部审查与 ARM64 准入重评估
- `10_Issues_and_Priorities_007.md`：全部问题与优先级
- `11_Evidence_Package_and_SHA256_Manifest.md`：证据包与 SHA-256 清单