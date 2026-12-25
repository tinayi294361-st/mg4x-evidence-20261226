# 10. 007 全部问题及优先级

**图例**：CLOSED=007 已修复/验证；OPEN=仍存在；BLOCKED=外部/设备条件未具备；NOT_CONFIGURED=设计完成但真实资源未配置。  
**总体：P0=2、P1=6、P2=7、P3=6；仍为评级 C。**

## P0（关键发布/审查阻塞）

| ID | 优先级 | 问题 | 007 状态 | 阻塞 ARM64 | 证据/说明 |
|---|---|---|---|---|---|
| 007-P0-01（承接 006-P0-02） | **P0** | Windows 现场注入器仍为未治理旧版；无 manifest/audit/trust；规则无 candidate/APK SHA/授权；历史实际投递 QUARANTINED RC2 两次；调查期间被外部流程持续换包重启（v403/PID 32380→v404/PID 35324） | **OPEN / FAIL** | 是 | `logs/02_windows_field_survey_007.log`、`03`、`07` 报告；`proxy_server.py` SHA `4c73b0a0...89d3`，治理标记 0；RC2 serve 2 次 `19:56:41` |
| 007-P0-02（承接 006-P0-01） | **P0** | 无真实 DSH/第三方独立审查主体、时间、范围、结论、签署；外部审查 `NOT_SIGNED` | **BLOCKED / NOT_SIGNED** | 是 | `09_...md`；内部复核/测试/隔离验证不替代外部审查 |

## P1（发布治理/生产信任根/现场凭据/真实设备）

| ID | 优先级 | 问题 | 007 状态 | 阻塞 ARM64 | 证据/说明 |
|---|---|---|---|---|---|
| 007-P1-01（承接 006-P1-04） | **P1** | 生产信任根未建立：`production_trust_policy.json` `trust_root_status=NOT_CONFIGURED`；无真实 HSM/KMS 密钥、生产证书、凭据；CI production 退出 3 | **NOT_CONFIGURED** | 是（条件 5） | `05_...md`、`logs/31_ci_007_production_mode_block.log`、`evidence/ci_007_production_report.json` |
| 007-P1-02（承接 006-P1-05） | **P1** | 真实远程 WORM/受控审计锚未部署：`remote_audit_anchor.json` `enabled=false/NOT_CONFIGURED`；007 仅在隔离/CI 用本地 HTTPS 测试替身走真实 TLS 客户端 | **NOT_CONFIGURED**（代码强制已 PASS） | 是（条件 5） | `logs/30`、`logs/10/11`、`evidence/ci_007_test_report.json`；`02` 报告 |
| 007-P1-03（承接 006-P1-03） | **P1** | 现场存在无授权改写/重启脚本（`update_rules.py`、`restart_proxy.ps1`、`start_proxy_task.ps1`、`setup.ps1`、`switch_*.py/ps1` 等 17 个顶层脚本）；全目录及规则/密钥继承 `CodexSandboxUsers` 与另一 SID 的 Modify ACL；存在持续外部改写 | **OPEN / FAIL**（仅只读调查） | 是 | `03`、`06` 报告；`logs/02`；icacls 与脚本清单 |
| 007-P1-04（006-P2-12 升级） | **P1** | 现场 `certs\keys` 明文密钥/凭据风险：8 个 306-byte `.key.pem`（EM/EV/OV TLS CA 文件名）、`_secrets.json` 1307B、`_recovery.json` 5682B；宽 Modify ACL；**未读内容/未算哈希，用途有效性待受控确认** | **OPEN / FAIL（现场主机）** | 现场部署前必须治理 | `03`、`06` 报告；`logs/02` 仅元数据枚举 |
| 007-P1-05（承接 006-P1-07） | **P1（准入）** | ARM64 准入条件 1（外部审查）、条件 5（正式签名治理）、条件 6（真实 ARM64 设备）、7（真实 Sherpa native）、8（ASR/TTS/AudioFocus 闭环）未满足；条件 6–8 无条件/不得标 PASS | **BLOCKED / NOT_TESTED** | 是 | `09_...md`；无真实 ARM64 设备与 native/语音运行证据 |
| 007-P1-06（新，源于 007 审查） | **P1** | 生产 CI 仅实现环境变量门禁（缺失即 `NOT_CONFIGURED`），尚无真正 HSM/KMS 签名适配器、生产证书导入/签名调用、生产授权签发集成；需在配置后实现并经演练 | **OPEN（工程实现未完成，本轮仅方案）** | 是（条件 5） | `05_...md` §4/§5；`release_006_pipeline.py` production 模式 |

## P2（治理完整性/前序残余/真机行为）

