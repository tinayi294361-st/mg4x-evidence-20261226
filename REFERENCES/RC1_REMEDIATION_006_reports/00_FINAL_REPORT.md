# MG4X AI Copilot — REMEDIATION 006 总报告
## 发布治理闭环与独立准入审查

- 生成时间：2026-12-25（UTC+8）
- 唯一冻结基线：RC1 `v2.0.0-rc1` @ `c591455aeb0f6362a4360c93101017e9e83bb735`，APK SHA-256 `bf2c7fe9db3b6d8e4a67f8967f8c59612029534a8b51b3f9b625b1692dd4f1e6`（未变）
- 005 基线：`feature/rc1-remediation-005` @ `d2d496c62e7e53bcc60aa769e40d3b454fa8e366`（未改）
- 006 工作分支：`feature/rc1-remediation-006` @ `d834abc3911d11b6b1ef07b07285720f7cc302ba`（3 个提交，工作树 clean）
- **总体评级：C（仍有关键治理/发布阻塞；P0 未全部关闭，不具备申请下一阶段发布准入审议条件）**
- 任务完成后停止，等待下一阶段授权；本轮未发布 APK、未生成 RC4、未修改 RC1/稳定分支/旧修复提交、未部署/覆盖 Windows 现场、未轮换生产密钥、未做车辆控制/8155P 实车测试。

## 一、五类评级

| 类别 | 评级/状态 | 依据 |
|---|---|---|
| 1. 工程代码评级 | **B** | 006 新增代码（授权过期、信任策略、远程锚、审计决策、AiResponse 工厂、16KB/签名 CI）经 VM JVM 223/223、治理测试 14/14+22/22、Windows 隔离 27/27 + 治理测试 36/36 验证；残余 P2/P3 问题存在（见 J），未发现关键代码缺陷；因外部独立审查未签、生产签名/信任根未配置、默认信任策略非强制，不给 A |
| 2. 发布治理评级 | **C** | 两个 P0 未关闭：Windows 现场仍为未治理旧版且历史投递 RC2；外部独立审查 BLOCKED/NOT_SIGNED。P1 未闭环：生产信任根/HSM/KMS `NOT_CONFIGURED`、远程审计锚 `NOT_CONFIGURED`、16KB/签名 CI production 模式阻断、运行时 trust policy/remote anchor 默认可选（漏配回落 legacy）、ARM64 准入条件 6–8 BLOCKED |
| 3. 外部审查评级 | **BLOCKED / NOT_SIGNED** | 无 DSH/第三方审查主体、无审查时间/范围/结论/签署；D 报告已备齐材料，未伪造签署，同环境复核不替代 |
| 4. ARM64 准入评级 | **BLOCKED** | 条件 1 外部代码审查未签；条件 5 正式签名治理 NOT_CONFIGURED；条件 6 无真实 ARM64 设备；条件 7 真实 Sherpa native 运行 NOT_TESTED；条件 8 ASR/TTS/AudioFocus 真实闭环 NOT_TESTED（6–8 不得标 PASS） |
| 5. 真实设备运行评级 | **NOT_TESTED / BLOCKED** | 无真实 ARM64 设备；x86 模拟器/JVM 不替代；未进行 MG4X 车机安装/8155P 测试/车辆控制 |

## 二、各阶段完成情况

### 1. 基线保护（A）— PASS
主仓、RC1 tag/APK/`SHA256SUMS`、005 分支/证据包哈希全部未变；受保护分支头一致；006 独立工作树 clean；未触碰 Launcher 5.2 / Control 1.36；未生成 RC4/未发布 APK。

