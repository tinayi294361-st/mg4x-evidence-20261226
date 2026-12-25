# 005 全部问题与优先级清单（MG4X-RC1-REMEDIATION-005）

- 基线：005 分支 `feature/rc1-remediation-005` @ `d2d496c62e7e53bcc60aa769e40d3b454fa8e366`
- 说明：本清单同时列出 **004 遗留中已关闭项** 与 **005 结束后仍开放/残余项**；优先级 P0 为发布/安全阻塞，P1 为进入 ARM64 测试前必须解决，P2 为生产前加强/防守面，P3 为改进/测试平台说明。现场与生产密钥相关项本轮未执行（符合禁止事项），不得误写为已修复。

## 一、已关闭项（有代码与测试证据）

| 编号 | 004 遗留问题 | 005 关闭证据 | 状态 |
|---|---|---|---|
| R1-CODE | 发布链无签名授权、manifest APPROVED 可自改、规则可改绕过 | 签名授权 `release_authorization.py`/`authorize_release.py`；`manifest_approved_without_signature_is_rejected`、`replace_apk_or_copy_old_authorization_rejected`、`rules_tamper_rejected`、`rc2_rc3_and_probe_cert_always_rejected`；VM 22/22、Windows 22/22、隔离实例 19/19 | 代码/隔离验证关闭；**现场未部署仍开放** |
| R1-PIPE | 审计日志并发重复/链断 | 跨线程 RLock + 跨进程 flock/locking、链哈希+head、并发测试 12 线程 ×20 与 4 进程 ×25；删除/改/重排/重放/尾部/缺 head/损坏停服测试 | 关闭（本地 anchor 局限见下） |
| H1 | fake transport 自报 REAL、REAL_MODEL 缺证据 | Gateway 仅内置 `OpenAiCompatTransport` + REAL + traceable evidence 才产 REAL_MODEL；fake/simulated 降级；12 项 GatewaySecurityTest | 关闭（JVM HTTPS 测试） |
| H1-REDACT | endpoint userinfo/密钥/日志/导出泄漏 | `EndpointPolicy.sanitizeForDisplay` 丢弃 userinfo/query/fragment；Redaction USERINFO；Keystore 加密清除；测试覆盖编码/非法 URI/导出/错误脱敏 | 关闭（JVM 测试） |
| F/G（Sherpa） | finish 异常不释放、重复释放、release 并发、static 多实例 | `SherpaLifecycleEngine` 状态机修复；18 项 `SherpaLifecycleEngineTest`；T1 220/220 | JVM 状态机关闭；native 未证（见下） |
| ABI | x86 翻译层/未知状态 fail-open | `AbiPolicy` + fail-closed preflight；`abiPolicyMatrix`、`abiPreflightFailsClosedWithoutCreatingBackendOrStreams` | JVM 关闭；真机未证 |
| R1-16KB | 签名后对齐破坏签名/流程不可验证 | 005 副本按“构建→ZIP 对齐→签名→verify→SHA-256”复测通过（临时测试证书） | 流程验证通过；CI 接入/生产签名未完成 |

## 二、仍开放/残余问题（按优先级）

