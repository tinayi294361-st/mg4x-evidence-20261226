# MG4X AI Copilot — REMEDIATION 009 总报告
## SSH 身份归因、现场权限风险治理与发布信任链准入审查

- 生成时间：2026-12-26（UTC+8）
- 阶段性质：**只读调查 + 证据整理 + 独立目录隔离验证 + 独立分支代码审查 + 治理设计**；未修改 Windows 现场、未操作私钥、未发布 APK、未执行 ARM64/8155P/车辆测试。
- 唯一冻结基线：RC1 `v2.0.0-rc1` @ `c591455aeb0f6362a4360c93101017e9e83bb735`
  - RC1 APK SHA-256：`bf2c7fe9db3b6d8e4a67f8967f8c59612029534a8b51b3f9b625b1692dd4f1e6`（3 份副本一致，未改）
- 005：`d2d496c62e7e53bcc60aa769e40d3b454fa8e366`（未改）
- 006：`d834abc3911d11b6b1ef07b07285720f7cc302ba`（未改）
- 007：`86073c09401e4bbe814446228aab24a7a438d6fa`（未改；007 证据包 `4071e38079c12ebc1d8a91418c6c0ddec073be3a897f16661643eb98b339c260` 未变）
- 008：`2912dd9859d7df395e2cdb593101e3c922fc46c5`（未改；008 证据包 `2723ebb03ea4bdf07ae39f6da04ee25e3cb85df2ae2440f929cd7a3fe4ee2c23` 未变；008 已完成并停止）
- 009 分支：`feature/rc1-remediation-009`；HEAD `8bf1158940279ab49d2ab1c9afd22c3c95bbeeae`（仅在 008 基线上新增隔离验证工具 `release-pipeline/tests/change_control_validation_009.py`，未改生产代码；工作树 clean；未合并）
- **最终总评：D（较 008 的 C 下调；不具备发布、ARM64 或实车准入，P0/P1 未关闭）**

> 评级口径：A = 已满足准入；B = 基本满足但有可控残余；C = 未达准入、治理进行中；D = 严重风险/治理失效且持续；F = 不可接受；BLOCKED / NOT_TESTED / SIMULATED / UNKNOWN 为独立状态。下调原因不是 009 引入了新故障，而是 009 新增直接证据表明：SSH 入口监听全接口、`sshd_config` 对 Authenticated Users 可 Modify、现场宽 ACL 含无法解析的未知 SID、SSH 会话持续高频且快照后仍活跃、历史 RC2 完整下载无授权验证且执行主体不可追；在未整改情况下比 008 评估时风险面更大。

---

## 一、八类最终评级（依据 009 实际证据）