| ID | 优先级 | 问题 | 007 状态 | 阻塞 ARM64 | 证据/说明 |
|---|---|---|---|---|---|
| 007-P2-01（新） | **P2** | `apply_rule_switch` 本地替换规则并追加审计后才发布远端锚；锚发布失败时本地规则已改、审计头已前进，命令报错；后续启动/verify 因远端头不匹配 fail-closed，但需人工恢复/重新发布本地头 | **OPEN（fail-closed 但不原子）** | 否（生产运维） | `02` 报告 §2.1；`governance.py apply_rule_switch`；建议后续增加锚定恢复流程与演练 |
| 007-P2-02（承接 006-P2-08） | **P2** | Sherpa 半构造 `OnlineRecognizer` native 对象清理无法由 Java 引用释放；JVM 测试仅证明 fail-closed 状态机，native 是否泄漏未证 | **BLOCKED / NOT_TESTED**（007 未改 Sherpa） | 是（条件 7） | 006 H 报告、`SherpaLifecycleEngineTest`；需真实 ARM64 |
| 007-P2-03（承接 006-P2-10） | **P2** | ABI 真机属性/隐藏 API 反射/厂商 native bridge 行为未验证；JVM 策略矩阵通过不代表真机 | **NOT_TESTED**（007 未改 ABI） | 是（条件 6/7） | 006 H 报告；`AbiPolicy.java` |
| 007-P2-04（承接 006-P2-11） | **P2** | Android Keystore 真实行为、Gateway 真实 HTTPS/TLS、错误信息脱敏/日志脱敏/配置导出在真实 Android 运行时未验证 | **NOT_TESTED**（007 未改应用） | 是（条件 6–8） | 006 H 报告；`GatewaySecurityTest` 仅 JVM |
| 007-P2-05（承接 006-P2-14） | **P2** | 现场历史/脚本存在大量未授权 APK 与投递面；旧版无白名单/候选约束；迁移前需资产盘点、逐项审批与清理 | **OPEN / FAIL** | 是 | `03` 报告（APK 目录与历史投递）；`07` 报告 |
| 007-P2-06（承接 006-P2-13） | **P2（残余 P3 影响）** | `AiResponse.realModel(...)` package-private，同包/反射仍可构造带证据 REAL_MODEL；`apiKeyForRuntime()` 同进程可读明文 API key（同进程信任边界残余） | **OPEN（残余）** | 否 | 006 H 报告；需后续 API 封装强化 |
| 007-P2-07（承接 006-P3-18 升级关注） | **P2（记录）** | 007 构建产物仅 `arm64-v8a` 4 个 `.so`；RC1 历史 manifest 记录 4 ABI/16 `.so`；正式目标设备 ABI/页面大小范围需确认；RC1 未被改 | **OPEN（待确认）** | 真实设备准入前确认 | `08` 报告；`evidence/ci_007_test_report.json`；006 G 报告 |

## P3（非阻断改进）

| ID | 优先级 | 问题 | 007 状态 | 证据/说明 |
|---|---|---|---|---|
| 007-P3-01（新） | P3 | `_manifest_max_validity_hours` 对 `NaN` 未显式 `math.isfinite` 拒绝；下游 `timedelta` 抛出 `ValueError`（fail-closed，但错误类型不规范） | OPEN | `02` 报告 §2.2；建议后续显式拒绝非有限数 |
| 007-P3-02（新） | P3 | `governance_cli verify` 的 `_remote_client()` 在内部 try 外；anchor config 无效时直接返回 2，不写 `verify_rejected` 审计 | OPEN | `02` 报告 §2.3；配置错误审计完整性 |
| 007-P3-03（承接 006-P3-15） | P3 | `EndpointPolicy.sanitizeForDisplay` 保留 URL path；若凭证误放 path 仍会显示/入日志；已固定设计需文档规范禁止 path 放密钥 | OPEN（设计记录） | 006 H 报告 |
| 007-P3-04（承接 006-P3-17） | P3 | CI 工具版本采集 `keytool -help` 仅帮助文本，未解析版本号（Gradle 8.2/apksigner 0.9/readelf 2.38 已记录） | OPEN（非功能） | `08` 报告 §2；`ci_007_test_report.json` |
| 007-P3-05（承接 006-P3-20） | P3 | `SERVABLE_STATES` 仍含 `CANDIDATE`；需明确说明"manifest APPROVED 字段不授权，签名 detached 授权 + 候选状态才可服务"策略取舍，或按治理要求收紧为仅 APPROVED | OPEN（策略文档） | `02` 报告 §2.4；`governance.py` |
| 007-P3-06（承接 006-P3-19） | P3 | CI 临时测试 keystore 密码仍硬编码在 `release_006_pipeline.py` 与日志中（`Review006TestOnly!`）；keystore 为 test-only 且运行后删除，无生产密钥，但建议改随机口令/临时文件并清理日志 | OPEN（范围受控） | `release_006_pipeline.py:274-292`；`08` 报告 §5 |

## 已关闭项（007 修复并验证）

| ID | 原问题 | 007 关闭证据 |
|---|---|---|
| 006-P1-06 | 运行时 trust policy 与 remote anchor 可选回落 | **CLOSED（代码/隔离）**：`trust_policy.py`/`remote_audit_anchor.py`/`governance.py`/`proxy_server.py`/`governance_cli.py` 强制；Windows 隔离缺 policy/缺 anchor/生产策略拒绝均 PASS；现场由 007-P0-01 另行跟踪 |
| 006-P2-09 | 24 小时最大有效期未强制 | **CLOSED（代码/隔离）**：`check_payload_expiry` 默认 24h；>24h CLI/API/governance 均拒绝；恰好 24h 接受；manifest 48h 拒绝；CI 授权 2h 通过 |

## 结论

- 007 在代码层关闭 2 项前序缺口（trust policy/remote anchor 可选回落、24h 上限），并新增隔离测试与治理设计。
- 未关闭 P0×2、P1×6，评级维持 **C**；不申请 RC4、不进入 ARM64/8155P 实车测试。