# B. SSH 入口身份归因报告（muse → 29436）

- 生成时间：2026-12-26（UTC+8）
- 阶段：009 只读调查；未连接 muse、未修改 SSH/Tailscale、未读取/导出私钥。
- 核心证据：`evidence/windows_readonly/snapshot_20261226_005237/` 中 `04_acl_records.json`、`07_authorized_keys_public.json`、`09-15` 账户/组、`16-23` SSH/服务/任务、`32_processes_sshd_proxy_009.json`、`34_tailscale_identity.json`、`35_openssh_events_009.json`、`38/39_winps_*commands*.json`、`40_switch_scripts_metadata.json`、`52_icacls_admin_authorized_keys.txt`、`60_openssh_delta_after_0048.json`；归一化结果 `evidence/analysis/openssh_combined_summary_009.json`、`timeline_009.json`、`identity_matrix_009.json`。

## 1. 证据等级定义

| 等级 | 定义 | 009 使用 |
|---|---|---|
| A | 直接日志或直接元数据证据 | OpenSSH 事件、Classic PowerShell 命令正文、进程/任务/ACL/文件元数据、Tailscale 状态 |
| B | 多项日志时间关联（不能证明因果） | SSH Accepted 时间与命令/文件 mtime/重启时间相邻但无 session-id/PID 关联 |
| C | 合理推断（未单独证明） | 仅用于背景解释，不作为归因结论 |
| D / UNKNOWN | 缺少日志或审计证据，无法确认 | 自然人/自动化主体、`administrators_authorized_keys`、v407 写入者、历史 PID、文件句柄 |

## 2. SSH 服务配置与暴露面（直接证据，状态：FAIL 治理）

- `sshd.exe`：PID `5892`，账户 `LocalSystem`，启动模式 Auto，父进程 `services.exe` PID `1480`，启动时间 `2026-12-23 15:36:55.562`。
- 监听：`0.0.0.0:22` 与 `:::22`（`32_processes_sshd_proxy_009.json`、`16` 网络证据），**不仅监听 Tailscale 接口**；当前快照 51 个 sshd 后代进程持续存在。
- `sshd_config` 有效非注释项（`17`/`18`）：
  - `AuthorizedKeysFile .ssh/authorized_keys`
  - `Subsystem sftp sftp-server.exe`
  - `Match Group administrators` → `AuthorizedKeysFile __PROGRAMDATA__/ssh/administrators_authorized_keys`
  - 未显式设置 `PasswordAuthentication no`；OpenSSH 日志记录 18 次 `Failed password` 对 user `29436`，说明密码认证路径可达（实际是否成功：无成功密码登录记录）。
- `sshd_config` ACL：`BUILTIN\Administrators`/`NT AUTHORITY\SYSTEM` FullControl，`BUILTIN\Users` ReadAndExecute，**`NT AUTHORITY\Authenticated Users` Modify（inherited）**；Owner `BUILTIN\Administrators`，继承未禁用。该配置可被任何已认证本地用户改写，属于 P1/P0 治理风险。
- 其他 sshd 相关状态：当前 51 个后代进程；多组 `cmd→powershell` 自 `2026-12-23 16:21–20:38` 存活（详见 C 报告）；无 `handle.exe`、`openfiles` 未启用/拒绝，文件句柄归属 UNKNOWN。

## 3. SSH 账户与公钥资产（直接证据；不把指纹等同自然人）

