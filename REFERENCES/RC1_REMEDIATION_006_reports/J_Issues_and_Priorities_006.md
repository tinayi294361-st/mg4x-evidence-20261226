# J. 全部问题及优先级清单（MG4X-RC1-REMEDIATION-006）

- 基线：RC1 `c591455aeb0f6362a4360c93101017e9e83bb735`（tag `v2.0.0-rc1`）；005 `d2d496c62e7e53bcc60aa769e40d3b454fa8e366`；006 `feature/rc1-remediation-006` @ `d834abc3911d11b6b1ef07b07285720f7cc302ba`
- 优先级定义：P0 = 发布/安全/外部审查阻塞；P1 = 进入 ARM64 测试前必须解决；P2 = 生产前加固/残余防守面；P3 = 改进/文档/平台说明。
- 状态仅使用：PASS / FAIL / BLOCKED / NOT_TESTED / SIMULATED（及任务要求的 NOT_CONFIGURED）。

## J-1 汇总表

| 编号 | 优先级 | 问题 | 状态 | 是否阻塞下一阶段准入 | 原始证据 |
|---|---|---|---|---|---|
| 006-P0-01 | **P0** | 外部独立审查未进行/未签署（Reviewer NOT_ASSIGNED） | **BLOCKED / NOT_SIGNED** | 是 | `reports/D...md`；无外部签署证据 |
| 006-P0-02 | **P0** | Windows 现场注入器仍是未治理旧版；规则缺 candidate/哈希/授权；历史实际投递 RC2 两次 | **FAIL** | 是 | `reports/B...md`；`logs/40`、`logs/41`、`logs/45` |
| 006-P1-03 | **P1** | 现场存在活跃外部修改、无授权规则改写脚本（`update_rules.py`/`restart_proxy.ps1` 等）与宽 ACL（`CodexSandboxUsers` Modify）；尚未部署/迁移/回滚 | **FAIL（现场治理未闭环）/ BLOCKED（待授权部署）** | 是 | `reports/B`、`C`；`logs/40`、`logs/41` |
| 006-P1-04 | **P1** | 生产信任根未建立：`production_trust_policy.json` 为 `NOT_CONFIGURED`；无真实 HSM/KMS 签名器/凭据/生产证书；CI production 模式阻断退出 3 | **NOT_CONFIGURED** | 是 | `reports/E`、`G`；`evidence/ci_006_production_mode_report.json` |
| 006-P1-05 | **P1** | 远程审计锚未部署：`remote_audit_anchor.json` disabled/NOT_CONFIGURED；所有远程锚测试仅为 InMemory 模拟；本地 `.head` 回放风险仍在无远程锚时存在 | **SIMULATED（设计/模拟测试 PASS）/ NOT_CONFIGURED（真实服务）** | 是 | `reports/F`；`logs/10`、`logs/43` |
| 006-P1-06 | **P1** | 运行时 trust policy 与 remote anchor 为可选参数：未传 `--trust-policy`/未设 `PROXY_TRUST_POLICY` 时回落 005 legacy DEV/隔离模式；未设 `PROXY_REMOTE_AUDIT_ANCHOR_CONFIG` 时仅本地校验；生产部署存在漏配后未强制生产信任根/远程锚的风险 | **FAIL（默认非强制）/ 需生产前修复** | 是（生产部署前必须强制） | `proxy_server.py:144-184`；`governance_cli.py:30-32,44,64`；`governance.py:243`；`C` 差异表 |
| 006-P1-07 | **P1（准入）** | ARM64 准入条件 1 外部代码审查、5 正式签名治理、6 真实 ARM64 设备、7 真实 Sherpa native 运行、8 ASR/TTS/AudioFocus 真实闭环未满足；无条件 6–8 真实设备测试 | **BLOCKED / NOT_TESTED** | 是 | `reports/I`；`logs/30`（仅构建/CI） |
| 006-P2-08 | **P2** | Sherpa 半构造 `OnlineRecognizer` native 对象清理无法由 Java 引用释放；JVM 测试仅证明 fail-closed 状态机，native 是否泄漏未证 | **BLOCKED / NOT_TESTED** | 影响真实 ARM64 准入第 7 项 | `reports/H`；`SherpaLifecycleEngineTest` |
| 006-P2-09 | **P2** | `release_manifest.json` 声明 `authorization_max_validity_hours: 24`，但 `release_authorization.py` 只校验 `expires_at > authorized_at` 与未过期，未强制最大 24h 上限 | **FAIL（策略一致性缺口）** | 生产前修复 | `release_manifest.json` policy；`release_authorization.py` `check_payload_expiry` |
| 006-P2-10 | **P2** | ABI 真机属性/隐藏 API 反射/厂商 native bridge 行为未验证；JVM 策略矩阵通过但非真机 | **NOT_TESTED** | 影响 ARM64 准入第 6/7 项 | `reports/H`；`AbiPolicy.java`、`AbiPolicyMatrix` |
| 006-P2-11 | **P2** | Android Keystore 真实行为、Gateway 真实 HTTPS/TLS、错误信息/日志/导出在真实 Android 运行时未验证（JVM 测试仅覆盖逻辑与模拟） | **NOT_TESTED** | 真实设备测试项 | `reports/H`；`GatewaySecurityTest`；`logs/20` |
| 006-P2-12 | **P2** | 现场 `certs/keys` 存在明文 TLS MITM CA 私钥（005 O-18；006 只读枚举未读取内容、未轮换）；属现场主机安全风险，不是 APK 发布签名密钥 | **FAIL（未处理，范围外/待现场运维治理）** | 现场部署前需资产/密钥治理 | `logs/40` 行 257–283（`NOT_READ_KEYSTORE_AREA`）；005 O-18 |
| 006-P2-13 | **P2（残余 P3 影响）** | `AiResponse.realModel(...)` 为 package-private，同一 `com.mg4x.copilot.gateway` 包内任意代码/反射仍可构造带证据 REAL_MODEL；`apiKeyForRuntime()` 同进程可读明文 API key；属同进程信任边界残余 | **PASS（public API 修复）/ 残余 P3** | 否（阻断同进程任意代码依赖其他控制） | `reports/H`；`AiResponse.java`；`GatewaySecurityTest` |
| 006-P2-14 | **P2** | 现场历史/脚本存在大量未授权 APK 投递面；旧版无白名单/候选约束；当前现场目录其他 APK 仍在，迁移前需资产盘点与逐项审批 | **FAIL（现场治理）** | 现场迁移前 | `reports/B`；`logs/41` all served APK list |
| 006-P3-15 | **P3** | `EndpointPolicy.sanitizeForDisplay` 保留 URL path（userinfo/query/fragment 已丢弃）；若凭证误放 path 仍会显示/入日志；应文档规范禁止 path 放密钥 | **PASS（现有测试固定设计行为）/ 残余 P3** | 否 | `reports/H`；`EndpointPolicy.java`、`GatewaySecurityTest` |
| 006-P3-16 | **P3** | Windows open-fd 测试与 POSIX 断言不同（Windows OS 阻止替换已打开文件）；006 Windows 22/22 + 隔离 runtime fd 检查通过；平台语义须持续记录 | **PASS（Windows 实测）/ 平台差异 P3** | 否 | `reports/H-1-5`；`logs/44`、`logs/42` |
| 006-P3-17 | **P3** | CI 工具版本采集：`keytool -help` 仅输出帮助文本，未解析版本号；其余 Gradle 8.2 / apksigner 0.9 / readelf 2.38 已记录 | **FAIL（记录不完整，非功能阻断）** | 否 | `reports/G-5`；`ci_006_report.json` `tool_versions` |
| 006-P3-18 | **P3** | 构建产物仅 `arm64-v8a` 4 个 `.so`；RC1 manifest 历史记录 4 ABI/16 `.so`；正式目标设备范围需确认；RC1 未被修改 | **PASS（记录差异）/ P3 待确认** | 真实设备准入前确认 | `reports/G-3`、`A`；`release_manifest.json` |
| 006-P3-19 | **P3** | CI 临时测试 keystore 密码硬编码在流水线脚本与日志中；keystore 目录已删除、仅测试用途、无生产密钥 | **PASS（范围受控）/ P3 改进** | 否 | `release_006_pipeline.py:274-292`；`logs/30`、`ci_006_work/logs/sign.log` |
| 006-P3-20 | **P3** | `SERVABLE_STATES` 含 `CANDIDATE`（005 O-14）；与“本地 manifest APPROVED 不可信、由签名授权决定”一致，但需向审查方明确解释该策略取舍 | **PASS（设计记录）/ P3 文档** | 否 | `governance.py:43`；E 报告 |

