# E. Windows ACL、未知 SID 与文件变更能力矩阵

- 生成时间：2026-12-26（UTC+8）
- 调查方式：只读读取 ACL、本地账户/组、任务 XML、进程/网络、文件元数据；**未修改任何现场 ACL、账户、服务、计划任务或进程**。
- 证据：`04_acl_records.json`（原始）、`evidence/analysis/acl_records_normalized_009.json`、`acl_permission_matrix_009.json`、`09-15` 账户/组与 SID 解析、`32/33/59` 进程/任务、`56` 备份、`45_handle_query_attempt.txt`、`52_icacls_admin_authorized_keys.txt`。
- 路径缩写：`FIELD` = `C:\Users\29436\MG4-APK-Injector`。

## 1. 现场当前状态（快照 `20261226_005237`）

| 对象 | 当前值 | 状态 |
|---|---|---|
| `proxy_server.py` | 29,187B；mtime 2026-12-21 21:37:48.333；SHA-256 `4C73B0A0D54FAF5DEF65C780E14E98269C83B2BD69539CF49EA16C09A91189D3`（旧版，未更新） | FAIL（治理）/ PASS（版本确认） |
| `store_rules.json` | v409；1,056B；mtime 00:44:08.840；SHA-256 `93CF3F108788F0D4F99F3ED2053CB80A87A53FAE6F01B36FCB330E563B3E4D24` | PASS（快照值） |
| 当前 APK | `MG4X-AmapCar-0.6.3-v409-cluster.apk`；71,486,888B；mtime 00:43:47.364；SHA-256 `3B68D6A73790982C3C2BD16C166A9946648DDB4BAEDD1FBBE4BEB87E70132B3A` | PASS（快照值） |
| `MG4APKProxy` 任务 | Running；Principal `29436`；LogonType 3；RunLevel 0；Action `"python.exe" proxy_server.py`，工作目录 `FIELD`；Trigger 一次性 `2027-12-25T23:14:51+08:00`；LastRun 00:44:10；LastTaskResult 267009（运行中） | PASS（任务配置/状态） |
| python 进程 | PID 43988；PPID 1556 `svchost.exe`（Schedule）；owner `YI\29436`；创建 00:44:10.956862；命令行 `"C:\Users\29436\AppData\Local\Programs\Python\Python312\python.exe" proxy_server.py`；HandleCount 132 | PASS（只读） |
| `release_manifest.json` | **不存在**（manifest-like 仅 `_recovery.json`、`_secrets.json`） | FAIL（授权发布缺失） |
| 旧注入器授权能力 | 静态扫描无 release/authorization/audit/governance 关键字；`Rules` 启动时加载一次；`do_serve` 按路径直接打开 APK，无每请求 SHA/签名校验 | FAIL（未授权路径） |
| 发布治理标记 | 0（008/现场治理状态） | FAIL |

## 2. 账户、组与 SID 解析

| 主体 | SID / 成员 | 解析结果 |
|---|---|---|
| `YI\29436` | `S-1-5-21-973513252-2697648879-406548660-1001`；本地组 Administrators、Users | 已解析；当前采集进程为**非提升 token**（读取 `administrators_authorized_keys` 被拒） |
| `BUILTIN\Administrators` | 成员观测含 `YI\29436`、`YI\Administrator`（`...-500`） | 已解析 |
| `NT AUTHORITY\SYSTEM` | 本地系统 | 已解析 |
| `YI\CodexSandboxUsers` | 成员 `CodexSandboxOffline`（`...-1003`）、`CodexSandboxOnline`（`...-1004`）；两者均属 Users；`29436` 不在该组 | 已解析 |
| 机器 SID | `S-1-5-21-973513252-2697648879-406548660` | 已解析 |
| 未知 SID | `S-1-5-21-1747393165-3851474344-2974873486-1957477849`；Translate/LocalUser/LocalGroup/WmiUser/WmiGroup 均无匹配；域前缀 `1747393165-3851474344-2974873486` 与机器 SID 不同 | **UNKNOWN**（不能判定残留/外来） |
| `NT AUTHORITY\Authenticated Users` | 内置安全主体 | 已解析 |
| `BUILTIN\Users` | 内置组 | 已解析 |

> 未删除未知 SID，未禁用任何账户，未修改组成员关系。

## 3. ACL 继承链与对象权限

### 3.1 `FIELD` 根目录与关键文件（全部 owner `BUILTIN\Administrators`，继承开启 `AreAccessRulesProtected=false`）