| 项 | 结果 | 证据/状态 |
|---|---|---|
| Windows 账户 | `YI\29436`（SID `S-1-5-21-973513252-2697648879-406548660-1001`），属于 `Administrators` 与 `Users` | PASS（`09-15` 账户/组） |
| 其他管理员 | `YI\Administrator` SID `...-500` 存在；未见其 SSH 登录记录 | PASS（存在）；登录 NOT_TESTED |
| 用户 authorized_keys | `C:\Users\29436\.ssh\authorized_keys`，93B；创建 `2026-12-21 01:31:55.939`；SHA-256 `11B30DA727D21ECCCCD4142707B07602BA3BC5D55D769C85C9C3F1D2469DE998`；单行 ED25519，指纹 `SHA256:Hv0wWzUaDOt83TMxDKSUhC3Y1P3oRhvXclDlQYcM6Fo`，comment `muse-yi-pc` | PASS（公开元数据；未读/导出私钥） |
| 用户其他 key 文件 | `authorized_keys2`、`.pub` 不存在 | PASS |
| 管理员组 authorized_keys | `C:\ProgramData\ssh\administrators_authorized_keys`，93B 存在，创建 `2026-12-21 01:31:55.922`（早于用户文件约 17ms）；当前非提升 token `icacls`/读取 **Access denied**；内容、ACL、公钥指纹 **BLOCKED/UNKNOWN** | BLOCKED |
| 有效公钥文件判定 | 因 `29436` 属 `Administrators`，`Match Group administrators` 生效时 sshd 使用 `administrators_authorized_keys`；但实际读取内容 BLOCKED，不能证明其中是同一条 `Hv0w...` 公钥，也不能证明共享/不共享 | UNKNOWN |
| 公钥归属结论 | 公钥指纹只证明“持有对应私钥的客户端身份”，不能直接解释为自然人身份；`comment muse-yi-pc` 仅文件注释，不是身份审计 | 规则声明 |
| 共享/复用判断 | 未知 SID、`CodexSandboxUsers` 对用户 `.ssh` 无 ACE；但管理员 authorized_keys 与未知 SID 身份 UNKNOWN → 是否存在共享公钥/跨系统共用凭据 **UNKNOWN** | UNKNOWN |

## 4. OpenSSH 登录事件（直接日志）

合并 `35_openssh_events_009.json`（1,173 条，19:34:08.229–00:47:54.576）与 `60_openssh_delta_after_0048.json`（16 条，00:54:30.939–00:56:06.499）：

| 指标 | 值 | 状态 |
|---|---|---|
| 总事件 | 1,189 | PASS |
| Accepted publickey | **411**（首 2026-12-25 19:34:08.229；末 2026-12-26 00:56:06.499） | PASS |
| 成功登录唯一账户 | `29436` | PASS |
| 成功登录唯一来源 IP | `100.101.178.3`（muse） | PASS |
| 成功登录唯一公钥指纹 | `SHA256:Hv0wWzUaDOt83TMxDKSUhC3Y1P3oRhvXclDlQYcM6Fo` | PASS |
| 分小时 Accepted | 19 时 29；20 时 31；21 时 20；22 时 51；23 时 76；00 时 204 | PASS |
| `Failed password` | 18 次，全部 user `29436`，全部来自 `100.101.178.3` | PASS（失败事件） |
| `Invalid user` | 12 次：`yi` 9 次、`admin` 3 次，全部来自 `100.101.178.3` | PASS |
| 失败时间窗 | 2026-12-25 20:09:57.976–2026-12-26 00:02:32.558 | PASS |
| 其他来源/账户/成功指纹 | 无 | PASS |
| 连接断开类 | `Received disconnect` 347、`Disconnected` 347、`Connection closed` 54 | PASS |
| 采集间隙 | 00:47:54.576–00:54:30.939 无捕获事件（增量查询间隙；其间是否有事件 UNKNOWN） | UNKNOWN |
| 快照后活动 | 00:54:30–00:56:06 仍有 8 次 Accepted（同一主体） | PASS |

**结论**：在捕获窗口内，所有成功 SSH 公钥登录均来自 `100.101.178.3`（Tailscale peer `muse`），映射到 Windows 账户 `29436`，使用同一 ED25519 公钥指纹 `Hv0w...M6Fo`；30 次失败/非法用户尝试也来自同一 muse IP。**这证明凭据/账户/来源节点，不证明自然人身份，也不证明客户端程序或自动化脚本身份。**

## 5. Tailscale 节点身份

