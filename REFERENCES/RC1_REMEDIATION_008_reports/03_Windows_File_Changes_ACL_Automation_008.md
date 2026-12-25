# C. Windows 文件变更、ACL 与自动化任务调查报告

- 调查时间：2026-12-26 00:27–00:33（UTC+8）
- 对象：`C:\Users\29436\MG4-APK-Injector` 及其 `apk/`、`certs/`、`certs/keys/`、`pki/` 子目录
- 事实来源：`01_field_top_metadata.json`、`02_core_hashes.txt`、`03_apk_dir.json`、`04_rules_timeline.json`、`09_task_MG4APKProxy.txt`、`10_task_MG4APKProxy.xml`、`19_logs_available.json`、`21_winps_field_commands.json`、`28_matching_tasks.json`、`29_certs_metadata.txt`、`30_acl_evidence.json`、`31_startup_autoruns.json`、`32_services_matching.json`、`33_wmi_subscriptions.json`、`34_proxy_server_field_snapshot.py`、`27_proxy_log_snapshot_0029.log`（均在 `evidence/windows_readonly/snapshot_20261226_002707/`）。
- 边界：未修改任何现场文件/ACL/任务/服务；未打开密钥文件内容；未执行脚本。

## 1. 核心文件元数据（只读）

| 文件（现场目录） | 大小（bytes） | LastWriteTime（本地） | SHA-256 |
|---|---:|---|---|
| `proxy_server.py`（旧版，未治理） | 29,187 | 2026-12-21 21:37:48.333 | `4c73b0a0d54faf5def65c780e14e98269c83b2bd69539cf49ea16c09a91189d3` |
| `store_rules.json`（v407） | 1,056 | 2026-12-26 00:26:31.480 | `047e77377c90e176be5ddf53b9a14e6b21d3adb0fc6aa3bcd74ae5654ef60b50` |
| `proxy.log`（00:27 快照元数据） | 353,642 | 2026-12-26 00:26:52.475 | `ef33fccc038272038f8d698591e2c3ade7660d6a63ee94e8b9bfa8bb2fc67dd4` |
| `restart_proxy.ps1` | 1,230 | 2026-12-21 21:23:02.387 | `abd71f9517ce081113e149df7f486a055c327dcffae122e95f34447a34fc0c94` |
| `start_proxy_task.ps1` | 987 | 2026-12-21 21:24:51.274 | `152524fd98951aa6d7d300748978a5c7782ac90731a8e73500fb5cdfcf67b090` |
| `update_rules.py` | 1,036 | 2026-12-21 21:22:02.081 | `18b0575f79dec20e6803e1acf82db23b474d8fb21802b35a0a6f8055aa403fd8` |
| `setup.ps1` | 10,022 | 2026-12-21 20:58:12.019 | `907cdd92f043541161cd21048594b2f2347d486efc60aa7ad1105f05cca6833a` |
| `selftest.py` | 18,961 | 2026-11-10 08:05:20.000 | `4247367d26f71dc85e840a6560ccfd48efc0753a84129c45197f6e415edba6b0` |

说明：`proxy.log` 在 00:29 只读复制快照时为 356,460 bytes / 3,314 行（`27_proxy_log_snapshot_0029.log`）；00:27 到 00:29 之间增长约 2.8 KB，表明现场服务仍在产生日志/接受请求，也说明“快照是某一时刻切片”。

现场顶层共有 17 个 `.py/.ps1` 脚本（见 `01_field_top_metadata.json`），除上表外还包括 `dl-v21*.ps1`、`switch_doubao.py`、`switch_inspector.py`、`switch_mdprobe22.ps1`、`switch_weixin*.py`、`switch_yecai.py`、`switch-link32.ps1` 等；它们具备改写规则、切换 APK、重启/配置代理的能力，均未在 008 中执行。

## 2. 现场 APK / 规则 / 备份时间线（2026-12-25 至 2026-12-26，+08:00）

### 2.1 AmapCar 现场 APK（`apk/`，只读元数据）

| 版本 | 大小（bytes） | CreationTime | LastWriteTime | SHA-256 |
|---|---:|---|---|---|
| v403 | 71,474,600 | 2026-12-25 23:26:18 | 2026-12-25 23:35:50 | `974b238938a9ed12d0c25d5105e65b7d6c3763aeafe0bc0dc7aa03a41bf17c49` |
| v404 | 71,474,600 | 2026-12-25 23:48:14 | 2026-12-25 23:49:41 | `d3bcc020764b25b880c9b1738e101220c85b85d12c1f9f489cf379f89018b6b5` |
| v405 | 71,474,600 | 2026-12-25 23:56:05 | 2026-12-25 23:57:17 | `67361ac8cc2e6344d5b8447c255c395aaa2b96513fd3de718f98ae8630fe0f17` |
| v406 | 71,478,696 | 2026-12-26 00:15:51 | 2026-12-26 00:17:14 | `2d77649ce1b22d05cd2746db555c6b98768fa5abbb891c5ba13f6fdd15bf8f90` |
| v407（调查结束时生效） | 71,482,792 | 2026-12-26 00:24:59 | 2026-12-26 00:26:08 | `9433d5b1e00fb123d1b71c098bfa805382f56a77df765b250cac1d3d541d49c6` |

