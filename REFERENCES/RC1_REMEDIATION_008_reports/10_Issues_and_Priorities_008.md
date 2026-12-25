# J. P0/P1/P2/P3 问题清单与责任归因证据

- 状态时间：2026-12-26（UTC+8）
- 状态用语严格使用：**PASS / FAIL / BLOCKED / NOT_TESTED / SIMULATED / UNKNOWN**（括号内可补充说明；不把 UNKNOWN 写成 PASS，不把设计写成部署，不把隔离测试写成现场验证）。
- 当前总结：总评 **C**；不申请 RC4；ARM64 **BLOCKED**；8155P 实车 **NOT_TESTED**；008 到此停止。

## 0. 用户重点问题结论速览

| 优先级 | 验收问题 | 结论状态 | 摘要与证据 |
|---|---|---|---|
| P0 | 现场持续变更的真正来源是否确定 | **PASS（SSH 渠道/任务父链/v406 命令）/ UNKNOWN（`muse` 后操作者、v403–v405/v407 命令正文）** | 变化来自 Tailscale peer `muse`（100.101.178.3）以 29436 登录的 SSH 会话执行规则改写/重启；本地无常驻更新器；证据 `02`/`03`、`26_openssh_events.json`、`21_winps_field_commands.json` |
| P0 | 历史 RC2 投递链是否可以追溯 | **PASS（投递事实/字节/哈希/日志行）/ FAIL（授权验证、完整审计）/ UNKNOWN（下载端执行主体与第二次完整下载）** | 2026-12-25 19:56:41 两次 serve 命中：1B Range 探测 + 59,257,992B 完整传输；旧版无授权校验；证据 `04`、`27_proxy_log_snapshot_0029.log` |
| P0 | 现场旧注入器是否仍存在未授权投递风险 | **FAIL** | `proxy_server.py` 仍为旧版 `4c73b0a0...89d3`（29,187 B），治理未部署；宽 ACL、SSH 可写、无授权字段仍存在；证据 `01_field_top_metadata.json`、`34_proxy_server_field_snapshot.py`、`05` |
| P0 | 外部审查是否获得真实签署 | **BLOCKED（NOT_SIGNED）** | 仅完成材料与空模板；无真实审查机构/个人/日期/结论/签名；证据 `09` |
| P1 | 明文密钥资产是否完成清单和权限审计 | **PASS（元数据/ACL 清单）/ FAIL（风险未处置）/ NOT_TESTED（未读内容、未轮换、未验证有效性）** | K-01–K-12 清单完整；8×`.key.pem` + `_secrets.json` + `_recovery.json` + `pki\leaf.key.pem`；证据 `05`、`29_certs_metadata.txt`、`30_acl_evidence.json` |
| P1 | 宽 ACL 和无授权脚本是否找到责任主体 | **PASS（ACL/脚本主体清单）/ UNKNOWN（未知 SID 归属、实际使用人）/ FAIL（未治理）** | 继承 `CodexSandboxUsers:(M)`（Offline/Online）与未知 SID `...1957477849:(M)`；`29436`/Administrators/SYSTEM FullControl；17 个顶层脚本；证据 `03`/`05` |
| P1 | HSM/KMS 是否具备实际接入条件 | **FAIL（NOT_CONFIGURED）** | 仅有设计；无真实 HSM/KMS、无生产信任根/生产签名密钥、责任主体未指定；证据 `07` |
| P1 | 远程 WORM 是否具备实际接入条件 | **FAIL（NOT_CONFIGURED）** | 仅设计 + 隔离 mock 锚；无真实 WORM 服务/凭据/留存策略；证据 `08`、`06` |
| P1 | CI 是否具有完整生产发布阻断方案 | **PASS（设计）/ PASS（代码 fail-closed + 治理回归 43/43）/ SIMULATED（隔离 mock 门）/ FAIL（真实生产串联 NOT_CONFIGURED）** | 007 生产模式因未配置退出 3；008 设计 12 阶段阻断与负例；未上线生产 HSM/WORM；证据 `08` |

---

## 1. P0 问题（阻断发布/测试）

### 008-P0-01 现场旧注入器未治理，未授权投递风险仍存在

