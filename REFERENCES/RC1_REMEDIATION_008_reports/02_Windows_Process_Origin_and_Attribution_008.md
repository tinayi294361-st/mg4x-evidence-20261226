# B. Windows 现场进程来源及父子链调查报告

- 调查时间：2026-12-26 00:27–00:33（UTC+8）
- 目标主机：Windows `YI`（本机，用户 `29436`，`client:582478:1470518639728419`）
- 现场目录：`C:\Users\29436\MG4-APK-Injector`
- 事实来源：`evidence/windows_readonly/snapshot_20261226_002707/` 下 `00_meta.txt`、`03_apk_dir.json`、`04_rules_timeline.json`、`05_all_processes.json`、`06_relevant_processes.json`、`07_proxy_parent_chains.json`、`08_network.json`、`10_task_MG4APKProxy.xml`、`24_process_sampling_18s.json`、`26_openssh_events.json`、`28_matching_tasks.json`。
- 操作边界：全部只读；未结束/重启任何进程，未触发服务/计划任务，未修改现场。

## 1. 结论（按确定性分级）

| 问题 | 结论 | 确定性 |
|---|---|---|
| 当前现场代理进程是谁 | `python.exe` PID `9916`，命令行 `"C:\Users\29436\AppData\Local\Programs\Python\Python312\python.exe" proxy_server.py`，工作目录 `C:\Users\29436\MG4-APK-Injector`，所有者 `YI\29436`，创建时间 `2026-12-26 00:26:52.217` | 已证实（进程快照/父子链） |
| 谁启动 PID 9916 | 父进程 `svchost.exe` PID `1556`（服务 `Schedule`）→ `services.exe` PID `1480` → `wininit.exe` PID `1988`；Task Scheduler 任务 `\MG4APKProxy` LastRun `00:26:52`、LastTaskResult `267009`（0x41301，运行中） | 已证实（父子链 + 任务信息） |
| 任务由谁触发 | 触发时窗内来自 `100.101.178.3` 的 SSH 会话 `00:26:51.036–00:26:52.576`；任务自身的 Trigger 是一次性未来时间 `2027-12-25T23:14:51+08:00`，不是当前时间触发 | 时间关联（日志推断），非直接命令证据 |
| 现场 v403→v407 变更来源 | 外部 SSH 入口 `100.101.178.3`（Tailscale peer `muse`）以公钥登录用户 `29436`，在 SSH 会话内执行 PowerShell 直接改写 `store_rules.json` 并触发/重启任务；v406 命令正文已由经典 PowerShell 日志证实 | 渠道已证实；v406 命令已证实；v407/重启为日志推断 |
| 是否存在预计任务/守护进程/服务自动更新 | 未发现引用 MG4/现场目录的 Windows 服务、启动项、Run 键、自定义 WMI 订阅；唯一匹配计划任务 `\MG4APKProxy` 不在当前时间自动触发 | 已证实（本机配置快照） |
| `100.101.178.3`（`muse`）背后的具体进程/人/自动化应用 | **UNKNOWN** | 本地日志无法证明 |
| 19:56 RC2 投递的精确执行主体/PID、下载客户端 | **UNKNOWN**（仅能推断同期存在来自 `100.101.178.3` 的 SSH 会话；下载端无客户端 IP 日志） | 日志缺口 |

## 2. 进程来源与父子链

### 2.1 现场代理主进程

- 进程：`python.exe` PID `9916`，所有者 `YI\29436`，创建时间 `2026-12-26 00:26:52.217`。此前 007 报告中的 PID 32380→35324 是更早时点的观察；008 只读快照时点为 PID `9916`，由 `00:26:52` 任务重启产生。不同时点的 PID 不强行等同，只能共同证明现场进程曾被多次重启替换。
- 完整父子链（`07_proxy_parent_chains.json`）：
  `python.exe (9916) → svchost.exe (1556, Schedule 服务) → services.exe (1480) → wininit.exe (1988)`