对应 RC1/RC2/RC3 Copilot APK 元数据（驻留于同一 `apk/` 目录，继续隔离，未运行）：
- `mg4x-copilot-2.0.0-rc1.apk`：59,180,960 B，ctime 2026-12-25 19:37:58，mtime 19:44:52，SHA-256 `bf2c7fe9...f1e6`（与冻结 RC1 一致）。
- `mg4x-copilot-2.0.0-rc2.apk`：59,257,992 B，ctime 2026-12-25 19:55:19，mtime 19:55:29，SHA-256 `1350531220597183f3e01d543f3592e17878edf4e99383294bf95f5ab70e9565`（QUARANTINED）。
- `mg4x-copilot-2.0.0-rc3.apk`：59,262,088 B，ctime 2026-12-25 20:04:32，mtime 20:04:40，SHA-256 `054cca8f5f9781179a8b72aa97fc90fcf4d19b0cb4fd920c93685fa4c122d6a6`（QUARANTINED）。

### 2.2 `store_rules.json` 备份时间线（关键条目）

`04_rules_timeline.json` 共 118 条备份/规则记录；与本阶段相关条目：

| 备份文件名 | CreationTime | LastWriteTime | SHA-256 | 备注 |
|---|---|---|---|---|
| `store_rules.json.bak-before-amapcar-v404-20261225` | 2026-12-25 23:38:13 | 2026-12-25 23:49:56 | `7d8b…` | 切换 v404 前备份；LastWriteTime 晚于 CreationTime（文件被再次覆盖/重写），不能仅按名称当作不可变历史快照 |
| `store_rules.json.bak-before-amapcar-v405-20261225` | 2026-12-25 23:50:11 | 2026-12-25 23:57:31 | `15eb…` | 切换 v405 前备份；同上 |
| `store_rules.json.bak-before-amapcar-v406-20261226` | 2026-12-26 00:17:34 | 2026-12-26 00:17:34（与 v406 切换一致） | `2051…` | 与 PowerShell 命令执行同一秒，直接对应 |
| `store_rules.json.bak-before-amapcar-v407-20261226` | 2026-12-26 00:18:23 | 2026-12-26 00:26:25 | `e79f…` | CreationTime 远早于 v407 切换（00:26:31）；LastWriteTime 在切换前，说明该备份文件被后续覆盖/改写；不能作为“切换瞬间快照”的可靠证据 |
| `store_rules.json.bak-before-copilot-rc2-20261225` | 2026-12-25 19:55:47 | — | — | 指向 rc1 规则；无 release authorization 字段 |
| `store_rules.json.bak-before-copilot-rc3-20261225` | 2026-12-25 20:04:48 | — | — | 指向 rc2 规则；无 release authorization 字段 |

> 取证含义：现场“备份文件”可被原地覆盖，CreationTime/文件名不能单独证明其内容对应的切换时点；必须结合文件哈希、LastWriteTime、PowerShell 命令日志和 APK/规则 mtime 交叉验证。v403→v404→v405 的完整命令正文因日志保留窗口不足未能取得（UNKNOWN/日志推断）；v406 改写有直接命令日志；v407 只有 SSH 会话时间与规则 mtime 对齐（日志推断）。

### 2.3 当前生效规则（v407）字段摘要

只读解析现场 `store_rules.json`（00:27 快照前只读读取，未写入）：其中 serve 规则将
`prod-dp-public-es33-tos.z-onesoft.com/ecology/ecofile-3e9a865de0364c5b90c4769b06d23ff0.apk`
映射到本地 `apk/MG4X-AmapCar-0.6.1-v407-cluster.apk`。规则含版本名 `0.6.1-v407-cluster`、版本号 `14` 等展示/补丁字段；**不包含** release authorization、`apk_sha256`、`candidate_id`、授权签名等治理字段（与旧版注入器一致）。规则文件本身的 SHA-256 与元数据见 `01_field_top_metadata.json` 与 `04_rules_timeline.json`。

## 3. 文件变更来源归因（与 B 报告互证）