### 2. Windows 现场只读调查（B）— 只读调查 PASS，现场治理 FAIL（P0）
- 现场 `C:\Users\29436\MG4-APK-Injector`：`proxy_server.py` 仍为旧版 `4c73b0a0...89d3`（2026-12-21，治理标记全 0）；`store_rules.json` 为 `eb8c7aef...`（23:22:25），缺 `candidate_id`/`apk_sha256`/`authorization_path`，指向 `MG4X-AmapCar-0.5.2-v402-cluster.apk`；无 `release_manifest.json`/`injector_audit.jsonl`/trust 文件。
- 进程 `PID 42104`（Python312，23:22:31 启动）监听 `192.168.137.1:443`；计划任务 `\MG4APKProxy` Running；无专用服务/启动项。
- `proxy.log` 历史：RC1 于 19:46:34 命中 2 次；**RC2（QUARANTINED）于 19:56:41 命中 2 次**；RC3 于 20:05:25 记录启动 APK 但当前日志无 rc3 命中 serve 行；另服务过大量其他未授权 APK。
- 现场在调查期间被外部流程持续修改：`MG4X-AmapCar-0.5.3-v403-cluster.apk` 写入占用（261,120→522,240 bytes），规则/日志 23:22–23:23 更新；存在 `update_rules.py`、`restart_proxy.ps1`、`start_proxy_task.ps1`、`setup.ps1`、`switch_*.py` 等可无授权改写规则/重启的脚本；ACL 允许 `CodexSandboxUsers` 等 Modify；`certs/keys` 有明文 TLS MITM CA 私钥（未读取/未处理）。
- 006 对现场零写入；现场“前后不变”仅在隔离验证窗口（23:28:27 前后三文件哈希/mtime 未变），不能表述为现场已治理。

### 3. Windows 隔离验证（C）— 隔离验证 PASS，现场部署 BLOCKED
- 独立目录 `C:\Users\29436\MG4X-Injector-006-Validation\instance-006`、密钥目录 `keys-006`（在注入器目录外）；代码包 SHA 与 VM 一致；使用显式 Python312（含 `cryptography 51.0.1`）。
- `windows_instance_validation_006.py` **27/27 PASS**：固定测试 APK、Ed25519 授权（含 expires）、错误签名/过期/缺授权/6 项身份绑定/APK 篡改/旧授权重放/规则篡改/未知 APK/无授权拒绝、生产策略 NOT_CONFIGURED 与远程锚 NOT_CONFIGURED fail-closed、隔离 DEV 策略通过、规则切换备份+actor+前后哈希+审计、runtime startup/serve/open-fd/serve_refused、过期授权 startup_refused 审计、24 条哈希链有效（`verify_ok=2`、`verify_rejected=17`）、公私钥隔离、现场目录未变。
- Windows 上 `test_governance_006.py` 14/14、`test_governance.py` 22/22 PASS。
- 报告给出旧版 vs 治理版差异、迁移（待批准）、回滚与部署风险方案；**未执行部署**。

### 4. 外部独立审查（D）— 材料 PASS，签署 BLOCKED/NOT_SIGNED
- 已准备 RC1 基线哈希、005 提交及完整 diff、发布授权协议与验证实现、审计并发/回放测试、Gateway REAL_MODEL 测试、Sherpa 生命周期测试、ABI fail-closed 测试、16KB/临时签名记录、全部未关闭问题清单。
- 未接入 DSH/第三方，无审查人主体/时间/范围/结论/签署；按任务规则如实标 `BLOCKED/NOT_SIGNED`，未伪造，不用内部复核替代。