以下对象 ACL 相同（全部 inherited Allow）：
`FIELD`、`FIELD\proxy_server.py`、`FIELD\store_rules.json`、`FIELD\proxy.log`、`FIELD\restart_proxy.ps1`、`FIELD\start_proxy_task.ps1`、`FIELD\update_rules.py`、`FIELD\apk`、`FIELD\certs`、`FIELD\certs\keys`、`FIELD\pki`、`FIELD\pki\leaf.key.pem`、`FIELD\pki\chain.pem`：

| 主体 | 权限 | 继承 | 类型 |
|---|---|---|---|
| `YI\CodexSandboxUsers` | `Modify, Synchronize` | 是 | Allow |
| `S-1-5-21-1747393165-3851474344-2974873486-1957477849` | `Modify, Synchronize` | 是 | Allow |
| `BUILTIN\Administrators` | `FullControl` | 是 | Allow |
| `NT AUTHORITY\SYSTEM` | `FullControl` | 是 | Allow |
| `YI\29436` | `FullControl` | 是 | Allow |

**含义**：`CodexSandboxUsers` 成员（经 SandboxOffline/Online 账户）与未知 SID 若为可登录/可解析主体，对 `FIELD` 下代码、规则、APK、TLS 私钥和证书链具有 Modify（读/写/删除/改权限语义）；`FIELD` 根写入的新文件也可能继承 ACL。未知 SID 是否真能登录/访问：**UNKNOWN**（未做登录测试）。

### 3.2 `C:\ProgramData\ssh\sshd_config`（owner `BUILTIN\Administrators`，继承开启）

| 主体 | 权限 | 继承 |
|---|---|---|
| `BUILTIN\Administrators` | `FullControl` | 是 |
| `NT AUTHORITY\SYSTEM` | `FullControl` | 是 |
| `BUILTIN\Users` | `ReadAndExecute, Synchronize` | 是 |
| `NT AUTHORITY\Authenticated Users` | `Modify, Synchronize` | 是 |

**含义**：任何已认证本地用户（包括 `CodexSandboxOffline/Online`）对 SSH 服务端配置有 Modify 权限；可改认证方式、AuthorizedKeysFile 路径等（未实施，仅 ACL 推导）→ **FAIL（P1/P0 配置篡改面）**。

### 3.3 `C:\Users\29436\.ssh` 与 `authorized_keys`（owner `BUILTIN\Administrators`，继承开启）

| 主体 | 权限 |
|---|---|
| `NT AUTHORITY\SYSTEM` | `FullControl` |
| `BUILTIN\Administrators` | `FullControl` |
| `YI\29436` | `FullControl` |

`CodexSandboxUsers` 与未知 SID 在该路径**无 ACE 记录**。私钥未读取。

### 3.4 `C:\ProgramData\ssh\administrators_authorized_keys`

- 文件存在、93B（`05_programdata_ssh_listing.json`），创建 `2026-12-21 01:31:55.922`。
- 当前非提升 token 读取/`icacls` 返回 Access denied（`52_icacls_admin_authorized_keys.txt`）；`04_acl_records.json` 中 Owner 为 `null`、无 Access 列表 → ACL 与内容 **BLOCKED/UNKNOWN**。

### 3.5 任务文件 `C:\Windows\System32\Tasks\MG4APKProxy`（owner `BUILTIN\Administrators`，继承开启）

| 主体 | 权限 | 继承 | 类型 |
|---|---|---|---|
| `YI\29436` | `Read, Synchronize` | 否（显式） | Allow |
| `BUILTIN\Administrators` | `Write, Delete, Read, ChangePermissions, TakeOwnership, Synchronize` | 是 | Allow |
| `NT AUTHORITY\SYSTEM` | `Write, Delete, Read, ChangePermissions, TakeOwnership, Synchronize` | 是 | Allow |
| `BUILTIN\Administrators` | `FullControl` | 是 | Allow |

- 任务文件 ACL 对 `29436` 仅显式 Read；但 00:44:08.715 `29436` 上下文执行 `switch409.ps1` 调用 `schtasks /End /Run`，00:44:10 任务 LastRun 与新 python PID 43988 创建时间吻合（**A 命令/任务时间事实 + B 任务控制关联**）。
- 该控制是提升后/任务 RPC 权限/其他机制所致，**具体机制 UNKNOWN**；`CodexSandboxUsers`/未知 SID 在任务文件无 ACE，非管理员通过 Task Scheduler RPC 重启服务的实际能力 **NOT_TESTED**。

