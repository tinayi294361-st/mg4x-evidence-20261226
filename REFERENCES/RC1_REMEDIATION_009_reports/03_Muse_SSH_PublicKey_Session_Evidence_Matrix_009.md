# C. muse 节点、SSH 公钥与会话证据矩阵

- 生成时间：2026-12-26（UTC+8）
- 来源：只读 Windows 快照 `evidence/windows_readonly/snapshot_20261226_005237/` 与归一化 `evidence/analysis/`。
- 原则：公钥指纹只作为凭据标识，不等同自然人身份；时间相邻只列 B 级，不写成因果；缺失证据标 UNKNOWN/BLOCKED。

## 1. Tailscale 节点与账户矩阵

| 字段 | 本机（Self） | muse（Peer） | 证据等级 / 状态 |
|---|---|---|---|
| 节点名 | `yi` | `muse` | A / PASS |
| 域名 | `yi.tail47fee9.ts.net` | `muse.tail47fee9.ts.net.` | A / PASS |
| Tailscale IP | `100.69.50.55` | `100.101.178.3` | A / PASS |
| PeerID / NodeID | 本机 | `n8EVyrgRsJ11CNTRL` | A / PASS |
| UserID | `8244728323740408` | `8244728323740408`（同账户） | A / PASS |
| 控制面账户/显示名 | — | `tinayi294361@gmail.com` / `天逸` | A / PASS（仅账户字段） |
| 创建时间 | — | `2026-12-20T17:34:46.856Z` = `2026-12-21 01:34:46.856 +08` | A / PASS |
| KeyExpiry | `2027-06-15T14:38:28Z` | `2027-06-18T17:34:46Z` | A / PASS |
| Online | — | true | A / PASS |
| Tags | — | null | A / PASS |
| ShareeNode | — | null | A / PASS |
| OS | — | 空 | A / PASS |
| whois | — | 返回 muse 与同 UserID | A / PASS |
| 节点所有者自然人/自动化 | — | UNKNOWN（无管理后台审计） | UNKNOWN |
| 是否共享设备/跨系统共用凭据 | — | UNKNOWN（无法证明/排除） | UNKNOWN |
| 管理后台审计、节点加入操作记录 | — | 不可得/未读取 | NOT_TESTED / UNKNOWN |

**temporal note**：muse 节点创建（01:34:46.856）比用户 `authorized_keys` 创建（01:31:55.939）晚约 2m51s；这是时间事实（A），不据此证明因果或同一操作者（C/UNKNOWN）。

## 2. SSH 公钥资产矩阵

| 对象 | 路径 | 存在/大小 | 创建时间 | 内容/指纹 | ACL/所有者 | 状态 |
|---|---|---|---|---|---|---|
| 用户 authorized_keys | `C:\Users\29436\.ssh\authorized_keys` | 是 / 93B | `2026-12-21 01:31:55.939`（LastWrite 55.940） | SHA-256（公开文件）`11B30DA727D21ECCCCD4142707B07602BA3BC5D55D769C85C9C3F1D2469DE998`；1 行 `ssh-ed25519`；指纹 `SHA256:Hv0wWzUaDOt83TMxDKSUhC3Y1P3oRhvXclDlQYcM6Fo`；comment `muse-yi-pc`；Blob 51B | SYSTEM/Administrators/29436 FullControl；继承开启；`CodexSandboxUsers`/未知 SID 无 ACE | PASS（公开读取；未接触私钥） |
| 管理员组 authorized_keys | `C:\ProgramData\ssh\administrators_authorized_keys` | 是 / 93B（目录清单元数据） | `2026-12-21 01:31:55.922`（LastWrite 55.923） | 当前 token 读取/`icacls` **Access denied**；公钥内容、指纹、行数 **BLOCKED/UNKNOWN** | **BLOCKED**（`52_icacls_admin_authorized_keys.txt`）；04 ACL 记录 owner=None 且无 Access 列表 | BLOCKED / UNKNOWN |
| authorized_keys2 | `C:\Users\29436\.ssh\authorized_keys2` | 不存在 | — | — | — | PASS |
| Public 用户 authorized_keys | `C:\Users\Public\.ssh\authorized_keys` | 不存在 | — | — | — | PASS |
| 共享公钥判定 | — | — | — | 不能确认管理员文件与用户文件同一指纹；两个文件同为 93B + 创建相差约 17ms 只说明时间/大小巧合或同批生成，**不构成内容共享证明** | — | UNKNOWN |

**有效 authorized_keys 判定**：`sshd_config` 中 `Match Group administrators` 指定 `AuthorizedKeysFile __PROGRAMDATA__/ssh/administrators_authorized_keys`；`29436` 属于 Administrators，因此若 sshd 解析该 Match，则管理员文件是有效文件。由于其内容与 ACL 不可读，无法验证当前 SSH 登录所用的 `Hv0w...` 公钥是否实际来自该文件（或来自缓存/其他配置）→ **有效凭据文件内容 BLOCKED/UNKNOWN**。这是 009 最关键的身份链断点之一。