| 项 | 本机 `yi` | peer `muse` | 证据 |
|---|---|---|---|
| Tailscale 地址 | `100.69.50.55` | `100.101.178.3` | `34_tailscale_identity.json` |
| MagicDNS | `yi.tail47fee9.ts.net` | `muse.tail47fee9.ts.net.` | PASS |
| PeerID / NodeID | 本机 Self | `n8EVyrgRsJ11CNTRL` | PASS |
| 所属 UserID | `8244728323740408` | `8244728323740408`（同账户） | PASS |
| 控制面账户 | — | `tinayi294361@gmail.com` / 显示名 `天逸` | PASS（Tailscale status） |
| 创建时间 | — | `2026-12-20T17:34:46.856Z` = 本地 `2026-12-21 01:34:46.856 +08` | PASS |
| Key expiry | `2027-06-15T14:38:28Z` | `2027-06-18T17:34:46Z` | PASS |
| Online / Tags / ShareeNode | — | Online=true / tags=null / ShareeNode=null / OS 为空 | PASS |
| 与 authorized_keys 时间关系 | — | 节点创建晚于用户 authorized_keys 创建约 **2m51s** | A（时间事实）；C（不据此证明因果） |
| whois | — | `tailscale whois 100.101.178.3` 返回 muse 与同 UserID | PASS |

**边界**：muse 与本机同属同一 Tailscale 控制面账户；节点所有权/管理主体在控制面记录层面可关联到该账户，但**账户背后的自然人/自动化、是否共享设备、是否多系统共用凭据、控制台登录/管理审计均无证据 → UNKNOWN**。未登录管理后台、未修改 Tailscale、未隔离/删除节点。

## 6. 事件时间线（A/B 明确区分）

| 事件 | 时间（+08:00） | 直接证据 | 等级/归因 |
|---|---|---|---|
| 用户 authorized_keys 创建 | 2026-12-21 01:31:55.939 | 93B 单 ED25519 公钥 `Hv0w...`；管理员文件 17ms 前创建但内容 BLOCKED | A；创建者/自然人 UNKNOWN |
| muse Tailscale 节点创建 | 2026-12-21 01:34:46.856 | Created UTC 换算；同账户 `8244728323740408` | A；节点创建者/自然人 UNKNOWN |
| sshd 启动 | 2026-12-23 15:36:55.562 | PID 5892，父 1480，监听 22 | A |
| 长期 SSH 子会话 | 2026-12-23 16:21–20:38 起 | 51 个 sshd 后代含多组 cmd/powershell 存活；命令行空 | A（进程存在）；操作者 UNKNOWN |
| RC2 加载/下载 | 2026-12-25 19:56:09–19:56:43 | proxy.log L2746/L2753/L2757/L2768；附近 19:55:36–19:56:20 5 次 Accepted | A（下载）；B（SSH 相邻）；执行者 UNKNOWN |
| RC3 加载 | 2026-12-25 20:05:25 | proxy.log L2771；之后 0 serve 命中 | A |
| v406 rules 改写 | 2026-12-26 00:17:34.723–34.852 | Classic PowerShell 命令正文 Copy-Item+Replace+Set-Content；00:17:33.488 Accepted | A 命令；B SSH 链接；Windows 账户 29436；自然人 UNKNOWN |
| v407 备份/重启 | 00:26:25.230 / 00:26:52 | 备份创建、00:26:51.035 Accepted、proxy.log 加载 v407；无 v407 改写命令正文 | B（仅时间关联）；写入者 UNKNOWN |
| v408 rules 改写 | 00:33:08.135–08.258 | PowerShell 命令正文 Copy-Item+Replace+Set-Content；00:33:05.282/06.832 Accepted；00:33:15 加载 v408 | A 命令；B SSH 链接 |
| v409 下载/切换 | 00:41:06–00:44:14 | curl 命令正文；APK mtime 00:43:47.364；switch409.ps1 执行；schtasks /End /Run；PID 43988 00:44:10.956；00:44:11 加载 v409 | A 命令/重启；B SSH 链接（00:43:53/00:44:00/00:44:07 Accepted） |
| muselink/临时任务 | 00:39–00:47 | PowerShell 命令正文创建/删除 ML* 临时任务，操作 muselink 脚本；非注入器脚本 | A（命令存在）；执行主体 UNKNOWN |
| 快照后 SSH 活动 | 00:54:30–00:56:06 | 8 次 Accepted（同 muse/29436/`Hv0w...`） | A |