| 变更 | 证据 | 归因确定性 |
|---|---|---|
| v406 规则切换（→ 0.6.0-v406-cluster） | `21_winps_field_commands.json` 中 00:17:34.723 命令正文直接执行 `Copy-Item` 备份 + `.Replace('0.5.5-v405-cluster.apk','0.6.0-v406-cluster.apk')` + `Set-Content`；备份 `CreationTime=00:17:34` | **已证实**（外部 SSH 会话内 PowerShell 直接写现场） |
| v406 后规则规范化 | 00:18:22.958–00:18:23.086 PowerShell `ReadAllText/WriteAllText`（UTF-8 无 BOM）写入 `store_rules.json` | **已证实** |
| v407 规则切换（00:26:31.480） | OpenSSH 会话 `00:26:28.300–00:26:32.572` 覆盖该 mtime；该时段命令正文未保留在 4103/4104/经典日志 | **日志推断**（SSH 时窗 + mtime），非直接命令证据 |
| APK v403–v407 写入 | `apk/` 下文件 ctime/mtime、规则备份指向变化；写入来源无文件系统审计（无 4688/对象访问审计） | APK 存在/时间线已证实；具体写入进程为 **推断（SSH 会话）**，非独立证据 |
| PID 9916 重启 | 任务 LastRun 00:26:52 + 父链，SSH 会话 `00:26:51.036–00:26:52.576`；任务 Trigger 是未来时间 | **日志推断**（SSH 会话调用任务重启） |
| 历史 RC2 投递（19:56） | `proxy.log` 第 2744–2768 行；OpenSSH 在 `19:56:03–19:56:14` 有 `100.101.178.3` 会话 | 服务投递已证实；SSH 改写会话为日志推断；下载端主体 **UNKNOWN** |

## 4. ACL 与继承关系（只读，`30_acl_evidence.json`）

### 4.1 目录/文件权限

现场顶层、`apk/`、`certs/`、`certs/keys/`、`pki/` 以及 `proxy_server.py`、`store_rules.json`、`pki/leaf.key.pem`、8 个 `.key.pem` 等文件均显示以下继承 ACE：

| 主体 | 权限 | 继承 | 说明 |
|---|---|---|---|
| `YI\29436` | FullControl | 是 | 当前登录用户，也是 OpenSSH 登录用户 |
| `BUILTIN\Administrators` | FullControl | 是 | Owner 为 `BUILTIN\Administrators` |
| `NT AUTHORITY\SYSTEM` | FullControl | 是 | 系统 |
| `YI\CodexSandboxUsers`（SID `S-1-5-21-973513252-2697648879-406548660-1002`） | **Modify, Synchronize** | 是 | 本地组，成员：`YI\CodexSandboxOffline`、`YI\CodexSandboxOnline`；不应拥有密钥/规则写权限 |
| `S-1-5-21-1747393165-3851474344-2974873486-1957477849`（无法解析为名称） | **Modify, Synchronize** | 是 | 身份未解析，处置前必须确认；当前视为不可信宽权限 |

- 继承保护：所有检查对象的 `AreAccessRulesProtected=False`（继承未禁用）；`Get-Acl` 显示上述 ACE `Inherited=True`。
- 重点：`certs\keys` 目录及其 8 个 `.key.pem`、`_secrets.json`、`_recovery.json` 继承了 `CodexSandboxUsers:(M)` 与未知 SID `(M)`；`pki\leaf.key.pem`（活跃 TLS 私钥）也被同等继承权限覆盖。
- 依据“不得仅根据文件所有者推断实际写入者”：Owner 为 Administrators 仅说明归属；实际写入者为 SSH 会话中的用户 29436 及其执行的 PowerShell（v406 有日志）；`CodexSandboxOffline/Online` 与未知 SID 具有写入能力但没有日志证明其实际写入 → 对“是否被这些主体使用过”标记 **UNKNOWN**。

### 4.2 谁拥有 Modify / Write / Full Control

| 主体 | 对现场文件权限 | 能否阻止修改的潜在能力 |
|---|---|---|
| `YI\29436` | FullControl | 是（当前也是唯一已证实的 SSH 写入执行账号） |
| `Administrators` / `SYSTEM` | FullControl | 是 |
| `YI\CodexSandboxUsers`（Offline/Online） | Modify（继承） | 否；反而是未授权写入通道 |
| 未知 SID `...-1957477849` | Modify（继承） | 否；应查明/移除 |
| 其他普通用户 | 无显式授权（未逐一穷举，继承树仅上述主体） | 否 |

> 要“阻止未经授权的再次覆盖”，仅靠改 Owner 不够：必须经明确授权后（a）关闭/限制 `muse` SSH 公钥与 Tailscale 对现场的访问，（b）禁用继承并重建现场目录/密钥目录 ACL（移除 Sandbox 组与未知 SID，按最小权限保留 SYSTEM/Administrators/专用服务账号），（c）限制 `MG4APKProxy` 任务修改权限并启用 PowerShell/Security/TaskScheduler 审计。008 未执行任何一项。