### 5. 生产信任根与正式签名治理（E）— 设计/接口测试 PASS；真实生产 `NOT_CONFIGURED`
- 实现/验证：授权 `expires_at` 必填且带时区、`expires_at > authorized_at`、当前未过期拒绝；`authorize_release.py --expires-at` 缺省 +24h；DEV/PRODUCTION/PRODUCTION_SIMULATED 策略隔离；DEV 锚禁止用于 PRODUCTION；PRODUCTION 未配置抛 `ProductionTrustRootNotConfigured`；生产策略需 pinned fingerprint + PEM SHA + custody；`PRODUCTION_SIMULATED` 仅显式测试开关；注入器/CLI 在提供 `--trust-policy` 时接入并 fail-closed。
- 真实生产信任根、HSM/KMS 签名器、生产证书/凭据、正式发布授权私钥均 **NOT_CONFIGURED**；production CI 退出 3 拒绝用测试证书回退。
- 报告明确区分：RC1 测试证书（`CN=MG4X AI Copilot 2.0 RC Test Signing...`，cert SHA `0c13b1...`）、005 DEV 公钥、006 临时测试证书（`CN=MG4X Review006 Temporary Test Signing ONLY...`，SHA `cfc573...`，临时 keystore 已删）、禁止 CN=probe；给出正式证书托管、私钥存储/权限、CI OIDC/HSM 签名、丢失/泄漏应急、Android 升级兼容与 v3 lineage 合法迁移方案。未执行密钥轮换。
- 另发现策略缺口：manifest 声明 `authorization_max_validity_hours: 24`，验证器未强制 24h 上限（只强制有效窗口/未过期）；运行时 trust policy 未传时回落 legacy（J 记录 P2/P1）。

### 6. 远程审计锚（F）— 设计/模拟测试 SIMULATED；真实服务 `NOT_CONFIGURED`
- `remote_audit_anchor.py`：HTTPS-only、禁重定向、Bearer token 环境变量、配置拒绝 NOT_CONFIGURED/非 HTTPS/空 namespace/token；`verify_local_against_remote` 检测本地链无效、锚缺失、head 不一致、远程不可用；`publish_local_head` 拒绝旧 head 回滚与同 seq 冲突；空日志仅显式 `allow_empty_bootstrap=True` 允许；不降级本地校验。
- 单测覆盖旧 head 回放、删除、插入、重排、旧版本回放、锚点缺失、配置拒绝、Rules 启动/serve/失败拒绝、CLI verify；VM 14/14、Windows 14/14 与隔离 NOT_CONFIGURED fail-closed。
- 真实 WORM/受控日志服务、远程端点/凭据未部署（`remote_audit_anchor.json` disabled/NOT_CONFIGURED）；未宣称远程审计已部署。默认未配置远程锚时仅本地链校验（J P1-06）。

### 7. 16KB 与签名 CI（G）— test 模式 SIMULATED 全通过；production NOT_CONFIGURED 阻断
- 流水线顺序：构建→预对齐 ZIP/ELF 检查→ZIP 重排副本→内容一致性→（测试临时证书签名 / production 无 HSM 即阻断）→`apksigner verify`→签名后 16KB+内容一致性→签名后 SHA-256→隔离测试授权生成/验证→证据。
- test 模式（`status=SIMULATED`，退出 0）：Gradle BUILD SUCCESSFUL；unsigned `7d3343...9b60`；pre-align ELF 16KB true / ZIP false（8192/12288 offsets）；align 后 `437133...49ea` ZIP/ELF true；21 条目内容一致；临时测试证书签名 `599aea06...9362`（59,252,233 bytes，未发布），`apksigner verify` rc=0 v1=False/v2=True/v3=True；签名后 4 个 `.so` 全部 `data_offset % 16384 = 0`、PT_LOAD align `0x4000`、payload 一致（ZIP 21→24 新增 3 个 v1 META-INF）；临时 keystore 已删除；测试授权 `CI-006-TEST-ONLY` 验证通过。
- production 模式：build/align 通过后 `production_sign=NOT_CONFIGURED`，缺 `MG4X_HSM_SIGNING_ENDPOINT/TOKEN/KEY_ID`，拒绝临时证书，报告 `status=NOT_CONFIGURED`，退出码 3。
- 逐个 `.so` 详细 data_offset 与 PT_LOAD 见 G 报告及 `evidence/ci_006_report.json`。

