# 07. 注入器仓库治理版 vs Windows 现场差异报告（007）

**审查对象**：仓库 007 分支 `feature/rc1-remediation-007` @ `86073c0` 的 `release-pipeline/` 与 Windows 现场 `C:\Users\29436\MG4-APK-Injector`。  
**方法**：仓库源码/测试 + Windows 只读快照（`logs/02_windows_field_survey_007.log`）。**007 未部署、未覆盖现场。**

## 1. 差异总表

| 维度 | 仓库治理版（007 @ `86073c0`） | Windows 现场（2026-12-25 23:51 快照） | 差异/风险 |
|---|---|---|---|
| `proxy_server.py` | 007 强制版；强制 trust policy + remote anchor；每次启动/serve 校验锚；serve 使用已验证 fd | 29,187 bytes；mtime 2026-12-21 21:37:48；SHA-256 `4c73b0a0d54faf5def65c780e14e98269c83b2bd69539cf49ea16c09a91189d3`；治理关键字命中 0 | **仍是未治理旧版**，无法验证候选/授权/APK SHA/远端锚 |
| Release manifest | `release-pipeline/manifest/release_manifest.json`（RC1 FROZEN；RC2/RC3 QUARANTINED；政策 `authorization_max_validity_hours=24`） | 现场无 `release_manifest.json` | 现场无候选清单/隔离状态概念 |
| 规则文件 `store_rules.json` | 由授权 CLI 切换；含 candidate_id、apk_sha256、authorization_path；审计记录旧/新哈希与操作者 | 1,089 bytes；SHA-256 `15ebfc85...`；键仅 `_target_apk, apk_path, apk_size, patch, serve`；`candidate_id=空`、`apk_sha256=空`、`authorization_path=空`；指向 `apk/MG4X-AmapCar-0.5.4-v404-cluster.apk` | 现场可指任意 APK；无授权/哈希绑定 |
| 启动授权/签名 | Ed25519 detached authorization，`authorized_at→expires_at ≤24h`，绑定 candidate、APK SHA、package/version、git commit/tag、signer cert SHA 等；policy 公钥指纹必须匹配 | 无任何授权文件/公钥验证/24h 过期/有效期检查 | 现场无授权即可服务和换包 |
| Trust policy | 生产策略存在但 `NOT_CONFIGURED`；运行时缺失/生产未配置**直接拒绝启动**；DEV 测试策略仅隔离测试用 | 无 `trust/` 目录、无策略文件、无校验 | 现场零策略强制 |
| 远程审计锚 | `remote_audit_anchor.py` 强制 remote anchor；空/不可用→拒绝启动与 serve；`governance_cli` 必填 anchor config | 无远程锚配置/客户端/head 同步 | 现场无防回滚审计锚 |
| 本地审计 | `injector_audit.jsonl` 哈希链 + 文件锁 + `.head`；记录 `startup/verify_ok/verify_rejected/rule_change/serve_verified/serve_refused`、操作者、前后哈希、APK SHA | 无 `injector_audit.jsonl`；仅有文本 `proxy.log`（347,934 bytes/3,231 行），可被现场宽权限账户改写 | 现场无篡改可检出的决策审计 |
| 规则切换 | `governance_cli apply-rules` 需 policy + anchor config + audit + 签名授权；先验锚、备份、替换、审计、publish head | 直接由 `update_rules.py` 等改写 `store_rules.json`，无授权/无审计/无备份哈希记录（存在 `.bak-before-*` 文本备份，但无签名/无链） | 任何沙箱权限账户可改规则 |
| 服务文件校验 | `open_verified_apk` 对打开 fd 做 SHA-256 并绑定 manifest/授权；serve 使用同一 fd；TOCTOU 已收敛 | 旧版直接按路径/文件下发；无 manifest/授权/哈希绑定 | 测试/运行中替换 APK 不被阻止 |
| 计划任务 | 可配置服务/任务；必须设置 `PROXY_TRUST_POLICY`、`PROXY_REMOTE_AUDIT_ANCHOR_CONFIG`、`PROXY_AUTHORIZATION_PUBKEY` 等强参数 | `\MG4APKProxy` Running；LastRun `2026-12-25 23:50:18`；LastTaskResult `267009`；直接执行 Python312 `proxy_server.py`；WorkingDirectory 现场 | 现场任务不会提供强制参数，直接启动旧版 |
| ACL | 仓库不控制现场主机 ACL；设计目标为单账户最小权限 | 现场全目录/密钥继承 `YI\CodexSandboxUsers:(I)(OI)(CI)(M)` 与另一 SID `(I)(OI)(CI)(M)`，可改脚本/规则/密钥 | 宽权限；与外部自动化叠加 |
| 改写/重启脚本 | 无（治理变更仅通过 CLI） | `update_rules.py`、`restart_proxy.ps1`、`start_proxy_task.ps1`、`setup.ps1`、`switch_*.py/ps1`、`dl-v21*.ps1` 等 17 个顶层脚本；无授权/无审计 | 无授权变更路径 |
| 现场密钥 | 注入器只应持验证公钥/策略/token；隔离验证确认实例目录无私钥 | `certs\keys` 有 8 个 306-byte `.key.pem`、`_secrets.json`、`_recovery.json`，明文且宽 ACL | 高风险；内容未读取，用途待受控确认 |
| 运行状态 | 隔离 35/35 PASS（测试替身） | 旧版正在运行；23:38 v403/PID 32380 → 23:51 v404/PID 35324；调查期间持续外部改写 | **仓库安全实现与现场投递环境断层仍存在** |

## 2. 现场未授权投递证据（与治理版能力对照）

- 现场 `proxy.log` 3,231 行中：
  - RC1：`19:46:34` serve 2 次；
  - **RC2（QUARANTINED）**：`19:56:41` serve 2 次；
  - RC3（QUARANTINED）：`20:05:25` 启动 APK，无 serve 命中行。
- 现场 APK 文件：RC1 `bf2c7fe9...f1e6`、RC2 `13505312...9565`、RC3 `054cca8f...d6a6`。
- 治理版应当：无 manifest/授权/远端锚策略→拒绝启动；RC2/RC3→`BLOCKED_CANDIDATES` 拒绝；APK SHA 不匹配或换包→拒绝对应授权；serve 前重校验 fd 并发布审计 head。
- 现场旧版无这些能力，因此历史 RC2 两次投递真实发生；且当前仍以无授权规则继续服务 AmapCar v404。

## 3. 结论

- 仓库治理版已实现 007 强制 fail-closed，并经 VM/Windows 隔离验证；
- **现场注入器未部署该实现，仍是可任意换包/改规则的旧版，并处于持续外部改写状态**；仓库与现场之间的发布治理断层未闭合（P0）。
- 007 遵守不部署/不覆盖现场禁令；后续须在明确授权下先隔离外部自动化与旧任务、收敛 ACL/密钥，再部署治理版并接入真实生产信任根/远程锚。