**私钥边界**：未读取、未导出、未复制、未哈希任何 SSH 私钥；muse 侧私钥存在性、保护方式、持有人 **UNKNOWN**。

## 3. SSH 配置与暴露面证据

| 配置项 | 值 | 状态 |
|---|---|---|
| `sshd.exe` | PID 5892，LocalSystem，Auto，父 `services.exe` PID 1480，启动 2026-12-23 15:36:55.562 | PASS |
| 监听 | `0.0.0.0:22`、`:::22`（全接口，不仅 Tailscale） | PASS（证据）/ FAIL（治理） |
| `AuthorizedKeysFile` | `.ssh/authorized_keys`；`Match Group administrators` → `__PROGRAMDATA__/ssh/administrators_authorized_keys` | PASS |
| `PubkeyAuthentication` | 未注释禁用 → OpenSSH 默认启用；日志有 411 次公钥成功 | PASS |
| `PasswordAuthentication` | 未显式 `no`；18 次 `Failed password` 对 29436，说明可达；无成功密码登录记录 | FAIL（治理）/ PASS（日志事实） |
| `sshd_config` ACL | Administrators/SYSTEM FullControl；Users ReadAndExecute；**Authenticated Users Modify（inherited）** | FAIL（宽 ACL） |
| `sshd_config` Owner | `BUILTIN\Administrators` | PASS（仅所有者） |
| TCP 443 监听 | `192.168.137.1:443` python PID 43988；`100.69.50.55:443` 与 Tailscale IPv6:443 `tailscaled` PID 9256 | PASS（网络证据） |

## 4. SSH 会话证据矩阵

### 4.1 捕获窗口与合并统计

| 数据源 | 条数 | 首条 | 末条 | 备注 |
|---|---:|---|---|---|
| `35_openssh_events_009.json` | 1,173 | 2026-12-25 19:34:08.229 | 2026-12-26 00:47:54.576 | 主窗口 |
| `60_openssh_delta_after_0048.json` | 16 | 2026-12-26 00:54:30.939 | 2026-12-26 00:56:06.499 | 增量（8 次 Accepted） |
| 合并 | **1,189** | 19:34:08.229 | 00:56:06.499 | 00:47:54–00:54:30 间隙未捕获，期间事件 UNKNOWN |

| 类别 | 数量 | 主体详情 |
|---|---:|---|
| Accepted publickey | **411** | 全部 user `29436`，来源 `100.101.178.3`，指纹 `SHA256:Hv0w...M6Fo` |
| Failed password | 18 | 全部 user `29436`，来源 `100.101.178.3` |
| Invalid user | 12 | `yi` 9、`admin` 3，来源 `100.101.178.3` |
| Received disconnect | 347 | — |
| Disconnected | 347 | — |
| Connection closed | 54 | — |
| 其他成功来源/用户/指纹 | 0 | — |

**分小时 Accepted**：19:00–19:59 = 29；20:00–20:59 = 31；21:00–21:59 = 20；22:00–22:59 = 51；23:00–23:59 = 76；00:00–00:59 = 204（合计 411）。00 时段明显密集；19:34 窗口起点前是否存在登录无日志证据 → UNKNOWN。

### 4.2 关键事件窗口内的 Accepted 列表（均同一账户/来源/指纹）

| 事件窗口 | 时间范围 | Accepted 次数与时间 | 关联等级 |
|---|---|---:|---|
| RC2 加载/下载 | 19:55:30–19:56:50 | 5 次：19:55:36.305、19:55:46.395、19:55:55.195、19:56:03.592、19:56:20.706 | B（时间相邻；无命令证据证明触发 RC2） |
| v406 rules 改写 | 00:17:20–00:17:40 | 3 次：00:17:22.148、00:17:26.288、00:17:33.488 | A 命令 / B SSH（00:17:33.488 紧邻命令开始 00:17:34.723） |
| v407 备份/重启 | 00:26:40–00:27:10 | 7 次：00:26:41.661、00:26:44.715、00:26:46.001、00:26:51.035、00:26:59.133、00:27:01.730、00:27:06.097 | B（无 v407 写入命令正文） |
| v408 rules 改写 | 00:32:50–00:33:30 | 8 次：00:32:57.984、00:32:59.949、00:33:05.282、00:33:06.832、00:33:13.937、00:33:14.974、00:33:20.290、00:33:21.200 | A 命令 / B SSH（命令 00:33:08.135–08.258 落在会话间隙） |
| v409 下载/切换 | 00:43:45–00:44:20 | 3 次：00:43:53.406、00:44:00.781、00:44:07.489 | A 命令/重启 / B SSH（switch409.ps1 执行 00:44:08.715–14.016） |