| 类别 | 009 评级/状态 | 依据摘要 |
|---|---|---|
| 工程代码 | **B（维持 008，未提升）** | 009 未改生产代码；43/43 现有治理测试 PASS；009 隔离验证 12/12 PASS（SIMULATED）；005–007 fail-closed 主体成立；但代码探针发现 3 项残余（运行时接受 DEV policy、rules/patch 未纳入授权签名、rule switch 远程锚失败不回滚），另有文档/证据强度 P2 问题 |
| SSH 身份归因 | **C（部分归因，自然人与执行主体 UNKNOWN）** | 直接证据确认 411 次成功公钥登录全部为 `29436` / `100.101.178.3` / `SHA256:Hv0w...M6Fo`，节点 `muse` 与本机 `yi` 同属 Tailscale 账户 `tinayi294361@gmail.com`；v406/v408/v409 有 PowerShell 命令正文，v407 命令正文缺失；SSH 会话与文件写入仅时间关联（B），自然人/自动化控制者 UNKNOWN |
| Windows 现场治理 | **D（较 008 的 C 下调；P0 开放）** | 旧 `proxy_server.py`（`4c73b0a0...89d3`）仍运行且无授权/审计校验；现场宽 Modify ACL 含 `CodexSandboxUsers` 与未知 SID；`sshd_config` 对 Authenticated Users 可 Modify；SSH 监听 `0.0.0.0:22`/`:::22`；快照后仍有 8 次 SSH 成功登录；v409 仍为当前规则，现场无 `release_manifest.json`；未做任何现场整改 |
| 密钥资产治理 | **C（清单与权限审计完成，处置未执行）** | 12 项资产（9 个私钥文件、`_secrets.json`、`_recovery.json`、`chain.pem`）元数据/ACL/依赖清单完成；未读取/哈希/导出/删除/轮换私钥；活跃 `pki\leaf.key.pem` + 8 个 CA 私钥仍位于宽 Modify ACL 明文路径，备份副本全盘核查 NOT_TESTED |
| 生产信任链 | **C（设计/失败关闭代码 PASS，真实资源 NOT_CONFIGURED）** | 生产 `production_trust_policy.json` 为 `NOT_CONFIGURED`；CI production 模式直接拒绝（返回 3，不回退测试证书）；HSM/KMS、生产签名、远程 WORM 服务、生产 Ed25519 信任根均 `NOT_CONFIGURED`；仅完成准入评估/设计 |
| 外部独立审查 | **BLOCKED / NOT_SIGNED** | 009 已整理 DSH/第三方审查包、005–008 提交与 diff、证据索引和签署模板；无真实审查机构/审查人签字，保持 BLOCKED / NOT_SIGNED |
| ARM64 准入 | **BLOCKED** | 外部审查未签署、生产信任根/WORM/正式签名未接入、无真实 ARM64 设备/真实 Sherpa native/真实语音闭环验证；009 未做 ARM64 测试 |
| 真实设备运行 | **NOT_TESTED** | 未安装 MG4X 车机、未进行 MG4X 8155P 实车测试、未执行任何车辆控制或 ARM64 测试 |

---

## 二、009 关键发现（带证据与状态）

### 1. SSH 入口身份链：凭据/节点/账户已定位，自然人仍 UNKNOWN