- **优先级/状态**：P0 / **FAIL**（开放）
- **事实**：现场 `proxy_server.py`（`C:\Users\29436\MG4-APK-Injector\proxy_server.py`）大小 29,187 B，mtime `2026-12-21 21:37:48.333`，SHA-256 `4c73b0a0d54faf5def65c780e14e98269c83b2bd69539cf49ea16c09a91189d3`；`store_rules.json` SHA-256 `047e77...0b50`（指向 AmapCar v407，非 RC2）；无 release authorization/trust policy/remote anchor/审计检查；旧版源码第 265 行还含 `ctx.verify_mode = ssl.CERT_NONE`。
- **责任归因证据**：
  - 运行账号/父链：`python.exe` PID 9916 → `svchost.exe` 1556（Schedule）→ `services.exe` 1480 → `wininit.exe` 1988；任务 `\MG4APKProxy` LastRun `00:26:52`，LastTaskResult `267009`（`07_proxy_parent_chains.json`、`10_task_MG4APKProxy.xml`）。
  - 文件 Owner `BUILTIN\Administrators`，`YI\29436` FullControl（可执行部署/替换但 008 未执行）；继承 `CodexSandboxUsers` 与未知 SID Modify（`30_acl_evidence.json`）。
  - 旧版从未被 005–008 的治理实现替换；现场 00:27 快照仍如此（`01_field_top_metadata.json`）。
- **证据/影响**：`03`、`05`、`34_proxy_server_field_snapshot.py`；未授权主体可改写规则/APK 并通过该旧版投递；历史已实际投递 RC2（008-P0-02/03）。
- **关闭条件（供下一阶段授权参考）**：在只读归因与隔离验证完成后，由授权变更单执行现场访问收紧、ACL 收敛与治理版注入器部署/验证；在此之前不得发布。

### 008-P0-02 现场持续变更归因：入口已定位，但未施加变更控制

- **优先级/状态**：P0 / **PASS（SSH 渠道/任务父链/v406 直接命令）**；**UNKNOWN（remote operator、v403–v405/v407 命令正文）**；**FAIL（控制未实施）**
- **事实**：
  - OpenSSH/Operational（19:34:08–00:28:57）982 条事件、324 次 `Accepted publickey for 29436 from 100.101.178.3`，全部来自该 IP，ED25519 `SHA256:Hv0wWzUaDOt83TMxDKSUhC3Y1P3oRhvXclDlQYcM6Fo`；00:15–00:30 有 88 次；Tailscale peer `muse` = 100.101.178.3（`yi` = 100.69.50.55）。
  - 00:17:33.489–00:17:35.229 SSH 会话内，经典 PowerShell 600 日志在 00:17:34.723 记录直接改写 `store_rules.json`（v405→v406）及 `Copy-Item` 备份，备份创建时间 00:17:34 对齐。
  - 00:26:28.300–00:26:32.572 SSH 会话覆盖 `store_rules.json` mtime 00:26:31.480（v407）；00:26:51.036–00:26:52.576 SSH 会话覆盖 PID 9916 创建 00:26:52.217 与任务 LastRun；任务 Trigger 是 2027-12-25 未来时间，排除定时触发。
  - 未发现 MG4 相关 Windows 服务、启动项、Run 键、WMI 自定义订阅或其他计划任务；确认不是本地常驻自动更新器。
- **责任归因证据**：`26_openssh_events.json`、`21_winps_field_commands.json`、`10_task_MG4APKProxy.xml`、`07_proxy_parent_chains.json`、`24_process_sampling_18s.json`、`31_startup_autoruns.json`、`32_services_matching.json`、`33_wmi_subscriptions.json`。
- **UNKNOWN/证据缺口**：TaskScheduler/Operational 未启用；Security 4688 无事件；PowerShell Operational 4103/4104 现场匹配 0；经典 PowerShell 日志只覆盖约 00:17 后；因此 `muse` 上具体人/脚本/自动化应用、v407 命令正文、v403–v405 命令正文不可证；00:28:58 采样的 `sshd→...→codex.exe` 仅作环境观察，不归因。
- **影响**：在未收紧 SSH/Tailscale 访问与现场修改权限前，现场仍可被外部会话再次覆盖；仅替换现场文件会被重新改写。

### 008-P0-03 历史 RC2 投递链复核：无授权验证与主体审计，风险未关闭