## J-2 P0/P1 详解（阻塞项）

### 006-P0-01 外部独立审查未签署
- 审查主体未分配（DSH/第三方均未接入）；无审查时间、范围、结论、签署证据；按 006 任务第三节标记 `BLOCKED/NOT_SIGNED`。同环境复核/本报告均不能替代。关闭条件：真实独立审查方完成 D-2 材料审查并出具可验证签署记录。

### 006-P0-02 Windows 现场注入器未治理
- 现场 `proxy_server.py` SHA-256 `4c73b0a0...89d3`（旧版），治理标记全 0；无 `release_manifest.json`/`injector_audit.jsonl`/trust；规则文件无 candidate_id/apk_sha256/authorization_path；`proxy.log` 历史实际投递 RC1 两次、RC2 两次（19:56:41）、RC3 启动于 20:05:25（当前日志无 rc3 命中的 serve 行）；大量其他 APK 被服务。按禁止事项 006 未部署/未覆盖。关闭条件：获明确批准后按 C-4-2 迁移并验证、冻结外部脚本、收紧 ACL。

### 006-P1-03 现场活跃外部修改/无授权变更路径/宽 ACL
- 006 调查期间 `MG4X-AmapCar-0.5.3-v403-cluster.apk` 被外部进程写入占用、规则/日志 mtime 23:22–23:23；存在 `update_rules.py`、`restart_proxy.ps1`、`start_proxy_task.ps1`、`setup.ps1`、`switch_*.py` 等直接修改规则并重启代理的脚本，无签名/审批/审计；目录 ACL 允许 `CodexSandboxUsers` 等 Modify。关闭条件：冻结并替换这些流程，ACL 最小化，治理版部署并记录前后哈希；完成前现场 FAIL。