完整字段矩阵见 `evidence/analysis/identity_matrix_009.json`。**注意**：Classic PowerShell 日志给出命令正文与时间，但不包含 PID/Session ID/SID，也没有记录 SSH 会话 ID；因此“某次 SSH Accepted 触发了某条命令”只能定为 B 级时间关联，不能写成已证明因果。

## 7. 归因矩阵（事件、证据等级、是否能确认责任主体）

| 编号 | 时间 | 来源 | 登录账户 | 公钥指纹 | 进程/父进程 | 执行命令证据 | 文件变化 | 等级 | 能否确认责任主体 |
|---|---|---|---|---|---|---|---|---|---|
| ID-01 | 2026-12-21 01:31:55.939 | 文件元数据 | N/A | 用户文件 `Hv0w...`（管理员文件 BLOCKED） | N/A | 无 | authorized_keys 创建 | A | 否；自然人 UNKNOWN |
| ID-02 | 2026-12-21 01:34:46.856 | Tailscale muse | N/A | 节点 PeerID `n8EV...`；UserID `8244...` | N/A | 无 | 无 | A | 仅到 Tailscale 账户；自然人 UNKNOWN |
| ID-03 | 19:34:08–00:56:06（411 次） | 100.101.178.3 | 29436 | `Hv0w...` | sshd PID 5892 → 子 sshd；长期 cmd/powershell 存在 | OpenSSH 仅 Accepted publickey | 无直接归属 | A 登录 / B 文件关联 | 否；自然人/自动化 UNKNOWN |
| ID-04 | 2026-12-25 19:56:09–43 | 本地 proxy（历史 PID UNKNOWN） | N/A | N/A | 旧 proxy_server.py | proxy.log 加载 RC2 + 1B + 59,257,992B 完整 | proxy.log；RC2 mtime 19:55:29.906 | A 下载 / UNKNOWN 操作者 | 否；执行主体 UNKNOWN |
| ID-05 | 00:17:33.488–34.852 | muse（时间相邻） | 29436（命令日志上下文无 SID/Session） | `Hv0w...`（Accepted 00:17:33.488） | Classic PowerShell 无 PID | A：Copy-Item+Replace v405→v406+Set-Content | rules→v406；备份 00:17:34.829 | A 命令 / B SSH | 仅到 Windows 账户 29436；自然人 UNKNOWN |
| ID-06 | 00:26:25–00:27:06 | muse | 29436 | `Hv0w...` | sshd → powershell（细节不可见） | 仅见 `Get-Content proxy.log -Tail 6`；v407 改写正文缺失 | 备份 00:26:25.230；00:26:52 加载 v407 | B 仅时间关联 | 否；v407 写入者 UNKNOWN |
| ID-07 | 00:33:05–00:33:15 | muse（时间相邻） | 29436 | `Hv0w...` | PowerShell（无 PID） | A：Copy-Item+Replace v407→v408+Set-Content | rules mtime 00:33:08.840；00:33:15 加载 v408 | A 命令 / B SSH | 仅到 Windows 账户 29436；自然人 UNKNOWN |
| ID-08 | 00:41:06–00:44:14 | muse（时间相邻） | 29436 | `Hv0w...` | powershell→curl.exe；switch409.ps1→schtasks→svchost→python PID 43988 | A：curl 下载；A：switch409.ps1；A：PID/LastRun/proxy.log 重启链 | APK v409 mtime 00:43:47.364；rules mtime 00:44:08.840；PID 00:44:10.956；00:44:11 加载 | A 命令/重启 / B SSH | 仅到 Windows 账户 29436；自然人 UNKNOWN |
| ID-09 | 20:09–00:02（30 次） | 100.101.178.3 | 29436 失败 18；invalid yi 9/admin 3 | N/A | N/A | Failed password / Invalid user | 无 | A | 来源 muse；请求者 UNKNOWN |

