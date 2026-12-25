# 010 SSH 暴露风险处置：授权准备方案

- 阶段：授权准备（**未连接 muse、未修改 SSH/Tailscale、未撤销公钥、未停止服务**）
- 依据：009 报告 B/C/E 与 Windows 只读快照 `snapshot_20261226_005237`
- 目标：把 SSH 入口从“全接口监听 + 宽配置 ACL + 身份链未闭合”收敛到“最小管理入口 + 明确管理员 + 可审计/可回退”；**本报告不执行任何变更**
- 状态：方案 **PASS（文档）**；现场验证 **NOT_TESTED**；责任人/自然人 **UNKNOWN**

## 1. 009 已确认的现状（直接证据）

| 项 | 事实 | 治理状态 |
|---|---|---|
| sshd 进程 | `sshd.exe` PID 5892，LocalSystem，Auto，父 `services.exe` PID 1480，启动 2026-12-23 15:36:55.562 | PASS（元数据） |
| 监听 | `0.0.0.0:22` 与 `:::22`；不是仅绑定 Tailscale 接口 | FAIL（暴露面） |
| 认证配置 | `PasswordAuthentication` 未显式 `no`；18 次 `Failed password` 来自 muse，说明密码路径可达；无成功密码登录记录 | FAIL（配置未收紧） |
| `sshd_config` ACL | Administrators/SYSTEM FullControl、Users ReadAndExecute、**Authenticated Users Modify（inherited）**；继承开启 | FAIL（可被本地认证用户改写） |
| 有效管理员公钥 | `C:\ProgramData\ssh\administrators_authorized_keys` 93B 存在，创建 2026-12-21 01:31:55.922；读取/`icacls` Access denied | **BLOCKED / UNKNOWN** |
| 用户公钥 | `C:\Users\29436\.ssh\authorized_keys` 93B，ED25519 指纹 `SHA256:Hv0wWzUaDOt83TMxDKSUhC3Y1P3oRhvXclDlQYcM6Fo`，comment `muse-yi-pc` | PASS（公开元数据） |
| 成功登录 | 捕获窗口 411 次 Accepted publickey，全部 `29436`、来源 `100.101.178.3`、同一指纹 `Hv0w...` | PASS（来源/账户/密钥） |
| 失败/异常 | 18 次 `Failed password`（user 29436）+ 12 次 `Invalid user`（yi 9、admin 3），全部来源 `100.101.178.3` | PASS（失败事件） |
| 会话 | 51 个 sshd 后代，含 2026-12-23 16:21–20:38 起长期存活 cmd→powershell；命令行/owner 空；快照后 00:54:30–00:56:06 仍有 8 次 Accepted | FAIL（会话治理） |
| Tailscale 节点 | `muse` PeerID `n8EVyrgRsJ11CNTRL`，`100.101.178.3`，同账户 `8244728323740408`（`tinayi294361@gmail.com`/显示名 `天逸`）；节点创建 2026-12-21 01:34:46.856 | PASS（控制面归属）；自然人/自动化 **UNKNOWN** |

**必须坚持的归因边界**：`muse`、Tailscale 账户、公钥指纹、Windows 账户 `29436` 均不能直接等同自然人；无管理员后台审计、无 Windows Security 4663/4624 对象审计、无 Task Scheduler Operational 日志、无文件句柄证据。合法管理员名单仍为 **UNKNOWN**，需用户确认。

## 2. 变更前必须由用户确认的事实（授权前置条件）

在授权任何 SSH 写操作前，必须回答并写入授权单：

1. **合法管理员是谁**：哪些自然人/自动化账号应保留远程管理权限？是否只有 `YI\29436`，还是还包括 `YI\Administrator`、其他域账户或专用运维账户？
2. **当前唯一的远程管理路径是什么**：muse 的 SSH 是否就是日常运维入口？是否还有本地控制台、Windows RDP、其它 Tailscale 节点或物理/云控制台可作为回退？
3. **muse 节点由谁控制**：Tailscale 控制面同账户背后的实际操作者、是否自动化脚本、是否有共享设备/凭据；如未知，不得直接撤销其唯一已用公钥。
4. **是否需要密码登录**：若所有合法访问均走公钥，应显式关闭 `PasswordAuthentication`（及 `KbdInteractiveAuthentication`/`ChallengeResponseAuthentication` 适用项）；如有人依赖密码登录，必须先迁移。
5. **是否需要全接口监听**：若管理仅经 Tailscale，则可将 sshd 监听绑定到 `100.69.50.55`/Tailscale 接口并/或用 Windows 防火墙限制 22 入站仅允许 `100.101.178.3` 或管理网段；若存在局域网/其它管理依赖，需先列明。
6. **`administrators_authorized_keys` 内容与 ACL**：需提升权限或专用采集授权才能读取元数据/公钥指纹（**不得读取私钥**）；在内容未核对前，不得假设它与用户 authorized_keys 相同或不同。
7. **长期 sshd 子进程**：2026-12-23 起存活的 cmd/powershell 是否属于自动化服务？需在变更窗口先确认其依赖，不得直接终止。

## 3. 分阶段变更建议（均需单独授权，按顺序执行）

### SSH-010-A：只读补证与基线固化（最低风险，建议先授权）