## 4. 权限矩阵（主体 × 对象 × 能力）

> “ACL 推导”表示仅从 ACL/静态代码推导，未在现场实施；不得当作已发生写入或已测试成功。

| 主体 | 对象 | 读取 | 修改 | 删除 | 执行 | 服务/任务控制 | 证据 |
|---|---|---|---|---|---|---|---|
| `YI\29436` | `FIELD` 下 `proxy_server.py`/`store_rules.json`/`apk`/`pki`/certs | YES（FullControl） | YES | YES | YES（语义上） | **OBSERVED_B**：switch409.ps1 → MG4APKProxy restart；提升/机制未知 | ACL + `39` #9 + `32` + `33` |
| `BUILTIN\Administrators` | 同上 | YES（FullControl） | YES | YES | YES | 预期 YES；现场未测 → NOT_TESTED | ACL |
| `NT AUTHORITY\SYSTEM` | 同上 | YES（FullControl） | YES | YES | YES | 预期 YES；现场未测 → NOT_TESTED | ACL |
| `YI\CodexSandboxUsers` | 同上 | YES（Modify） | **YES（Modify）** | YES（Modify） | YES（语义上） | 任务文件无 ACE；RPC NOT_TESTED → UNKNOWN | ACL（含 `FIELD\apk`、`certs\keys`、`pki`） |
| 未知 SID `...-1957477849` | 同上 | UNKNOWN（ACE Modify） | **UNKNOWN（ACE Modify；身份未解析）** | UNKNOWN | UNKNOWN | UNKNOWN（无 ACE；RPC 未测） | ACL + SID 解析无匹配 |
| `YI\29436` | `C:\ProgramData\ssh\sshd_config` | YES（经 Administrators FullControl/Users Read） | YES（Administrators） | YES | N/A（配置） | sshd 服务控制 NOT_TESTED | ACL |
| `YI\CodexSandboxUsers` / `Authenticated Users` | `sshd_config` | YES（Users ReadAndExecute） | **YES（Authenticated Users Modify inherited）** | YES（Modify） | N/A（配置） | sshd 控制 NOT_TESTED | ACL + `58` |
| `29436`/`CodexSandboxUsers`/未知 SID | `MG4APKProxy` 任务文件 | 29436 Read；其他无 ACE | 29436 无显式修改；其他无 ACE（提升除外） | 同左 | N/A | 29436 观测 B；其他 NOT_TESTED | ACL |
| `BUILTIN\Administrators`/`SYSTEM` | `MG4APKProxy` 任务文件 | YES | YES（Write/Delete/ChangePermissions/TakeOwnership/FullControl） | YES | N/A | YES（预期；未现场测试） | ACL |
| `SYSTEM`/Admins/`29436` | `C:\Users\29436\.ssh\authorized_keys` | YES（FullControl） | YES | YES | N/A | sshd 控制 NOT_TESTED | ACL |
| `CodexSandboxUsers`/未知 SID | `.ssh\authorized_keys` | 无 ACE | 无 ACE | 无 ACE | N/A | N/A | ACL |
| 任意网络客户端 | 旧 proxy HTTPS serve 端点 | **无需发布授权即可命中规则读取（旧 proxy 无 auth）** | N/A | N/A | Serve 任意映射 APK；无签名/哈希校验 | N/A | `51`/`55`/`48`/`30` |
| 有 `FIELD\apk` Modify 的主体（CodexSandboxUsers/未知 SID/29436/Admins/SYSTEM） | 当前 `apk\MG4X-AmapCar-0.6.3-v409-cluster.apk` | YES | YES（ACL） | YES | N/A | **无需重启即可影响下一次 serve（静态推导，现场未测试）** | ACL + `55` + `30` |
| 有 `store_rules.json` Modify 的主体 | rules | YES | YES（ACL） | YES | N/A | 需重启生效；29436 有 B 级重启观测；其他 NOT_TESTED | ACL + `55` (`Rules` 启动时加载) |

## 5. 关键能力问答