### 8. 005 残余工程问题（H）
- **AiResponse public 构造器**：006 修复为 package-private 构造 + public `of()` 禁止 REAL + package-private `realModel()` 要求文本/请求 ID/响应 ID/响应 SHA/environment 非 UNKNOWN；`isRealModel()/isOk()` 需 `gatewayVerifiedReal`+完整证据；新增 3 项 Gateway 测试，JVM 全量 223/223 PASS。同包内残余 P3 记录。
- **Sherpa 半构造 native 对象**：JVM 状态机 fail-closed 通过，native 实际是否泄漏 **BLOCKED/NOT_TESTED**，需真机/上游修复；不得表述为 native 释放成功。
- **ABI 真机属性/反射**：JVM 矩阵+fail-closed preflight PASS；真机行为 **NOT_TESTED**。
- **Endpoint path 保留**：userinfo/query/fragment 已丢弃，path 保留为诊断设计（P3 残余，禁止把凭证放 path）。
- **Windows open-fd 平台差异**：Windows 上 22/22 + 隔离 runtime fd 检查 PASS；POSIX 替换断言/Windows 句柄语义差异记录 P3。

### 9. ARM64 设备准备（I）— 方案 PASS，准入 BLOCKED
- 条件 1 外部审查 NOT_SIGNED；2 JVM 223/223 PASS；3 Android 构建 PASS；4 16KB/临时签名验证 PASS（SIMULATED）；5 正式签名治理 NOT_CONFIGURED；6 真实 ARM64 设备 BLOCKED；7 真实 Sherpa native NOT_TESTED；8 ASR/TTS/AudioFocus 真实闭环 NOT_TESTED。**第 6–8 项不得标 PASS。**
- 已给出设备要求（型号/Android/ABI/安全限制登记字段）、安装/启动/权限/麦克风/ASR/TTS/AudioFocus 测试步骤、native 生命周期/异常恢复测试、30 分钟与 6 小时稳定性计划及记录模板；未在 x86 模拟器/JVM 替代真机；未做 MG4X 车机/8155P/车辆控制测试。

### 10. 问题清单（J）与证据包（K）
- P0 2 项、P1 5 项、P2 7 项（含 1 项残余 P3 影响）、P3 6 项，明细与原始证据见 `reports/J_Issues_and_Priorities_006.md`。
- 证据包 `RC1_REMEDIATION_006_Evidence.zip` 与 `SHA256SUMS.txt`、包外 `.sha256` sidecar 已生成；大型测试 APK 留在 `ci_006_work` 未发布，逐文件哈希已纳入清单。

## 三、最终结论

**总体评级 C。** 006 已完成工程代码闭环（授权过期、信任策略、远程锚接口、16KB/签名 CI、AiResponse 加固、Windows 隔离实例验证）并准备齐全 A–K 材料；但以下阻塞未关闭：
1. **P0** 外部独立审查未签署（`BLOCKED/NOT_SIGNED`）。
2. **P0** Windows 现场旧注入器未治理，规则缺 candidate/哈希/授权，历史实际投递 RC2，且现场存在活跃外部修改、无授权改写脚本与宽 ACL；006 未部署（被禁止）。
3. **P1** 生产信任根/HSM/KMS 签名器、远程 WORM 审计锚、production CI 签名均 `NOT_CONFIGURED`；运行时 trust policy/remote anchor 仍为可选，存在漏配回落 legacy 风险。
4. **P1** ARM64 条件 5–8 未满足：无真实 ARM64 设备、真实 Sherpa native 与 ASR/TTS/AudioFocus 闭环 `NOT_TESTED/BLOCKED`。
5. 残余 P2/P3：Sherpa 半构造 native 清理未证明、ABI/Keystore 真机未测、24h max validity 未在代码强制、现场 TLS 私钥未治理、Endpoint path 保留、工具版本记录等（详见 J）。

按任务要求，**不申请下一阶段发布准入审议**；本阶段完成后立即停止，等待下一阶段授权（外部独立审查签署、现场治理部署批准、生产信任根/HSM/远程锚配置、真实 ARM64 设备接入）。