- **范围**：提升权限只读采集 `administrators_authorized_keys` 的 ACL、大小、创建时间、公钥指纹（只读公钥，不读私钥）；导出 `sshd_config` 当前有效配置与 ACL；确认当前活跃 sshd 会话/子进程数量与连接来源；查询 Windows 防火墙 22 入站规则；确认是否安装 OpenSSH 其他服务/端口。
- **禁止**：修改任何配置、终止任何进程、撤销任何公钥、改防火墙。
- **验收**：管理员公钥指纹与 ACL 从 BLOCKED 变为可审计；确认 `Match Group administrators` 对 29436 的实际读取文件；输出新的只读基线哈希。
- **回退**：只读操作无需回退；若采集工具需临时提升，结束即退出提升令牌。

### SSH-010-B：`sshd_config` 最小权限与认证收紧

- **范围**：
  1. 先备份 `C:\ProgramData\ssh\sshd_config`（含 ACL/哈希）到受控备份目录；
  2. 重建/禁用继承 ACL：移除 `Authenticated Users` 的 Modify；仅保留 `Administrators`/`SYSTEM` FullControl；`Users` 仅在需要时只读；
  3. 显式设置 `PasswordAuthentication no`、`PubkeyAuthentication yes`（按实际支持项同时收紧 keyboard-interactive）；
  4. 如确认仅 Tailscale 管理，设置 `ListenAddress 100.69.50.55`（以及/或加 Windows 防火墙仅允许 `100.101.178.3` 到 TCP 22）；**保留现有管理入口直到新入口验证成功**；
  5. 如确认管理员公钥内容：明确保留合法管理员公钥，删除未知/不再使用的公钥；**禁止在未确认合法管理员前删除唯一已知公钥**。
- **验证**：`sshd -t` 配置语法通过；保持一个新 SSH 会话不断开的情况下重启 sshd（或在维护窗口重启），从合法 muse 节点验证公钥登录成功；从非授权来源验证 22 不可达；验证 `sshd_config` ACL 不再含 Authenticated Users Modify；记录前后 SHA-256 与操作日志。
- **回退**：保留带原 ACL 的备份与一条已存在的管理会话；若新配置失败，立即用本地/现有会话恢复备份与 ACL，再重启 sshd；回退后验证原入口恢复。
- **禁止**：不撤销唯一已知公钥、不删除未知 SID 对应账户、不关闭当前会话、不修改 Tailscale 配置/节点。

### SSH-010-C：会话、审计与长期进程治理

- **范围**：启用/配置 Windows 安全对象审计（至少 4688 进程创建、4624 登录、4663 对象访问，具体按 Windows 版本授权）、Task Scheduler Operational 日志；加 `sshd_config` 日志级别 `VERBOSE` 记录公钥指纹；核对并处置 2026-12-23 起长期存活的 sshd 子进程（在确认归属后按变更批准终止）；建立登录告警阈值（例如来源/账户/指纹异常、失败次数）。
- **验收**：后续 SSH 登录可关联时间、来源、账户、公钥指纹；命令执行有进程创建/对象访问审计；长期未知子进程清零或登记为合法自动化。
- **回退**：审计策略可恢复原设置；进程终止前必须有用户确认的归属证据。

## 4. 建议的目标状态（仅设计，未执行）

| 控制项 | 目标 | 现状 | 状态 |
|---|---|---|---|
| 监听地址 | 仅 Tailscale/管理地址（或防火墙限制来源） | 全接口 `0.0.0.0:22`/`:::22` | 未执行 |
| 密码认证 | 显式关闭 | 未显式关闭；30 次失败尝试 | 未执行 |
| `sshd_config` ACL | 仅 Administrators/SYSTEM FullControl | Authenticated Users Modify | 未执行 |
| 管理员公钥 | 仅合法管理员公钥；内容/ACL 可审计 | 内容 BLOCKED | 未执行 |
| 会话 | 无长期未知子会话；登录有日志 + 告警 | 51 个后代，长期 cmd/powershell | 未执行 |
| 合法管理入口 | 经用户确认后保留至少一条经测试的回退路径 | 未确认 | 未执行 |

## 5. 授权请求单要点（填写后交用户审批）

| 字段 | 内容 |
|---|---|
| 申请阶段 | SSH-010-A / B / C（可分别授权） |
| 操作对象 | `sshd_config`、`administrators_authorized_keys`、sshd 服务、Windows 防火墙 22 规则、审计策略、指定 sshd 子进程 |
| 拟用账户 | `YI\29436`（Administrators）或用户指定专用管理员；需提升方式明确 |
| 维护窗口 | 需用户指定；期间保持至少一条已验证的本地/Tailscale 回退会话 |
| 变更前证据 | 文件 SHA-256、ACL、有效配置、活跃会话、任务/服务状态 |
| 回退方案 | 文件+ACL 备份、旧配置恢复、原入口验证；回退触发条件（登录失败/服务不可用） |
| 成功标准 | 合法管理员可登录、非授权来源不可达、ACL 最小化、无失败认证路径、审计日志可关联 |
| 明确不授权 | 私钥读取/轮换、撤销唯一已知公钥、删除未知 SID/账户、Tailscale 节点隔离、APK 发布 |
| 审批人/时间 | 待用户填写 |

## 6. 本阶段结论

- SSH 暴露处置方案：**PASS（授权准备文档）**
- SSH 现场风险：**FAIL / 未整改**
- 合法管理员、自然人/自动化身份链：**UNKNOWN（需用户在授权单确认）**
- `administrators_authorized_keys`：**BLOCKED（需 SSH-010-A 只读补证授权）**
- 现场变更：**NOT_TESTED**（010 未执行；等待明确授权）