- 任务行动定义（`10_task_MG4APKProxy.xml`）：
  - Principal：`UserId=S-1-5-21-973513252-2697648879-406548660-1001`（`YI\29436`），`LogonType=InteractiveToken`，`RunLevel=Limited`
  - Action：`C:\Users\29436\AppData\Local\Programs\Python\Python312\python.exe`，参数 `proxy_server.py`，WorkingDirectory `C:\Users\29436\MG4-APK-Injector`
  - Trigger：TimeTrigger 一次，`StartBoundary=2027-12-25T23:14:51+08:00`
  - Settings：`ExecutionTimeLimit=PT0S`（不限时）、`MultipleInstancesPolicy=IgnoreNew`、`DisallowStartIfOnBatteries=false`、`StopIfGoingOnBatteries=false`、`RestartOnIdle=false`
- 任务状态（只读）：State `Running`，LastRunTime `2026-12-26 00:26:52`，LastTaskResult `267009`（任务正在运行）。

### 2.2 可识别的服务/启动项/WMI

- Windows 服务匹配 `MG4|APK|proxy`：`32_services_matching.json` 无现场代理服务（仅有系统服务匹配/空集合，报告仅以可复核文件为准）。
- 启动项（HKLM/HKCU Run、Startup 文件夹）：`31_startup_autoruns.json` 无 MG4/APK/proxy 相关项。
- WMI 永久事件订阅：`33_wmi_subscriptions.json` 仅系统内置 `SCM Event Log Filter` / `SCM Event Log Consumer`，无自定义现场恢复订阅。
- 计划任务：`28_matching_tasks.json` 匹配 MG4/APK/proxy 的仅 `\MG4APKProxy` 一个任务；`09_task_MG4APKProxy.txt` 为任务摘要。

### 2.3 调查窗口内 PID 与版本变化

| 时间（+08:00） | 观察 | 来源/说明 |
|---|---|---|
| 00:15:51–00:17:14 | AmapCar v406 APK 创建/写入，大小 71,478,696 B，SHA-256 `2d77649c...f8f90` | `03_apk_dir.json` |
| 00:17:33.489–00:17:35.229 | OpenSSH 会话（端口 49290）自 `100.101.178.3` 公钥登录用户 29436 | `26_openssh_events.json` |
| 00:17:34.723–00:17:34.852 | 经典 Windows PowerShell HostApplication 600 事件执行 `Copy-Item ...bak-before-amapcar-v406-20261226 -Force` 与 `store_rules.json` 中 `0.5.5-v405-cluster.apk` → `0.6.0-v406-cluster.apk` 的 `Set-Content ... -Encoding UTF8` | `21_winps_field_commands.json` |
| 00:17:34 | 现场创建 `store_rules.json.bak-before-amapcar-v406-20261226` | `04_rules_timeline.json` |
| 00:18:22.958–00:18:23.086 | 同源 SSH 会话执行 PowerShell `ReadAllText/WriteAllText` UTF-8 无 BOM 规范化 | `21_winps_field_commands.json` |
| 00:18:23 | 备份 `store_rules.json.bak-before-amapcar-v407-20261226` CreationTime | `04_rules_timeline.json`（注意该备份 LastWriteTime 为 00:26:25，见 C 报告解释） |
| 00:24:59–00:26:08 | AmapCar v407 APK 创建/写入，71,482,792 B，SHA-256 `9433d5b1...9d49c6` | `03_apk_dir.json` |
| 00:26:28.300–00:26:32.572 | OpenSSH 会话（端口 51720） | `26_openssh_events.json` |
| 00:26:31.480 | `store_rules.json` 更新 mtime，规则 v407 | `01_field_top_metadata.json` / `04_rules_timeline.json` |
| 00:26:51.035–00:26:52.576 | OpenSSH 会话（端口 33328）；随后新 `python.exe` PID `9916` 创建于 `00:26:52.217` | `26_openssh_events.json` / `07_proxy_parent_chains.json` |
| 00:26:52 | 任务 `MG4APKProxy` LastRunTime；PID `9916` 父进程 `svchost 1556 (Schedule)` | `10_task_MG4APKProxy.xml` 元数据 / `07_proxy_parent_chains.json` |
| 00:27:07–00:27:25 | 008 只读快照完成，记录上述状态 | `00_meta.txt` |
| 00:28:58 | 采样观察到 `sshd.exe → cmd.exe → powershell.exe → cmd.exe → node.exe → codex.exe` 新进程树；`%TEMP%\v34_audit_amapcar` 有活跃分析脚本 | `24_process_sampling_18s.json`、`23_temp_scripts_hits.json`；仅环境相关性观察，不归因为改写着 |