- **SSH 服务配置（直接证据，FAIL 治理）**：`sshd.exe` PID 5892（LocalSystem，父 `services.exe` 1480，启动 2026-12-23 15:36:55.562），监听 `0.0.0.0:22` 与 `:::22`，**并非仅 Tailscale 接口**。`sshd_config` 非注释项包括 `AuthorizedKeysFile .ssh/authorized_keys`、`Match Group administrators` → `AuthorizedKeysFile __PROGRAMDATA__/ssh/administrators_authorized_keys`；未显式关闭 `PasswordAuthentication`（失败日志显示密码认证可达）。
- **ACL（直接证据）**：`sshd_config` 继承 `Authenticated Users:(Modify)`、`Users:(ReadAndExecute)`、`Administrators/SYSTEM:FullControl`；现场 `MG4-APK-Injector` 下 `proxy_server.py`、`store_rules.json`、`apk`、`certs\keys`、`pki` 等均继承 `YI\CodexSandboxUsers:(Modify,Synchronize)` 与未知 SID `S-1-5-21-1747393165-3851474344-2974873486-1957477849:(Modify,Synchronize)`。Owner 为 `BUILTIN\Administrators`，继承未禁用；**Owner 不能推断实际写入者**。
- **公钥（直接证据）**：`C:\Users\29436\.ssh\authorized_keys` 93B，单行 ED25519 公钥，指纹 `SHA256:Hv0wWzUaDOt83TMxDKSUhC3Y1P3oRhvXclDlQYcM6Fo`，comment `muse-yi-pc`；`C:\ProgramData\ssh\administrators_authorized_keys` 同样 93B、创建时间早于用户文件约 17ms，但当前非提升 token 读取内容/ACL 被拒绝 → 内容与指纹 **BLOCKED/UNKNOWN**，不能确认共享同一公钥。
- **登录统计（直接日志，35+60 增量合并）**：OpenSSH Operational 共 1,189 条事件（窗口 2026-12-25 19:34:08.229–2026-12-26 00:56:06.499，中间 00:47:54–00:54:30 未采集到事件）；**411 次 Accepted publickey 全部 user `29436`、source `100.101.178.3`、同一指纹 `SHA256:Hv0w...M6Fo`**；另有 18 次 `Failed password`（均 user 29436）、12 次 `Invalid user`（yi 9、admin 3），全部来自 `100.101.178.3`，时间 20:09:57.976–00:02:32.558。00:54:30–00:56:06 增量仍有 8 次 Accepted，**采集结束后活动仍在继续**。
- **Tailscale（直接证据）**：本机 `yi`（`yi.tail47fee9.ts.net`，`100.69.50.55`，UserID `8244728323740408`）；peer `muse`（PeerID `n8EVyrgRsJ11CNTRL`，`muse.tail47fee9.ts.net`，`100.101.178.3`）同属 UserID `8244728323740408`，控制面显示账户 `tinayi294361@gmail.com`、显示名 `天逸`；`Created 2026-12-20T17:34:46.856Z`（本地 2026-12-21 01:34:46.856 +08，仅晚于 authorized_keys 创建约 2m51s），Online=true，tags=null，ShareeNode=null。**这证明 muse 与本机同属一个 Tailscale 账户，但不能证明自然人身份或自动化主体；控制台登录审计不可得 → UNKNOWN。**
- **与文件修改的关联**：
  - **v406（A 命令 + B SSH 关联）**：00:17:27.516 读 rules；00:17:33.488 SSH Accepted；00:17:34.723–34.852 Windows PowerShell Classic 命令正文执行 `Copy-Item` 备份 + 替换 v405→v406 + `Set-Content store_rules.json`；备份创建 00:17:34.829。
  - **v407（仅 B 时间关联，写入者 UNKNOWN）**：备份创建 00:26:25.230；00:26:51.035 SSH Accepted；proxy.log 00:26:52 加载 v407；00:27:00.435 PowerShell 读取 `proxy.log -Tail 6`；**未捕获 v407 改写命令正文**。
  - **v408（A 命令 + B SSH 关联）**：00:33:08.135–08.258 PowerShell 命令正文 `Copy-Item` + Replace v407→v408 + `Set-Content`；rules mtime 00:33:08.840；00:33:15 proxy.log 重启加载 v408。
  - **v409（A 命令/重启 + B SSH 关联）**：00:41:06/00:41:34 PowerShell 命令正文 `curl.exe` 从 `muse.ai/files/...` 下载 v409 APK；00:43:47.364 APK mtime；00:44:08.715–14.016 执行 `switch409.ps1`（备份 rules、替换 v408→v409、`schtasks /End /Run MG4APKProxy`、tail log）；00:44:10.956 python PID 43988 创建（父 `svchost.exe` PID 1556 Schedule，owner `YI\29436`）；00:44:11 proxy.log 加载 v409。
  - 00:39–00:47 还出现 `muselink`/`ml-rotate/uia/open/verify` 与临时计划任务 `MuseLinkRotate`/`MLInspect`/`MLRotate`/`MLOpen`/`MLVerify`（后删除），表明 muse 侧自动化活跃，非注入器脚本但执行主体不可直接归因。
- **SSH 长期会话**：当前 51 个 sshd 后代进程，含多组 `cmd→powershell` 自 2026-12-23 16:21–20:38 存活；命令行/owner 因权限显示为空，不能据此归因具体操作者；无 `handle.exe`，`openfiles` 未启用/拒绝 → 文件句柄归属 **UNKNOWN**。
- **P0 结论**：SSH 入口凭据、节点、Windows 账户和登录来源有直接证据；**muse 背后的自然人/自动化、`administrators_authorized_keys` 内容、v407 写入者、每次 SSH 会话与具体命令的因果链仍 UNKNOWN**。详见 B/C 报告与 `evidence/analysis/openssh_combined_summary_009.json`、`identity_matrix_009.json`。

### 2. 历史 RC2 两次 serve：完整下载已证实，安装/运行未证实（P0）

- 只读快照 `48_proxy_log_snapshot_0055.log`（3,406 行，365,938B，SHA-256 `CAC9...C7146`；首行 2026-12-21 21:02:30，末行 00:51:55）：
  - L2744 `19:56:09` 代理启动；L2746 加载 `apk\mg4x-copilot-2.0.0-rc2.apk`；
  - L2752 `19:56:41` GET 目标 URL，UA `okhttp/3.14.9` → L2753 规则命中 RC2（59,257,992B）→ L2754–2755 投递 1/1 bytes 完成（Range 0-0）；
  - L2756 同 URL UA `OkDownload/1.0.7` → L2757 规则命中 RC2 → L2768 `19:56:43` 投递完成 59,257,992 bytes（Range 0-59257991）。