- **优先级/状态**：P0 / **PASS（投递事实/哈希/日志证据）**；**FAIL（授权验证/审计）**；**UNKNOWN（具体执行主体/第二次完整下载）**
- **事实**：RC2 APK `mg4x-copilot-2.0.0-rc2.apk` 59,257,992 B，ctime `2026-12-25 19:55:19`，mtime `19:55:29`，SHA-256 `1350531220597183f3e01d543f3592e17878edf4e99383294bf95f5ab70e9565`。`proxy.log` 2744–2768 行：19:56:09 启动指向 RC2；19:56:39–40 patch app detail；19:56:41 收到 2 次 APK GET 并产生 **2 次 serve 规则命中**：19:56:41.018 Range 0-0 返回 1 B HTTP 206；19:56:41.021 Range 0-59257991 完整 59,257,992 B HTTP 206，19:56:43 完成。UA 为 `okhttp/3.14.9`（探测）与 `OkDownload/1.0.7`（完整）。日志无日期/时区/IP/PID；日期由 APK ctime 19:55:19 与备份 ctime 19:55:47 交叉推断为 2026-12-25。
- **授权/审计 FAIL**：现场旧版 `proxy_server.py` 静态无授权验证/决策审计；规则无 `candidate_id`/`apk_sha256`/`authorization_path`；仅纯文本 `proxy.log`，无客户端 IP、操作者、授权 ID、拒绝/放行决策或哈希链。`19:56:03–19:56:14` 有来自 100.101.178.3 的 SSH 会话与代理启动对齐，推断用于规则/重启，但命令正文未保留。
- **UNKNOWN**：下载端设备/人、19:56:09 精确 PID、日志创建/轮转前是否有其他 RC2 投递、SSH 客户端背后操作者。“两次投递”若指两次 serve 命中则已证实；若指两次完整下载则保留日志仅证实 1 次完整 + 1 次探测。
- **责任归因证据**：`04`、`27_proxy_log_snapshot_0029.log`、`03_apk_dir.json`、`04_rules_timeline.json`、`26_openssh_events.json`、`34_proxy_server_field_snapshot.py`。
- **控制**：RC2 保持 `QUARANTINED`；008 未再投递/运行/复制；禁止恢复投递。

### 008-P0-04 外部独立审查无真实签署

- **优先级/状态**：P0 / **BLOCKED（NOT_SIGNED）**
- **事实**：008 整理 11 类审查材料与签署模板（`09`），但无真实审查机构/个人、身份、日期、范围确认、发现、最终意见与签署；没有真实第三方参与。
- **责任归因/说明**：008 授权范围是“独立审查材料准备”；外部审查主体及委托关系尚未落实；不能由 Agent/内部人员代签或把 AI 复核当第三方。
- **关闭条件**：委托 DSH 或独立第三方，在只读证据包基础上独立审查并提交可验证签署（身份/日期/范围/证据包 SHA-256/发现/意见）；在此之前外部审查维持 `BLOCKED / NOT_SIGNED`。

---

## 2. P1 问题（发布前必须完成）

### 008-P1-01 明文 CA 私钥与恢复材料暴露（8 `.key.pem` + `_secrets.json` + `_recovery.json`）

- **状态**：**FAIL**（未治理）；资产审计 **PASS（仅元数据/ACL）**；内容/有效性 **NOT_TESTED**
- **证据**：`05`、`29_certs_metadata.txt`、`30_acl_evidence.json`
- **事实**：`certs\keys` 有 K-01–K-08 八个 306 B `.key.pem`（`EM_DV/EV/OV_*_G3B/G3C`），mtime `2026-11-10 08:05:20`、ctime `2026-12-21 20:55:22`；`_secrets.json` 1,307 B、`_recovery.json` 5,682 B；`certs\recover_keys.py`/`sign_leaf.py` 脚本注释声明这些为 eMudhra 弱密钥中间 CA 还原物与签叶材料；`_recovery.json` 据注释含 SPKI 的 `d` 值。未读内容、未算哈希、未导出/删除/轮换。
- **权限**：继承 `CodexSandboxUsers:(M)` 与未知 SID `(M)`；Owner Administrators；继承未禁用。任何 Sandbox 账户/进程可能读取或替换；历史是否被读 `UNKNOWN`。
- **责任主体**：现场目录/文件 Owner `BUILTIN\Administrators`；可写主体还包括 `29436`（F）、SYSTEM（F）、Sandbox 组（M）、未知 SID（M）；实际利用者无日志证据 `UNKNOWN`。

### 008-P1-02 活跃 TLS 叶子私钥 `pki\leaf.key.pem` 同样明文且宽 ACL（新发现）