## 8. 必须回答的五个问题

| 问题 | 009 回答 | 状态 |
|---|---|---|
| 谁建立 SSH 会话？ | 直接证据：来源 `100.101.178.3`（Tailscale peer `muse`），登录 Windows 账户 `29436`，公钥指纹 `SHA256:Hv0w...M6Fo`。客户端程序、自然人/自动化主体 **UNKNOWN**。 | PASS（来源/账户/密钥）/ UNKNOWN（操作者） |
| 谁控制 SSH 凭据？ | 用户 `authorized_keys` 由 `29436`/Administrators/SYSTEM FullControl 保护；有效管理员文件 `administrators_authorized_keys` 内容/ACL 读取被拒，**BLOCKED**；私钥持有人/控制者 **UNKNOWN**；`CodexSandboxUsers` 和未知 SID 不在 `.ssh` ACL 中。 | BLOCKED / UNKNOWN |
| 谁控制 muse 节点？ | Tailscale 控制面显示 muse 与本机同属 UserID `8244728323740408`（`tinayi294361@gmail.com`，显示名 `天逸`）；该账户即节点管理归属的直接证据。账户背后自然人/自动化、管理后台审计 **UNKNOWN**。 | PASS（账户归属）/ UNKNOWN（自然人） |
| 谁执行文件修改？ | v406/v408/v409 有 Windows Classic PowerShell 命令正文，运行上下文对应账户 `29436`；与 SSH 会话只到 B 级时间关联；v407 改写命令正文缺失；OS 进程父链/ Session ID/文件句柄不可得 → 具体执行进程/自然人 **UNKNOWN**。 | PASS（命令文本）/ B（SSH 关联）/ UNKNOWN（自然人、v407） |
| 谁拥有现场变更权限？ | 旧 `proxy_server.py` 无授权/审计校验；ACL 上 `29436`/Administrators/SYSTEM 为 FullControl，`CodexSandboxUsers` 与未知 SID 为 Modify；SSH 公钥持有者映射 `29436`；实际现场任务重启由 29436 的 switch409.ps1 时间关联观测（B），非管理员 RPC 服务控制能力 NOT_TESTED；未知 SID 账户身份 UNKNOWN。 | PASS（ACL）/ FAIL（未授权面）/ UNKNOWN（未知 SID、实际每次写入者） |

## 9. 未确认事项与禁止推断

- **不得**把 `muse`、`muse-yi-pc`、`天逸`、`tinayi294361@gmail.com` 或 Tailscale UserID 直接写成某自然人的身份；只能写“同一 Tailscale 账户下的节点”。
- **不得**把公钥指纹 `Hv0w...` 解释为自然人身份。
- **不得**把 `administrators_authorized_keys` 的 93B 与用户文件 93B、17ms 创建时间相邻写成“同一公钥已确认共享”；内容不可读，统一 UNKNOWN/BLOCKED。
- **不得**把 SSH Accepted 与命令正文时间相邻写成因果；v407 没有命令正文，保持 B / UNKNOWN。
- **不得**把文件 Owner `BUILTIN\Administrators` 当作实际写入者；也不把 `python.exe`/PowerShell 进程名当作责任个人。
- 现场无 Security 4663/4624 对象审计，Task Scheduler Operational 未启用（RecordCount 0），经典 PowerShell 日志不携带 PID/Session ID；无文件句柄归因。以上导致“只读日志可确认账户级行为、不能确认自然人/具体进程级因果”。

## 10. 结论

- **SSH 存在与来源**：PASS（直接证据；muse → 29436 → `Hv0w...`）。
- **SSH 入口治理**：FAIL（全接口监听、`sshd_config` Authenticated Users Modify、管理员公钥内容不可读、30 次失败尝试、超高频 411 次成功登录、长期 51 个后代会话、快照后仍活跃）。
- **自然人/自动化身份链**：UNKNOWN（没有管理后台登录审计、无 Windows 安全对象审计、无会话级命令关联）。