| 优先级 | 编号 | 问题 | 证据/影响 | 下一步 |
|---|---|---|---|---|
| **P0** | O-1 | **外部独立审查未签署**（DSH/第三方）：`Reviewer=NOT_ASSIGNED`、`Status=BLOCKED/NOT_SIGNED`、无签名 | `reports/I_External_Independent_Review_Signoff_Report.md`；验收项 8 未通过；同环境复核不能替代外部审查 | 由真实 DSH/独立环境只读重跑并签署；未签署前不得定 A、不得申请 ARM64 测试 |
| **P0** | O-2 | **Windows 现场注入器仍是未治理旧版**：`proxy_server.py` `4c73b0a0...89d3`（与 004 原始副本一致），无 manifest/audit/trust，现场 `store_rules.json` 无 candidate/哈希；`proxy.log` 历史 19:46/19:56 实际投递 RC1/RC2（RC2 QUARANTINED） | `reports/C_...md`；`logs/50`、`51`、`58`；`logs/54` 只证明隔离目录验证，不证明现场 | 下一阶段单独授权：备份、部署治理版、重启、部署后验证（本轮禁止） |
| **P1** | O-3 | **生产信任锚未建立**：仅 DEV 测试公钥；HSM/KMS、双人控制、公钥 out-of-band 供给、CI 签名服务均未实施；RC1 测试证书不是生产证书 | `reports/A_...md`、`SIGNING_AND_16KB_VERIFIABLE_PLAN_005.md`、004 F；`trust/README.md` 明确 DEV ONLY | 审批并建设生产 HSM/KMS 签名与信任锚，执行 004 F 方案 |
| **P1** | O-4 | **审计 `.head` 本地回放局限**：攻击者同时替换旧日志+旧 `.head` 时本地链自洽；当前无远程/WORM anchor | `reports/B_...md`；`test_replay_old_log_and_partial_write_detected` 注释明确该限制 | 生产前接入远程不可变/WORM 审计锚或带外锚点；重启校验独立锚 |
| **P1** | O-5 | **16KB 与正式签名流程未接入自动化 CI/流水线**：005 仅手动副本验证，使用临时测试证书；`align_apk_16k.py` 手动执行 | `reports/16KB_APK_Alignment_Verification_005.md`；`logs/60`–`70` | 按方案第 2 节固化构建→对齐→签名→verify→16KB→SHA-256 门禁 |
| **NOT PASS（P1 准入）** | O-6 | **ARM64 真机准入条件 6–8 未满足**：无真实 ARM64 设备、未做真实 Sherpa native 运行、未做 ASR/TTS/AudioFocus 真实语音闭环 | `reports/K_ARM64_Admission_Checklist.md` 第 6–8 项均 NOT PASS；无真机；T3/T4/T5 未执行 | 准备真实 ARM64 设备并取得批准后执行 T4/T5；禁止用模拟器/翻译层冒充 |
| **P1** | O-7 | **Sherpa native 半构造 `OnlineRecognizer` 资源无法由 Java 引用释放**：构造中途抛异常只能 fail-closed（不重试、不 decode、清理可获得引用），真实 native 是否泄漏未证明 | `reports/G_...md` §G-4；JVM FakeBackend 不能证明真实 JNI 释放 | native 层/上游修复或真机仪器测试确认；保持默认禁止自动重试 |
| **P2** | O-8 | **`AiResponse` public 构造器**：同进程代码可自行 `new AiResponse(REAL_MODEL, ...)`；`isRealModel()` 不验证来源；Gateway 仍不会由 fake transport 产出 REAL_MODEL | `reports/E_...md` §E-4；`AiResponse.java` public 构造器 | 收紧构造权限/引入不可伪造来源 token；当前依赖调用方只消费 Gateway 输出 |
| **P2** | O-9 | **Gateway/Endpoint 残余**：`sanitizeForDisplay` 保留 URL path（若 token 在 path 仍会显示）；`Redaction` 依赖已知敏感模式；`apiKeyForRuntime()` 可返回明文供同进程读取；真实 Android Keystore 行为未实机验证 | `reports/F_...md` §F-4 | 凭据仅放头；扩展敏感模式；真机验证 Keystore |
| **P2** | O-10 | **ABI 策略真机行为未验证**：隐藏 API `SystemProperties` 反射、空串/缺省 bridge 语义、实际加载 ABI 在真实 ROM/8155P 未知；策略只降低风险不等于 ARM64 验证 | `reports/H_...md` §H-4 | 真机读取 `getprop ro.dalvik.vm.native.bridge`/`SUPPORTED_ABIS` 并验证加载 arm64 库 |
| **P2** | O-11 | **Sherpa backend `release()` 失败后幂等不重试**：资源可能仍存在；只记失败/计数，不二次盲释放 | `reports/G_...md` §G-4 | 进程级重启策略；真机/仪器确认 |
| **P2** | O-12 | **本地审计/清单/规则文件权限与主机信任**：依赖目录 ACL（Windows 权限语义不同）；同机写权限攻击者仍可替换整个治理文件（签名授权保护 APK 身份但不防本机删除审计） | `reports/B_...md` §B-3、A §A-4 | 主机最小权限/ACL 审计、远程日志、WORM 制品库 |
| **P3** | O-13 | **签名工具私钥路径检查只覆盖仓库布局**：`authorize_release.py` 只拒绝 `release-pipeline/injector` 相对其自身布局的路径；relocated 副本不覆盖；不能代替 HSM/主机隔离 | `reports/A_...md` §A-4；`windows_instance_validation.py` 首轮发现并修正断言 | 运行纪律：签名机/HSM 与注入器主机分离，私钥永不上注入器主机 |
| **P3** | O-14 | **`SERVABLE_STATES` 含 `CANDIDATE` 的策略取舍**：与 004 “必须 manifest APPROVED”不同；005 刻意不信任本地 `APPROVED`，改由签名授权决定可服务性（FROZEN/QUARANTINED 永远拒绝） | `reports/A_...md` §A-2-3；`manifest/release_manifest.json` | 外部审查/发布策略负责人确认；如坚持 APPROVED-only 需修改状态策略并重测 |
| **P3** | O-15 | **`test_open_fd_is_fixed_during_serve` Windows 平台差异**：POSIX 才执行替换断言；Windows 靠 OS 打开句柄阻止替换，未做应用层替换断言 | `reports/B_...md` §B-3；`test_governance.py:278` | 接受平台语义差异或在 Windows 用 ACL/共享测试补充；不影响 VM 22/22 |
| **P3** | O-16 | **16KB 签名说明差异**：005 用 `apksigner sign` 默认生成 3 个 META-INF v1 文件（24 entries），verify 仍 v1=false/v2=true/v3=true；与 004 E 21 条目测试输出不同 | `reports/16KB_..._005.md` §4–5；`entry_consistency.json` | 报告/流水线按实际工具输出记录；v1 是否关闭需按兼容性确认 |
| **P3** | O-17 | **构建 `abiFilters 'arm64-v8a'` 与 RC1 manifest 16 个 `.so` 记录差异**：005 APK 仅 4 个 arm64 `.so`；RC1 冻结 manifest 历史记录 4 ABI/16 项（未改 RC1） | `reports/16KB_..._005.md` §3；`K` 附加条件 | 确认目标设备支持 ABI 与发布说明；不修改 RC1 基线 |
| **P2** | O-18 | **现场存在 HTTPS MITM 代理证书私钥** `pki`/`certs`（非 APK 发布签名密钥）；本轮未读取、未修改 | `reports/C_...md` §C-3 | 现场运维按最小权限/离线保管治理；不属本轮密钥轮换范围 |
| **P3** | O-19 | **未执行项（非缺陷）**：T3/T4/T5、车辆控制、RC4、APK 发布、密钥轮换、现场部署均按禁止事项未执行 | 全报告 | 等待下一阶段授权 |

## 三、建议关闭顺序

1. O-1 外部独立审查签署（否则不可定 A/申请 ARM64）；
2. O-3/O-4 生产信任锚 + 远程审计锚；
3. O-2 现场治理版部署与验证（单独授权）；
4. O-5 将 16KB/签名/授权接入 CI；
5. O-6/O-7/O-10 真实 ARM64 设备、native 验证与语音闭环；
6. 其余 P2/P3 在生产前整改。