- 现场 RC2 文件 `mg4x-copilot-2.0.0-rc2.apk`：59,257,992B，mtime 2026-12-25 19:55:29.906，SHA-256 `1350531220597183f3e01d543f3592e17878edf4e99383294bf95f5ab70e9565`，与 007/008 记录及 manifest `RC2-QUARANTINED` 对应。
- **判定**：完整下载 **PASS（直接日志）**；请求命中 **PASS（2 次）**；APK 身份 **PASS（大小+SHA+manifest 对应；proxy 日志本身不计算 SHA）**；当时授权验证 **FAIL（不存在）**；主体审计 **FAIL（仅明文 proxy.log，无客户端 IP/PID/授权主体）**；实际安装 **UNKNOWN**；实际运行 **UNKNOWN（RC2 未运行/不测试）**；执行主体 **UNKNOWN**。
- **RC3**：L2771 `20:05:25` 加载 `mg4x-copilot-2.0.0-rc3.apk`，加载后至下次切换前 **0 次 serve 命中**。
- **全日志面**：serve 规则命中 294 次、投递完成 269 次（135 次 1 字节 Range 探测 + 134 次完整 Download），涉及 85 个唯一本地 APK；全部由无授权验证的旧注入器提供。日志起点之前的投递与其他未授权 APK 投递路径 **UNKNOWN**。
- 009 未请求现场 serve、未再次投递/运行/复制 RC2 或 RC3。详见 D 报告与 `evidence/analysis/proxy_serve_events_009.json`。

### 3. Windows 现场权限/变更能力：宽 ACL、未知 SID、无 OS 审计（P0/P1）

- 现场状态（快照 `20261226_005237`，58 文件）：`proxy_server.py` 未变，29,187B，mtime 2026-12-21 21:37:48.333，SHA-256 `4C73B0A0D54FAF5DEF65C780E14E98269C83B2BD69539CF49EA16C09A91189D3`；静态扫描仅见 `ctx.check_hostname=False`/`ssl.CERT_NONE`（264–265）与 hashlib，无 release/authorization/audit/governance 关键字；`Rules` 仅启动时加载一次，serve 每次按路径打开 APK、无每请求 SHA/授权校验。
- 当前规则 v409（1,056B，mtime 00:44:08.840，SHA `93CF3F108788F0D4F99F3ED2053CB80A87A53FAE6F01B36FCB330E563B3E4D24`）指向 `MG4X-AmapCar-0.6.3-v409-cluster.apk`（71,486,888B，mtime 00:43:47.364，SHA `3B68D6A73790982C3C2BD16C166A9946648DDB4BAEDD1FBBE4BEB87E70132B3A`）；00:45:02 与 00:51:55 客户端两次完整下载 v409。现场无 `release_manifest.json`，旧代理对 serve 无授权验证/审计主体，因此宽 ACL 主体可直接改写当前 APK 并被下一次请求投递。
- 权限矩阵要点：`29436`、`Administrators`、`SYSTEM` 对现场目录/关键文件 FullControl；`CodexSandboxUsers`（成员 `CodexSandboxOffline`/`Online`）与未知 SID 对目录/关键文件 `Modify,Synchronize`；`C:\ProgramData\ssh\sshd_config` 继承 `Authenticated Users:(Modify)`；`MG4APKProxy` 任务文件显式 `29436:(Read)`、Administrators/SYSTEM 高权限；`29436` 通过 `switch409.ps1` 执行 `schtasks /End /Run` 的时间关联已观测（B），其非提升 ACL 显示仅 Read 与任务实际控制机制之间的差异为 UNKNOWN，Task Scheduler 非管理员 RPC 能力 NOT_TESTED。
- 未知 SID 无法解析（Translate/LocalUser/LocalGroup/WmiUser/WmiGroup 无匹配；域前缀与机器 SID 不同）→ 身份 **UNKNOWN**；未删除、未禁用、未改 ACL。
- 无 OS 级写入者审计：Security 4663/4624 无相应事件，Task Scheduler Operational 未启用（RecordCount 0），经典 PowerShell 日志不含 PID/Session ID，无 handle.exe/文件句柄归因 → 除直接命令正文对应的账户 29436 外，每次改写的 OS 进程主体/自然人 **UNKNOWN**。详见 E 报告与 `evidence/analysis/acl_permission_matrix_009.json`。