| 问题 | 回答 | 状态 |
|---|---|---|
| 哪些主体可修改 `proxy_server.py`？ | ACL 上：`29436`、Administrators、SYSTEM（FullControl）；`CodexSandboxUsers`、未知 SID（Modify）。实际现场是否被改过：快照中哈希保持旧版 `4C73...89D3`（未被改/或未观测改动）；历史 v407 未知 | PASS（ACL 清单）/ UNKNOWN（未知 SID 实际可达性） |
| 哪些主体可修改 `store_rules.json`？ | 同上 5 类主体；实际 v406/v408/v409 有 29436 上下文 PowerShell 命令证据（A 命令 / B SSH）；v407 写入者 UNKNOWN | PASS（ACL/命令）/ UNKNOWN（v407、自然人） |
| 哪些主体可修改发布 manifest？ | 现场**不存在** `release_manifest.json`；因此无法修改现场 manifest；可改的是 rules/APK。若后续部署 manifest，建议专用服务账户+只读运行+签名 | FAIL（manifest 缺失） |
| 哪些主体可重启投递服务？ | `29436` 在 switch409 通过 `schtasks /End /Run` 时间关联成功（B）；Administrators/SYSTEM 预期可；`CodexSandboxUsers`/未知 SID 对任务文件无 ACE，但 Task Scheduler RPC 权限未测 → NOT_TESTED/UNKNOWN。SSH 会话本身映射 29436，可经由账户能力重启 | PASS（29436 观测 B）/ NOT_TESTED（其他） |
| 哪些主体可绕过授权验证？ | 旧 proxy 无授权验证，**所有可达客户端**均可请求 serve；本地 `29436`/Administrators/SYSTEM/CodexSandboxUsers/未知 SID 可通过改写 APK/rules 影响投递。新治理代码（005–007）不在现场运行，其授权验证不适用于旧 proxy | FAIL（现场绕过面） |
| 是否存在未知 SID 获得 Modify？ | **是**，未知 SID `S-1-5-21-1747393165-3851474344-2974873486-1957477849` 在 `FIELD` 全部捕获对象（含 `pki\leaf.key.pem`、`apk`、`proxy_server.py`、`store_rules.json`）具有 inherited Modify,Synchronize；身份 UNKNOWN | FAIL（宽 ACL）/ UNKNOWN（身份） |

## 6. 审计与归因缺口

- **无 OS 写入者审计**：未获取到 Security 4663/4624 对象访问事件；Task Scheduler Operational 未启用（RecordCount 0）；PowerShell Operational 4103/4104 无匹配；Classic PowerShell 日志只有命令文本/时间，无 PID/SID/Session ID。
- **文件句柄未知**：未安装 `handle.exe`；`openfiles` 未启用或 Access denied（`45_handle_query_attempt.txt`）；无法把当前 `python PID 43988` 或 sshd 子进程映射到已打开文件句柄。
- **Owner 不等于写入者**：所有关键文件 Owner 是 `BUILTIN\Administrators`，不能据此判断 29436/未知 SID/进程写入。
- **进程名不等于责任个人**：`python.exe`/`powershell.exe`/`cmd.exe` 是执行载体，自然人/自动化主体需凭据+审计闭环。

## 7. 结论与整改建议（仅设计/待授权）

- **现场治理评级：D**（旧 proxy 运行、宽 ACL、未知 SID Modify、`sshd_config` Authenticated Users Modify、无 manifest、无 OS 审计、持续 SSH 活动）。
- **待授权整改方向（本阶段不执行）**：
  1. 禁用继承/重建 `FIELD` 与 `pki`、`certs\keys` ACL：移除 `CodexSandboxUsers`、未知 SID；只保留专用服务账户/ SYSTEM / Administrators，按最小权限分层（APK/rules 只读于服务账户，发布写入由受控发布账户）。
  2. 将 `FIELD` 部署迁移到治理版 007+ 注入器，配合生产信任根、manifest、24h Ed25519 授权、远程 WORM 锚、每次 serve SHA；无生产配置时 fail-closed 拒绝启动（禁止回退测试证书/旧行为）。
  3. 收窄 `sshd_config` ACL（移除 Authenticated Users Modify、Users 只读按需），显式 `PasswordAuthentication no`、限制监听地址到管理接口/Tailscale，审查管理员 `administrators_authorized_keys`（需授权提升/专门采集）。
  4. 启用 OS 对象审计（4663/4624/4688）、Task Scheduler Operational 日志、EDR/文件句柄采集，建立主体归因证据链；启用审计缺失自动阻断发布。
  5. 对未知 SID 做身份确认/清理（单独授权，禁止 009 删除/禁用）；若为残留账户，按变更流程移除 ACL 与潜在凭据。
  6. 所有整改必须先在隔离目录验证并由变更评审批准，**不得直接套用 009 隔离测试结果当现场 PASS**。