- **状态**：**FAIL**
- **证据**：`proxy_server.py` 第 34–35 行引用 `pki/chain.pem`、`pki/leaf.key.pem`；`29_certs_metadata.txt`、`30_acl_evidence.json`、`05`。
- **事实**：`pki\leaf.key.pem` 1,708 B、mtime `2026-11-10 08:05:20`；`pki\chain.pem` 5,143 B；`pki` 目录/文件继承同一宽 ACL（含 Sandbox/未知 SID Modify）。它是当前 `https://192.168.137.1:443` 服务实际使用的 TLS 私钥，属于 008 新发现的关键暴露面（未读取内容/未哈希）。
- **影响**：可被未授权读取或替换，破坏注入器 TLS 身份或实施中间人；应与 K-01–K-10 一并由密钥管理员处置。

### 008-P1-03 现场宽 ACL 与未知 SID / Sandbox 组未收敛

- **状态**：**FAIL**；未知 SID 归属 **UNKNOWN**
- **证据**：`03` §4、`05` §1、`30_acl_evidence.json`
- **事实**：`YI\CodexSandboxUsers`（SID `...-1002`，成员 `CodexSandboxOffline`、`CodexSandboxOnline`）和无法解析的 SID `S-1-5-21-1747393165-3851474344-2974873486-1957477849` 对现场目录、脚本、规则、`certs\keys`、`pki` 均有继承 `Modify, Synchronize`；`AreAccessRulesProtected=False`。未知 SID 实际名称/来源未解析；`CodexSandboxOffline/Online` 是否实际读写过现场文件无审计证据 `UNKNOWN`。
- **责任主体**：ACL 由目录继承；文件 Owner Administrators；可修改主体如上。008 未改 ACL。

### 008-P1-04 现场审计遥测不足，无法支撑完整变更主体归因

- **状态**：**FAIL**（审计缺口）；导致多条结论 **UNKNOWN**
- **证据**：`19_logs_available.json`、`20_powershell_events.json`、`21_winps_field_commands.json`、`27_proxy_log_snapshot_0029.log`、`06` 检查 6b。
- **事实**：TaskScheduler Operational 未启用；Security 4688 无事件；PowerShell Operational 4103/4104 现场无匹配；经典 PowerShell 日志只覆盖 00:17 之后且仅 43 条去重命令；`proxy.log` 无日期/时区/客户端 IP/PID；无文件访问 4663/4656 审计。
- **影响**：v403–v405/v407 命令正文、muse 后操作者、RC2 下载端与 19:56 PID、未授权直写 OS writer（隔离验证 6b）均 **UNKNOWN**；现场变更无法按人/进程追责到 OS 语义。

### 008-P1-05 无授权改写/重启脚本与任务配置仍存在

- **状态**：**FAIL**
- **证据**：`01_field_top_metadata.json`、`10_task_MG4APKProxy.xml`、`03` §5
- **事实**：现场顶层 17 个 `.py/.ps1` 脚本，含 `restart_proxy.ps1`（结束进程+重启）、`start_proxy_task.ps1`（配置/启动任务）、`update_rules.py`、多个 `switch_*.py/.ps1`、`dl-v21*.ps1`、`setup.ps1`；无脚本签名/白名单/发布授权强制；任务 `MG4APKProxy` 以 `29436` Identity `InteractiveToken` 运行，未来单次 trigger 2027-12-25。脚本当前没有被注册为自动运行，但可被任意拥有写权限的 SSH 会话直接调用。
- **责任归因**：脚本 Owner/ACL 同宽继承；历史改写执行通道已证实为 100.101.178.3 SSH 会话中的用户 29436 PowerShell；具体每次调用哪个脚本未全量留痕 `UNKNOWN`。

### 008-P1-06 生产信任根（HSM/KMS）未建立

- **状态**：**FAIL（NOT_CONFIGURED）**；设计 **PASS（DESIGN_ONLY）**
- **证据**：`07_Production_Trust_Root_HSM_KMS_Plan_008.md`
- **事实**：无真实 HSM/KMS、无生产 Release Authorization Ed25519 密钥/公钥指纹、无生产签名证书；`production_trust_policy.json` 仍 `trust_root_status=NOT_CONFIGURED`；责任主体（Release Authority、HSM/KMS 管理员等）未指定。24h 上限与 fail-closed 代码测试通过（43/43）不等于生产信任根完成。

### 008-P1-07 远程 WORM 与 CI 生产发布阻断未接入真实服务