### 4. 密钥资产：12 项清单完成、零私钥内容读取/哈希

- `certs\keys`：8 个 `EM_*__aaa.key.pem`（各 306B，mtime 2026-11-10 08:05:20）、`_secrets.json` 1,307B、`_recovery.json` 5,682B；`pki\leaf.key.pem` 1,708B（活跃 TLS 私钥，`proxy_server.py:35 KEY_PATH`），`pki\chain.pem` 5,143B（链文件）。共 12 项（KEY-009-001..012）。
- **内容零接触**：未读取、未导出、未复制、未删除、未替换、未轮换；对私钥文件未计算 SHA-256（`NOT_COMPUTED_POLICY`）；未做 openssl 私钥内容检查；未修改 TLS 配置。
- 风险：`pki\leaf.key.pem` 为 **P0**（活跃服务私钥明文 + 宽 Modify ACL 含 CodexSandboxUsers/未知 SID）；8 个 CA 私钥 + 2 个 JSON 为 **P1（次级 P2）**（用途/责任主体/生命周期未确认、宽 ACL）；`chain.pem` 为 **P2**。仓库引用扫描只发现 `proxy_server.py` 的 `KEY_PATH/CHAIN_PATH`，无 `_secrets/_recovery/CA key` 引用；CI 无引用；备份文件名非递归搜索无命中，全盘/注册表/云备份 **NOT_TESTED**。详见 F 报告与 `evidence/analysis/secret_asset_inventory_009.json`。

### 5. 隔离测试：12/12 SIMULATED PASS，不等于现场 PASS

- 工具：`feature/rc1-remediation-009` 新增 `release-pipeline/tests/change_control_validation_009.py`（commit `8bf1158940279ab49d2ab1c9afd22c3c95bbeeae`），在独立目录 `RC1_REMEDIATION_009/isolated_change_control_20261226/` 运行。
- 环境边界：Linux VM；合成身份 registry（`fp_alice`/`fp_bob`/`fp_shared`/`fp_unknown`）；临时 Ed25519 授权测试钥匙（非 SSH/非生产）；`sudo -n -u nobody`；mock 服务 + `InMemoryWormAnchor`；未接触真实现场/SSH/Tailscale/Windows。
- 结果：**12 PASS / 0 FAIL / 0 UNKNOWN（全部 SIMULATED）**，覆盖账户权限差异、不同公钥审计主体、共享公钥拒绝、未授权改文件/重启/覆盖配置拒绝、合法变更审计关联、缺审计阻断发布、整体回放被远程锚检出、旧授权不适用于新 APK、ACL 扩大检测、UNKNOWN 主体拒绝发布。详见 G 报告与 `validation_report_009.json`。

### 6. 生产信任链准入：真实资源全部 NOT_CONFIGURED

- HSM/KMS：无真实服务、凭证、管理权限、密钥创建/签名权限、导出限制、审计、撤销、备份恢复；`production_trust_policy.json` 为 `NOT_CONFIGURED`，`remote_audit_anchor.json` `enabled=false/status=NOT_CONFIGURED`；仅完成责任矩阵、生命周期、DEV/PROD 隔离、fail-closed 设计与准入评估，**NOT_CONFIGURED / DESIGN_ONLY**。
- WORM：无真实远端服务；现有代码/隔离测试证明本地哈希链+head、远程锚不一致 fail-closed 的设计；009 检查 09 仅在 InMemoryWormAnchor 模拟通过；`apply_rule_switch` 远端发布失败不回滚为 P2 代码残余；真实 WORM 保留/删除保护/权限/保留期均未配置。
- CI：现有代码顺序为 build → pre-align → ZIP realign → post-align+content consistency → sign → apksigner verify → post-sign 16KB → signed SHA-256 → Ed25519 授权；production 模式缺 HSM/KMS 连接器直接返回 3，拒绝回退测试证书；test 模式临时自签证书与 DEV 策略为 SIMULATED，不是生产签名。详见 H 报告与 `logs/` 证据。