## 5. 自动化任务与脚本调查

### 5.1 计划任务

- 匹配 `MG4|APK|proxy` 的计划任务：**仅** `\MG4APKProxy`（`28_matching_tasks.json`）。
- 任务配置摘要（`09_task_MG4APKProxy.txt`、`10_task_MG4APKProxy.xml`）：
  - State `Running`，LastRunTime `2026-12-26 00:26:52`，LastTaskResult `267009`（运行中）；
  - Principal：`YI\29436`，SID `S-1-5-21-973513252-2697648879-406548660-1001`，`LogonType=InteractiveToken`，`RunLevel=Limited`；
  - Trigger：TimeTrigger 一次 `StartBoundary=2027-12-25T23:14:51+08:00`（未来，不会在当前自动触发）；
  - Action：Python312 `proxy_server.py`，WorkingDirectory `C:\Users\29436\MG4-APK-Injector`；
  - `ExecutionTimeLimit=PT0S`、`MultipleInstancesPolicy=IgnoreNew`、`RestartOnIdle=false`。
- 任务历史：TaskScheduler/Operational 日志 `IsEnabled=False`（200? record 0）→ 计划任务触发历史不可用；只能看 LastRun 状态与 SSH 时间关联。

### 5.2 服务 / 启动项 / WMI

- Windows Services：无 MG4/APK/proxy 相关服务（`32_services_matching.json`）。
- 启动目录/Run 注册表项：无 MG4/proxy 相关自启项（`31_startup_autoruns.json`）。
- WMI 永久订阅：仅系统 `SCM Event Log Filter` / `SCM Event Log Consumer`（`33_wmi_subscriptions.json`），无现场自动恢复脚本。
- 因此，未发现会定时/自动覆盖现场的本地常驻机制。

### 5.3 PowerShell / Python 脚本清单（只读元数据，未执行）

- 顶层共 17 个 `.py/.ps1` 脚本（完整清单见 `01_field_top_metadata.json`）。与变更直接相关的能力：
  - `restart_proxy.ps1`（1,230 B）：停止现有代理进程并 `Start-Process` 重启（无治理签名/审批）；
  - `start_proxy_task.ps1`（987 B）：配置/启动 `MG4APKProxy` 任务（与未来一次性 trigger 一致）；
  - `update_rules.py`（1,036 B）、`switch_*.py/.ps1`、`dl-v21*.ps1`：可替换规则/下载/切换 APK；
  - `setup.ps1`（10,022 B）：环境/证书/代理配置脚本（含证书/主机配置逻辑）；
  - `certs/recover_keys.py`、`certs/sign_leaf.py`：密钥恢复/叶子证书签发脚本（仅引用注释，不读密钥）。
- 这些脚本未注册为自动运行；但拥有现场目录写权限的任意 SSH 会话/本地进程可直接调用它们。现场无“脚本签名/哈希白名单/发布授权”强制执行。

### 5.4 文件句柄查询与限制

- 008 未执行内核级文件句柄枚举/强制锁定查询（只读 `Get-Item`/哈希/ACL/进程快照）。现有证据能证明文件时间线与 SSH 会话/任务启动对齐，但无法从“某个持续运行的进程持有文件句柄”直接证明每次写入者。
- 受日志缺口影响，v403–v405 与 v407 的具体写入进程/PowerShell 正文为 **UNKNOWN/日志推断**；v406 有直接命令记录；历史 RC2 下载端身份 **UNKNOWN**。

## 6. 自动化任务结论

- 已证实：不存在本地计划任务到点触发、服务、启动项或 WMI 自动更新器；持续变更由**外部 SSH 会话（来自 Tailscale peer `muse` / 100.101.178.3）**在用户 29436 权限下主动执行脚本/命令驱动。
- 已证实：计划任务 `MG4APKProxy` 仅保留一个未来一次性触发器（2027-12-25），当前运行实例来自 00:26:52 的手动/外部任务启动。
- 风险仍在：现场目录与脚本/密钥目录的继承宽 ACL + 无授权脚本 + SSH 账号可直接写 + 缺少审计日志，导致“谁都能改、改后难追责”；现场旧注入器版本仍未治理。

**C 项结论：文件/ACL/自动化任务调查 **PASS（证据采集）**；持续变更入口归因 **PASS（SSH 通道 + v406 直接命令）**；v403–v405/v407 具体命令与远端操作者 **UNKNOWN**；宽 ACL 与无授权脚本风险 **OPEN（FAIL，未处置）**。**