> 解释边界：高频 SSH 连接中既有认证也有大量断开/重连；上述窗口内 Accepted 与命令时间接近，支持“muse 侧通过 SSH 活动”这一总体判断，但日志未携带会话 ID、命令来源会话或客户端程序，不能证明具体哪次登录执行了哪条命令；v407 更不能归因。

### 4.3 长期会话与进程证据

| 项 | 观测 | 等级/状态 |
|---|---|---|
| sshd 后代进程 | 51 个（`32_processes_sshd_proxy_009.json`，90 条进程记录中） | A / PASS（存在） |
| 长期 shell | 多组 `cmd.exe→powershell.exe` 自 2026-12-23 16:21–20:38 起存活，快照时仍在 | A / PASS（存在） |
| 命令行/owner | 因权限显示 `\`/null，无法读取 | UNKNOWN |
| 会话对应文件改动 | 无 Session ID/父进程链接；Classic PowerShell 日志无 PID/Session ID | UNKNOWN |
| 文件句柄 | 未安装 `handle.exe`；`openfiles` 未启用/Access denied | UNKNOWN（`45_handle_query_attempt.txt`） |
| Task Scheduler Operational | 未启用（RecordCount 0） | FAIL（审计缺失） |
| Security 4688/4663/4624 对象审计 | 无对应事件 | FAIL（审计缺失） |
| PowerShell Operational 4103/4104 | 无匹配事件（仅 Classic 命令日志可得） | UNKNOWN/受限 |

## 5. 文件/服务/任务时间对应（与 B 报告一致）

| 对象 | 观测值 | 证据 |
|---|---|---|
| `store_rules.json` 当前 v409 | 1,056B；mtime 00:44:08.840；SHA `93CF3F10...4D24` | 30/54/48 日志 |
| `proxy_server.py` 始终旧版 | 29,187B；mtime 2026-12-21 21:37:48.333；SHA `4C73B0A0...89D3` | 02/51/55 |
| 任务 `MG4APKProxy` | Running；Principal `29436`；LogonType 3；RunLevel 0；Action `python.exe proxy_server.py`（工作目录 `C:\Users\29436\MG4-APK-Injector`）；Trigger 一次性 `2027-12-25T23:14:51+08`；LastRun 00:44:10；LastTaskResult 267009 | `33_task_info.json`、任务 XML |
| Python 进程 | PID 43988，PPID 1556 `svchost.exe (Schedule)`，owner `YI\29436`，创建 00:44:10.956862，命令行 `python.exe proxy_server.py`，HandleCount 132 | `32_processes_sshd_proxy_009.json`、`59_key_processes_009.json` |
| v409 APK | `MG4X-AmapCar-0.6.3-v409-cluster.apk`，71,486,888B，mtime 00:43:47.364，SHA `3B68D6A7...2B3A` | `31_apk_hashes_009.json` |
| 备份文件 | `bak-before-amapcar-v406/v407/v408/v409-20261226` Creation 00:17:34.829 / 00:26:25.230 / 00:33:08.241 / 00:44:08.832（LastWrite 保留前一版 mtime） | `56_rules_backups_009.json` |
| `switch409.ps1` | 534B；SHA `D59F0F26CDC868A0B8AB6AFE4E3E37D43478E64DACDC72E64408775866F3F192`；内容 Copy-Item 备份、Replace v408→v409/size/code、`schtasks /End`、sleep 2、`schtasks /Run`、sleep 3、tail proxy.log/netstat；执行 00:44:08.715–14.016 | `40_switch_scripts_metadata.json`、`40_switch_switch409.ps1`、`39_winps_field_commands_009.json` #9 |

## 6. 结论与开放项

- **muse 节点**：`muse` 与本机同属 Tailscale 账户 `tinayi294361@gmail.com`（UserID `8244728323740408`），节点创建于本机 authorized_keys 创建后 2m51s；节点管理归属仅到账户层，自然人/自动化 UNKNOWN。
- **公钥**：用户 authorized_keys 单行 ED25519 `Hv0w...M6Fo`；管理员 authorized_keys 内容/ACL BLOCKED，不能确认或排除共享同一公钥。
- **会话**：411 次 Accepted 全部同账户/来源/指纹；30 次失败/非法尝试同源；00:54–00:56 仍在活动；51 个后代会话与长期 shell 存在但命令/所有者不可读。
- **归因**：可确认“谁（账户/节点/密钥）”到系统主体层，不能确认“哪个自然人/自动化、哪次 SSH 会话触发哪条命令”；v407 写入者、历史 proxy PID、文件句柄、`administrators_authorized_keys` 内容保持 UNKNOWN/BLOCKED。
- **治理**：SSH 全接口监听、`sshd_config` 对 Authenticated Users 可 Modify、密码认证未显式关闭、管理员公钥不可读、无 OS 审计 → FAIL；本阶段未修改，留待授权。