- **状态**：**FAIL（NOT_CONFIGURED）**；设计 **PASS（DESIGN_ONLY）**；隔离 mock **SIMULATED（PASS）**
- **证据**：`08`、`06`、`logs/31_governance_007_regression.log`
- **事实**：`remote_audit_anchor` 仍 disabled/NOT_CONFIGURED；无真实 WORM 端点/凭据/留存策略/权限；007 CI 生产模式在没有生产 trust policy/remote anchor 时退出 3（正确的 fail-closed），尚无生产 HSM 签名 + 16KB + apksigner + SHA-256 + 授权验证 + WORM 的端到端通过记录。隔离 mock 锚（seq=4，record hash `88c76f51...1566`）仅证明逻辑。

### 008-P1-08 隔离验证 6b：未授权直写的 OS 级主体归因缺失

- **状态**：**UNKNOWN**（隔离验证项 6b）；OS 审计/EDR **NOT_CONFIGURED**
- **证据**：`validation_report_008.json` 检查 6b、`06`、`logs/30_change_control_008.log`
- **事实**：`nobody` 在宽 ACL 副本直写 `proxy_server.py`/`store_rules.json` 后，hash 监控检出 2 个变化，但应用层审计/普通文件系统不保存 writer UID；无法记录具体 OS 主体。需要 OS 审计（Windows 4688/4663/进程/服务审计 + EDR/文件完整性遥测）与受控 ACL；008 未配置。

### 008-P1-09 现场访问通道（Tailscale/SSH）仍在，无变更阻断

- **状态**：**FAIL**；远端具体操作者 **UNKNOWN**
- **证据**：`26_openssh_events.json`、`26` 解析、`02` §3
- **事实**：`muse`（100.101.178.3）在 19:34–00:28 有 324 次公钥登录成功、88 次集中 00:15–00:30；公钥指纹 `SHA256:Hv0wWzUaDOt83TMxDKSUhC3Y1P3oRhvXclDlQYcM6Fo` 授权给 29436。现场未限制该来源，也没有变更冻结开关；解除需明确授权（不得在 008 执行）。SSH 公钥所有者与 `muse` 节点实际控制者需由授权方确认。

---

## 3. P2 问题（审计可追溯性/运维改进）

| ID | 问题 | 状态 | 证据与责任归因 |
|---|---|---|---|
| 008-P2-01 | `proxy.log` 无日期/时区/客户端 IP/PID，且 RC2 两次 serve 命中易被误读为两次完整投递 | **FAIL**（可审计性不足）/ 第二次完整下载 **UNKNOWN** | `27_proxy_log_snapshot_0029.log` 2744–2768；日期靠 APK/备份 ctime 推断；无法确定下载端；责任主体为旧版代理日志设计 |
| 008-P2-02 | 规则备份文件被原地覆盖：`bak-before-amapcar-v404/v405/v407` 的 CreationTime 与 LastWriteTime 不一致，`v407` 备份创建于 00:18:23 而内容 mtime 00:26:25；不能作为不可变切换证据 | **FAIL** | `04_rules_timeline.json`；备份 Copy-Item 覆盖导致；需只读快照/WORM 或内容寻址备份（设计见 H） |
| 008-P2-03 | 备份/规则目录宽 ACL 且无完整性基线；任何人可覆盖备份影响事后取证 | **FAIL** | 同现场 ACL；`04_rules_timeline.json`；需受控 ACL + hash manifest/WORM |
| 008-P2-04 | 旧版 `proxy_server.py` 关闭上游 TLS 校验（`ssl.CERT_NONE`） | **FAIL** | `34_proxy_server_field_snapshot.py` 第 265 行；属于旧版现场风险，不能靠发布治理代码自动修复现场 |
| 008-P2-05 | 隔离验证为 Linux `nobody`/POSIX 权限模拟，非 Windows NTFS/服务/任务验证；Windows 等价测试尚未执行 | **SIMULATED / NOT_TESTED** | `06`、`validation_report_008.json`；不得将隔离 PASS 当作现场验证 |
| 008-P2-06 | 007 残余 P2/P3 未在 008 重测（Sherpa 生命周期、ABI/Keystore 真机、真实 ARM64 等） | **NOT_TESTED** | 008 未改生产代码，43/43 回归仅覆盖治理测试；详见 `RC1_REMEDIATION_007/reports/10_Issues_and_Priorities_007.md` |

---

## 4. P3 问题（低风险/后续清理与文档完善）