### 7. 工程代码审查：未改生产代码，残余问题入 J

- 43/43 现有治理测试 PASS（`logs/04_existing_governance_tests_009.log`）；009 隔离验证 12/12 PASS。
- 只读探针（`tools/probe_runtime_policy_009.py`，隔离复制运行）确认 3 项残余：
  1. `Rules.__init__` 丢弃 `trust_policy.validate_anchor` 分类结果；`production_policy` 被拒（fail-closed），但 `DEV` 策略返回 `production_configured=false` 仍被运行时接受（P1 配置绕过面）。
  2. `validate_rules_authorized` 只校验 patch 结构，未将 rules/patch 哈希纳入签名 payload；隔离探针把 patch 篡改后仍 ACCEPTED（P1 治理残余；不能直接换 APK 文件，serve 仍受 manifest 路径与每次 SHA 约束）。
  3. `apply_rule_switch` 在 `publish_local_head` 失败前已写新 rules + 追加本地 audit；探针触发 `rule switch remote audit anchor publish failed` 后 rules SHA 已变、audit 1→2，未回滚（P2 不一致态）。
- 另有文档/策略口径（`SERVABLE_STATES` 含 CANDIDATE 与 APPROVED-only 文案不一致；trust README 仍称无 policy 回退 005 legacy）、`OpenAiCompatClient` 缺响应 request id 回退本地 requestId 等 P2 项，列入 J；009 未做代码修复以避免无依据扩大范围。

---

## 三、A–K 交付索引

| 项 | 文件 | 状态 |
|---|---|---|
| A | `00_FINAL_REPORT_009.md`、`01_Baseline_and_Protection_Record_009.md` | PASS（文档/基线） |
| B | `02_SSH_Identity_Attribution_009.md` | PASS（直接证据部分）/ UNKNOWN（自然人/自动化） |
| C | `03_Muse_SSH_PublicKey_Session_Evidence_Matrix_009.md` | PASS（矩阵建立） |
| D | `04_RC2_Full_Download_Delivery_Chain_009.md` | PASS（完整下载证实）/ UNKNOWN（安装/运行/主体） |
| E | `05_Windows_ACL_Unknown_SID_Change_Capability_009.md` | FAIL（现场治理）/ PASS（矩阵） |
| F | `06_TLS_Private_Key_Asset_Inventory_009.md` | PASS（清单）/ FAIL（宽 ACL 风险开放） |
| G | `07_SSH_Change_Control_Isolation_Test_009.md` | PASS（12/12，SIMULATED；现场 NOT_TESTED） |
| H | `08_HSM_KMS_WORM_CI_Admission_Assessment_009.md` | NOT_CONFIGURED / DESIGN_ONLY（真实资源）/ PASS（失败关闭代码） |
| I | `09_Independent_Review_Materials_and_Signature_Template_009.md` | BLOCKED / NOT_SIGNED |
| J | `10_Issues_Priorities_Responsibility_009.md` | P0/P1/P2/P3 开放 |
| K | `11_Evidence_Package_SHA256_Git_State_009.md`、`SHA256SUMS_009.txt`、最终证据 zip | PASS（证据包已封存） |

---

## 四、阶段停止声明

- 009 已完成 A–K 交付，**未执行**：修改 Windows 现场目录/脚本/规则/ACL/SSH 配置/计划任务/服务/进程；终止或重启现场进程；读取/导出/复制/删除/替换/轮换私钥；配置生产签名密钥或接入生产 HSM/KMS；生产 WORM 写入；发布 APK、生成 RC4、测试 RC2/RC3；ARM64 测试、MG4X 8155P 实车测试、车辆控制。
- Windows 侧所有采集只写入新目录 `C:\Users\29436\MG4X-009-ReadOnlyEvidence\snapshot_20261226_005237`（58 文件，zip SHA-256 `D06D4879744DCDFA3CED5A217D3F73F1A7DE364C286801BCA8E040CFE382B49B`），未覆盖 008 快照。
- **完成本阶段后立即停止，不自动启动 010，不申请 RC4，不申请 ARM64 测试，不进入 MG4X 8155P 实车测试；等待用户明确授权。**