> PID 口径说明：用户此前提供的“PID 32380 → 35324”为更早调查阶段的观察；008 在 00:27 快照后定位到 00:26:52 由任务重启产生的 PID `9916`。这本身说明现场进程/规则仍在被外部会话反复替换；008 未操作任何进程。不同时间点的 PID 均来自只读采样，不跨时间点强行等同。

## 3. 启动来源与外部 SSH 证据

### 3.1 OpenSSH 日志

- 文件/来源：`26_openssh_events.json`，由 `Get-WinEvent -LogName 'OpenSSH/Operational'` 近 6 小时采集。
- 覆盖窗口：`2026-12-25 19:34:08` 至 `2026-12-26 00:28:57`，共 982 条事件。
- 登录成功：`Accepted publickey for 29436 from 100.101.178.3 port ... ssh2: ED25519 SHA256:Hv0wWzUaDOt83TMxDKSUhC3Y1P3oRhvXclDlQYcM6Fo` 共 **324 次**；全部来源 IP 为 `100.101.178.3`，无其他来源 IP；00:15–00:30 该 15 分钟内 88 次。
- Tailscale（`tailscale status --json`）：本机 hostname `YI` / DNSName `yi.tail47fee9.ts.net` / IP `100.69.50.55`；对端 hostname `muse` / DNSName `muse.tail47fee9.ts.net` / IP `100.101.178.3` / online=true。
- 含义：`100.101.178.3` 是 Tailscale 私网地址，不是公网随机来源；该节点可凭该 ED25519 公钥登录用户 `29436`。但 SSH 客户端在 `muse` 上到底由人、脚本还是其他工具驱动，本地日志**不可见** → `UNKNOWN`。

### 3.2 与现场改写的关联（精确到可证明层级）

1. **v406 规则改写**：SSH 会话窗口 `00:17:33.489–00:17:35.229` ⊃ PowerShell 命令执行 `00:17:34.723–00:17:34.852` ⊃ `store_rules.json.bak-before-amapcar-v406-20261226` 创建时间 `00:17:34`；命令文本明确替换 `0.5.5-v405-cluster.apk` → `0.6.0-v406-cluster.apk`。**证实：通过 SSH 会话在 PowerShell 中直接写入现场配置**。
2. **v407 规则切换**：SSH 端口 51720 会话 `00:26:28.300–00:26:32.572` 包含 `store_rules.json` mtime `00:26:31.480`；v407 APK 已在此之前 `00:26:08` 写入。该时段命令正文**未保留**在经典 PowerShell 日志中（PowerShell Operational 4103/4104 无匹配、Security 4688 无事件）→ **日志推断**，不能证明具体命令内容。
3. **PID 9916 重启**：SSH 端口 33328 会话 `00:26:51.035–00:26:52.576` 覆盖任务重启与 PID 9916 创建 `00:26:52.217`，Task Scheduler 记录 LastRun `00:26:52`；任务 Trigger 为 2027 年未来时间，排除“到点自动触发”。**日志推断：由 SSH 会话调用任务启动（如 `Start-ScheduledTask`），非任务定时触发**；具体调用命令未保留 → `UNKNOWN`。
4. **更早的 v403→v404→v405**：APK/规则/备份时间线证实变化确实发生（见 C），但该时段 PowerShell 命令日志不完整（经典日志仅覆盖 00:17 后约 855 条；更早改写的命令正文未保留）；OpenSSH 日志从 19:34 开始且同期有来自 `100.101.178.3` 的会话，因此判断为同一 SSH 通道活动，但每次具体命令内容为**日志推断**，不逐条断言。

### 3.3 现场是否有内部自动更新器