| ID | 问题 | 状态 | 说明 |
|---|---|---|---|
| 008-P3-01 | `MG4APKProxy` 使用 `InteractiveToken` 运行且配置一次性未来 trigger（2027-12-25），依赖用户会话且容易被误当作自动更新/复活机制 | **FAIL（低风险配置脆弱性）** | `10_task_MG4APKProxy.xml`；治理设计应改为受控服务/显式启动+审计（下一阶段授权后） |
| 008-P3-02 | 隔离测试私钥 `keys/authorization.private.pem`（mode 0600）保留在隔离工作目录；未入证据 zip，但后续需安全清理/隔离 | **NOT_TESTED（清理未执行）** | 不属生产密钥，不纳入证据包；记录路径防误用 |
| 008-P3-03 | 现场证据缺失文件 `22_winps_commands_0014_0028.json`（排除的无关命令集合）未入最终 zip，仅保留在 Windows 本地 | **PASS（有意排除）/ UNKNOWN（长期保留）** | `01_Baseline` 已记录；如审查需要可另由授权控制提供 |
| 008-P3-04 | 报告/命令日志为事后重建摘要，原始命令 stdout 以快照 JSON/TXT 为准；无法逐字复现所有 PowerShell 管道 | **PASS（证据映射齐全）/ UNKNOWN（未逐字复现）** | `logs/02_windows_field_readonly_investigation_008.log` 明确标记命令类别与对象，原始输出以 snapshot 为准 |

---

## 5. 责任归因矩阵（谁启动/谁修改/谁更新/谁重启/谁能阻止）

| 动作 | 已证实主体/证据 | 确定性 |
|---|---|---|
| 启动代理（00:26:52 PID 9916） | Task Scheduler 服务 `svchost 1556` → `services.exe 1480` → `wininit 1988`；任务 `MG4APKProxy` LastRun 00:26:52；SSH 会话 100.101.178.3（00:26:51.036–00:26:52.576） | 父链已证实；SSH 触发为日志推断 |
| 修改规则（v405→v406，00:17:34） | SSH 会话 100.101.178.3（用户 29436，端口 49290）内 PowerShell 命令正文直接 `Set-Content store_rules.json`；备份 00:17:34 | **已证实** |
| 修改规则（→v407，00:26:31） | SSH 会话 100.101.178.3（端口 51720）覆盖 mtime；v407 命令正文未保留 | **日志推断**；具体命令/客户端主体 UNKNOWN |
| 写入 AmapCar APK v403–v407 | `apk/` 元数据与规则备份时间线；无文件系统对象访问审计；SSH 会话在时间窗内 | 文件/时间线已证实；写入进程为推断；具体调用 UNKNOWN |
| 历史 RC2 投递（19:56:41–43） | 旧版代理日志 2752–2768；SSH 会话 19:56:03–19:56:14 同 IP 时间相邻 | 服务投递已证实；规则切换/重启为日志推断；下载客户端 UNKNOWN |
| 更新/自动恢复 | 未发现本地服务/启动项/Run 键/WMI/其他任务；无独立自动更新器 | 已证实（已检查范围内） |
| 谁有权限阻止修改 | `YI\29436`、`Administrators`、`SYSTEM` 具有 FullControl；`CodexSandboxUsers` 与未知 SID 具有 Modify（不应有）；需授权后收紧 ACL 与 SSH/Tailscale 访问 | ACL 已证实；实际阻断尚未实施（008 禁止） |

---

## 6. 下一阶段（未授权，仅建议）

**REMEDIATION 009 建议（需明确授权，本阶段不启动）**：

1. 授权具名管理员执行现场变更控制：先经变更审批限制/撤销 `muse` 对现场 SSH 公钥及 Tailscale 可达性，再备份 ACL 并重建最小权限，启用 TaskScheduler/PowerShell/Security 审计与 EDR/文件完整性遥测。
2. 密钥管理员受控核对 K-01–K-12（含 `pki\leaf.key.pem`），完成封存/迁移/TLS 证书轮换/处置；任何读取/哈希/轮换单独授权。
3. 生产信任根 provisioning 与远程 WORM 接入，按 G/H 准入清单逐项取证；未真实配置前不得改 `NOT_CONFIGURED`。
4. DSH/第三方独立审查正式委托与签署。
5. 在上述 P0/P1 关闭前，维持 RC1 冻结、RC2/RC3 隔离、不生成 RC4、不发布 APK、不做 ARM64/8155P 测试。

**J 项结论：P0 现场旧注入器风险 **FAIL**、外部审查 **BLOCKED**；现场变更渠道归因 **PASS（SSH 入口/v406 命令/父链）** 但远端操作者 **UNKNOWN**，控制未实施 **FAIL**；P1 密钥/信任根/WORM/CI 生产接入均未闭环；总评 **C**，不可进入下一阶段发布/测试。**