### 006-P1-04 生产信任根未建立
- `production_trust_policy.json`：`mode=PRODUCTION`、`trust_root_status=NOT_CONFIGURED`、anchor/custody 空；无 HSM/KMS 凭据或真实生产签名/授权密钥；`release_006_pipeline.py --mode production` 明确退出 3 拒绝测试证书回退。设计与隔离验证 PASS/SIMULATED，不等于生产已建立。关闭条件：生产 HSM/KMS 签约、生产 Ed25519 授权密钥托管、pinned production trust policy 配置并独立复核、production CI 实跑通过。

### 006-P1-05 远程审计锚未部署
- `remote_audit_anchor.json` disabled/NOT_CONFIGURED；远端 WORM/日志服务不存在；所有远程锚测试为模拟；本地 `.head` 回放检测仅在模拟锚下验证。关闭条件：部署真实 append-only/WORM 服务端、HTTPS+认证、保留策略、服务端拒绝回滚/冲突，完成真实网络验证并强制生产配置。

### 006-P1-06 默认未强制生产信任策略/远程锚
- `proxy_server.py:144-146`：`PROXY_TRUST_POLICY` 与 `PROXY_REMOTE_AUDIT_ANCHOR_CONFIG` 环境变量可选；`161`/`167` 只有非空时才执行策略/锚；否则 `self.remote_anchor is None` 且 `trust_policy_path=None`，沿用 005 legacy DEV/仅本地校验。`governance_cli.py` 的 `--trust-policy`/`--remote-anchor-config` 同样可选。生产中一旦漏配，验证器不会使用生产公钥，也不会远程锚定。
- 关闭条件：生产模式（或新 flag `--production`）强制要求生产 trust policy 与 remote anchor config，缺失即拒绝；更新部署包装/服务启动参数并测试“缺失即拒绝”。

### 006-P1-07 ARM64 准入条件 6–8 未满足
- 无真实 ARM64 设备，无法验证 native Sherpa、真实加载/释放、ASR/TTS/AudioFocus 闭环；x86 模拟器/JVM 不替代。详见 I 报告；关闭条件：接入真实 ARM64 设备，按 I-2 执行并签署真实运行记录，且生产签名/外部审查前置项关闭。

## J-3 残余与平台项说明（P2/P3）

- P2-08 Sherpa 半构造 native：JVM 状态机 PASS 已证明 fail-closed 行为，未证明 native 分配释放；不得将 fake 测试写成 native 释放成功。
- P2-09 24h max validity：建议在 `check_payload_expiry` 增加 `(expires_at - authorized_at) <= authorization_max_validity_hours`（需要把策略或上限传入验证器）或删除 manifest 未执行声明。
- P2-10/P2-11 真机项：无设备期间保持 NOT_TESTED；真实设备测试时记录 `Build.SUPPORTED_ABIS`、反射结果、Keystore 别名/密文/清除、TLS 证书链与错误脱敏。
- P2-12 现场 TLS MITM 私钥：`certs\keys\*.key.pem`（如 `EM_DV_TLS_CA___G3B__aaa.key.pem`）被枚举为 `NOT_READ_KEYSTORE_AREA`；006 未读取、未修改、未轮换；需现场运维按密钥资产治理，不能与 APK 发布签名混淆。
- P2-14 未授权 APK 投递面：现场历史服务清单见 `logs/41`；治理迁移必须白名单化。
- P3-15 Endpoint path：保留 path 为显示诊断设计；禁止凭证放 path 写进配置规范；Gateway 现有测试覆盖 userinfo/query/fragment。
- P3-16 Windows open-fd：Windows 上替换/删除已打开文件受 OS 约束；新 serve 校验+已开 fd 内容验证通过；POSIX 替换断言仍仅在 Linux 执行。
- P3-17 keytool 版本：建议 `keytool -version` 或 `java -version` 记录。
- P3-18 ABI 数量差异：006 CI 构建 APK 4 个 arm64 `.so`；RC1 manifest 记录 16 个（4 ABI）。需确认目标设备仅 arm64（APK `abiFilters` 设定），并在执行 ARM64 测试前登记。
- P3-19 测试 keystore 密码：仅临时测试密钥，无生产影响；后续改用随机密码/环境变量并禁止日志回显。
- P3-20 CANDIDATE 可服务：签名授权要求可防止无授权发布；若治理方要求“仅 APPROVED 可服务”，需在 manifest 状态机上加签批准或修订任务政策并同步测试。

## J-4 结论

P0 共 2 项均未关闭；P1 共 5 项（含现场治理、生产信任根、远程锚、默认强制配置、ARM64 准入）。因此**不能申请下一阶段发布准入审议**；按任务完成本阶段交付后停止，等待下一阶段授权。