- 未发现：无相关 Windows 服务、无 Run/Startup 自启项、无自定义 WMI 订阅、无其他 MG4 相关计划任务。
- 现场顶层存在 17 个 `.py/.ps1` 脚本（C 报告列清单），其中 `restart_proxy.ps1`（停止进程 + `Start-Process` 重启）、`start_proxy_task.ps1`（创建/启动任务）、`update_rules.py`、`switch_*.py/.ps1` 等均可改写规则或重启代理；这些脚本本身不会自动运行（没有发现调用它们的常驻计划/服务），但可由 SSH 会话或本地用户手动/脚本调用。
- 因此**不存在证据显示某个独立“自动更新器”在定时覆盖现场**；已证实的持续变更来自外部 SSH 会话手动作业/外部自动化通过 SSH 执行，而非本地任务触发器或服务。

## 4. 日志与可观测性缺口

| 日志/遥测 | 采集结果 | 对归因的影响 |
|---|---|---|
| Microsoft-Windows-TaskScheduler/Operational | `IsEnabled=False`（未启用），无记录 | 无法知道历次任务触发者/触发方式，只能依赖任务状态 LastRun/LastTaskResult 与 SSH 时间关联 |
| Security 4688 进程创建审计 | 无事件 | 无法给出每次 `powershell.exe`/`python.exe` 的完整进程创建父子链与令牌 |
| Microsoft-Windows-PowerShell/Operational 4103/4104 | 现场关键字匹配 0 | 无脚本块日志，无法还原 v403–v405、v407 的 PowerShell 正文 |
| Windows PowerShell 经典日志（600/400/403） | 仅覆盖约 00:17 之后（现场相关 43 条去重启动命令，事件样本 72 条）；保留 `21`/`20` 文件；`22`（00:14–00:28 无关命令）未入证据包 | 可证实 v406 写规则与 00:18 规范化；不能覆盖全部历史 |
| OpenSSH/Operational | 982 条（19:34:08–00:28:57），含 324 次 Accepted publickey | 可证明来源 IP、用户、公钥、会话时间；不含会话内命令与客户端进程 |
| 进程 18 秒采样 | `24_process_sampling_18s.json`：00:28:58 观察到 `sshd.exe → cmd → powershell → cmd → node → codex`，临时目录有 `v34_audit_amapcar` 脚本 | 证明外部活动窗口内存在自动化/代理进程活动；但采样晚于 v406/v407 改写，**不能用作改写责任主体证据**，也不将 `codex.exe` 名称归因为写入者 |

## 5. 责任归因结论

- **执行通道（已证实）**：Tailscale 节点 `muse` / `100.101.178.3` 的 SSH 公钥登录（用户 `29436`，指纹 `SHA256:Hv0wWzUaDOt83TMxDKSUhC3Y1P3oRhvXclDlQYcM6Fo`）是现场规则改写与重启发生的入口；v406 命令正文已由经典 PowerShell 日志直接记录。
- **触发机制（已证实/推断）**：外部 SSH 会话执行 PowerShell 直接写 `store_rules.json`、创建 APK/备份，并通过计划任务 `\MG4APKProxy` 启动代理；任务本身不是当前时间自动触发；未发现本地常驻更新器。
- **远端主体（UNKNOWN）**：`muse` 节点背后的实际操作者/脚本/代理应用无法由本机日志确定；不能把 `muse` 主机名、`codex.exe`、文件所有者或进程名称等同于某个具体责任个人或组织。
- **权限事实（已证实）**：`YI\29436` 有 FullControl，SSH 公钥可直接写现场；同时 `CodexSandboxUsers` 与未解析 SID 也继承 Modify（C/E 报告）。在收紧 ACL、撤销/限制 SSH 公钥与 Tailscale 访问、启用审计前，外部会话仍可能再次覆盖现场——这是 P0 仍开放的直接原因。

**B 项结论：进程启动来源和外部 SSH 通道归因 **PASS（渠道/父链/任务）**；远端操作者身份与部分历史命令正文 **UNKNOWN**；现场变更控制未实施，P0 现场治理风险 **OPEN**。**