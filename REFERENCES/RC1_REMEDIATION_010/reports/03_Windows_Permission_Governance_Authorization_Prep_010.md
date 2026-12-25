# 010 Windows 权限与旧注入器治理：授权准备方案

- 阶段：授权准备（**未修改现场 ACL、脚本、计划任务、服务或进程**）
- 依据：009 报告 E（ACL/未知 SID 矩阵）、C（SSH/命令时间线）与快照 `snapshot_20261226_005237`
- 目标：在不破坏现有投递与回退能力的前提下，把 `C:\Users\29436\MG4-APK-Injector`（下称 `FIELD`）的权限、审计和旧注入器运行关系收敛到可授权、可验证、可回退的状态
- 状态：方案 **PASS（文档）**；现场修改 **NOT_TESTED**；未知 SID/管理员公钥 **UNKNOWN / BLOCKED**

## 1. 现场当前状态（直接证据）

| 项 | 现状 | 状态 |
|---|---|---|
| `FIELD\proxy_server.py` | 29,187B；mtime 2026-12-21 21:37:48.333；SHA-256 `4C73B0A0D54FAF5DEF65C780E14E98269C83B2BD69539CF49EA16C09A91189D3`；旧版无发布授权/审计/governance 逻辑 | FAIL（现场治理） |
| `store_rules.json` | v409；1,056B；mtime 2026-12-26 00:44:08.840；SHA-256 `93CF3F108788F0D4F99F3ED2053CB80A87A53FAE6F01B36FCB330E563B3E4D24` | PASS（快照值，不代表授权合规） |
| 当前 APK | `MG4X-AmapCar-0.6.3-v409-cluster.apk` 71,486,888B；SHA-256 `3B68D6A73790982C3C2BD16C166A9946648DDB4BAEDD1FBBE4BEB87E70132B3A` | PASS（快照值） |
| Python 进程 | PID 43988；PPID 1556 `svchost.exe`（Schedule）；owner `YI\29436`；创建 00:44:10.956862；命令行 `python.exe proxy_server.py`；工作目录 `FIELD` | PASS（只读） |
| `MG4APKProxy` 任务 | Principal `29436`，LogonType 3，RunLevel 0，Action `"python.exe" proxy_server.py`，Trigger 一次性 `2027-12-25T23:14:51+08:00`，LastRun 00:44:10，LastTaskResult 267009（运行中） | PASS（配置/状态） |
| `release_manifest.json` | 现场不存在；只有 `_recovery.json`、`_secrets.json` | FAIL（无授权 manifest） |
| 发布治理标记 | `0` | FAIL |

### 1.1 ACL 现状（继承开启，Owner 均为 `BUILTIN\Administrators`）

以下对象观察到相同的 inherited Allow ACL：`FIELD`、`proxy_server.py`、`store_rules.json`、`proxy.log`、`restart_proxy.ps1`、`start_proxy_task.ps1`、`update_rules.py`、`apk`、`certs`、`certs\keys`、`pki`、`pki\leaf.key.pem`、`pki\chain.pem`：

| 主体 | 权限 | 继承 |
|---|---|---|
| `YI\CodexSandboxUsers`（成员 CodexSandboxOffline `...-1003`、Online `...-1004`，均 Users） | `Modify, Synchronize` | 是 |
| 未知 SID `S-1-5-21-1747393165-3851474344-2974873486-1957477849` | `Modify, Synchronize` | 是；Translate/LocalUser/LocalGroup/WmiUser 无匹配；身份 **UNKNOWN** |
| `BUILTIN\Administrators` | `FullControl` | 是 |
| `NT AUTHORITY\SYSTEM` | `FullControl` | 是 |
| `YI\29436` | `FullControl` | 是 |

- `C:\ProgramData\ssh\sshd_config`：`Authenticated Users` 也有 inherited Modify（见 SSH 报告）。
- `Tasks\MG4APKProxy` 任务文件：`29436` 仅显式 Read；Administrators/SYSTEM 有 Write/Delete/FullControl。29436 在 `switch409.ps1` 中调用 `schtasks /End /Run` 且任务 LastRun / 新 python PID 时间吻合（A 命令/B 控制关联），具体机制（提升/RPC/其他）**UNKNOWN**。
- `C:\Users\29436\.ssh\authorized_keys`：仅 SYSTEM/Administrators/29436 FullControl；CodexSandboxUsers/未知 SID 无 ACE。
- 无 Security 4663/4624 对象审计；Task Scheduler Operational RecordCount 0；无 `handle.exe`、`openfiles` 未启用/拒绝；Owner 不能当写入者，进程名不能当责任个人。

### 1.2 已观测的现场变更链（009 归因，非 010 新采集）

- v406（00:17:34）：Classic PowerShell 命令正文 `Copy-Item store_rules.json ...` + `Set-Content`，时间与 SSH Accepted 相邻（B）。
- v407（00:26:25 备份 / 00:26:52 加载）：**未找到改写命令正文**，写入者 **UNKNOWN**。
- v408（00:33:08）：PowerShell 命令正文 Copy-Item + Replace v407→v408 + Set-Content（A 命令 / B SSH）。
- v409（00:41–00:44）：PowerShell 下载 APK、`switch409.ps1` 执行、`schtasks /End /Run`、新 PID 43988、加载 v409；命令/重启 A，SSH 关联 B。
- 以上均不能证明自然人身份；v407 及 RC2 执行主体仍 UNKNOWN。

## 2. 治理原则

1. **先补证、后授权、再变更**：未知 SID 身份、`administrators_authorized_keys` 内容、合法管理员、实际写入者未查清前，不删除 ACE、不禁用账户、不改服务控制。
2. **最小权限与职责分离**：运行投递服务的账户对代码/证书只读，规则/APK 只由受控发布账户写入；不再让沙箱组或未知 SID 对 `pki\leaf.key.pem`、`proxy_server.py` 有 Modify。
3. **不直接覆盖旧注入器**：先在生产信任根/远程 WORM/生产签名未配置时保持 fail-closed；未完成前不把旧注入器替换成依赖生产策略却无法启动的版本，避免投递中断。
4. **每次变更单点、可回滚**：先备份 ACL/文件/任务 XML，记录前后 SHA-256 和 ACL，验证后保留回退窗口。
5. **审计先于动作**：开启最小必要的 OS 审计与任务日志，确保之后变更能归因到主体；不依赖文件 Owner/进程名推断责任。

## 3. 分阶段变更建议（均需单独授权）

### WIN-010-A：只读补证与依赖确认（零写入）

- 提升/授权只读采集 `C:\ProgramData\ssh\administrators_authorized_keys` 的 ACL/大小/公钥指纹；
- 只读查询未知 SID 是否对应本地/域/已删除账户，查询 `CodexSandboxOffline/Online` 账户状态、组成员、最后登录（若日志可用）；
- 只读导出 `MG4APKProxy` 任务 XML、`restart_proxy.ps1`/`start_proxy_task.ps1`/`update_rules.py` 的哈希/ACL/引用；确认是否有其他脚本会写 `FIELD`；
- 只读查询 `FIELD` 目录是否有其他进程打开句柄（需专工具/授权）；确认旧 proxy 与 `scheduled task` 是否只依赖 `29436`；
- 只读检查 Windows 防火墙/杀软/备份任务是否触达 `FIELD`。
- **禁止**：写文件、改 ACL、改任务/服务、终止进程、读私钥内容。
- **输出**：未知 SID 身份与可达性、合法管理员公钥指纹、旧注入器依赖图；如无法确认保持 **UNKNOWN**。

### WIN-010-B：`FIELD` / `pki` / `certs` ACL 修复（需单独授权）

**建议目标 ACL（设计，未执行）**：

| 对象 | 运行/读取主体 | 写入/发布主体 | 移除 |
|---|---|---|---|
| `FIELD\proxy_server.py`、`governance*.py`、`trust\`、`release_manifest.json` | 专用运行账户（或 `SYSTEM`）+ 审批的 Administrators 仅读/受控写 | 受控发布账户（离线授权/审批） | `CodexSandboxUsers`、未知 SID 的 Modify |
| `FIELD\store_rules.json` | 运行账户只读 | 受控发布账户（经 `governance_cli apply-rules` 审计） | `CodexSandboxUsers`、未知 SID、普通用户写 |
| `FIELD\apk\` | 运行账户只读 | 受控发布账户写入；APK 强制 SHA-256/签名授权 | `CodexSandboxUsers`、未知 SID Modify |
| `FIELD\pki\leaf.key.pem`、`certs\keys\*`、`_secrets.json`、`_recovery.json` | 仅运行账户（如 SSL 必须）+ SYSTEM/Administrators 按需 | 无普通写；密钥操作另行授权 | `CodexSandboxUsers`、未知 SID、普通用户 |
| `FIELD\proxy.log`、audit JSONL/head | 运行账户追加；审计读取受控 | 运行账户追加；发布审计 | 普通用户写入 |
| `MG4APKProxy` 任务文件 | `29436` 当前 Read（保留过渡） | Administrators/SYSTEM 受控写 | 不扩大普通用户写权限 |

**操作要点（授权后执行）**：

1. 先备份 `icacls` 全量 ACL、关键文件 SHA-256、任务 XML；在维护窗口操作；
2. 先禁用 `FIELD` 继承或按对象重建最小 ACL；**不删除未知 SID/账户本身**，仅在身份确认并记录后移除 ACE；
3. 若需要专用服务账户，先创建/测试账户与文件权限，再迁移任务；不得在旧 proxy 仍运行时直接移除当前运行账号读取权限；
4. 如未知 SID 无法确认来源，先隔离其访问路径并保留回退 ACE 记录，不在本阶段直接清理；
5. 修改后验证：运行账户可读必要文件、旧 proxy 仍能启动（如暂不迁移）；`29436` 管理可回退；非授权账户写入被拒（隔离环境预演后再现场验证）。

**回退**：保存的 `icacls` 恢复命令/备份、文件哈希校验、任务 XML 导入；若投递异常，先回退最近一次 ACL，恢复旧运行状态。

### WIN-010-C：旧注入器下线/迁移到治理版（不得直接替换）

- **前置条件（全部满足才允许迁移）**：
  - 真实 HSM/KMS 已配置、生产信任策略 `CONFIGURED`、生产公钥 pin 已落盘、远程 WORM 锚 `CONFIGURED` 且可用；
  - 生产签名/发布 manifest/24h Ed25519 授权/审计链/16KB 与 `apksigner verify` 流水线已在生产模式验证；
  - 合法管理员/回退入口已确认，已部署只读审计；
  - 独立审查（DSH/第三方）对 005–010 代码、证据和发布链完成真实签署；
  - 先在隔离目录完成旧→新切换演练并得到用户逐项授权。
- **迁移步骤（授权后）**：停止旧 proxy（仅在维护窗口）→ 部署治理版注入器/信任策略/远程锚配置/`release_manifest.json`（无生产配置必须拒绝启动）→ 启动受控任务 → 验证 fail-closed、serve 每次 SHA、审计与远程 WORM 锚 → 观察窗口 → 再移除旧脚本/旧规则回退路径。
- **回退**：保留旧注入器、旧 rules、旧 APK 与任务备份；仅在故障且新审计记录完整的前提下恢复；禁止用测试证书/dev policy 作为生产回退。
- **状态**：设计完成（**DESIGN_ONLY**）；未执行（**NOT_TESTED**）。

### WIN-010-D：任务控制与服务控制权限收口

- 确认 `29436` 的 Task Scheduler RPC 控制机制；将任务 RunLevel 设为当前最小可用（若必须管理员，需说明原因并限专用账户）；
- 任务文件/任务定义仅 Administrators/SYSTEM 写，移除普通用户继承写；
- 禁止非管理员账户通过 `schtasks /End /Run` 重启投递服务；如需运维，使用受控 CLI 并留审计；
- 状态：设计完成；现场机制 **UNKNOWN**，未测试。

## 4. 权限矩阵（目标 vs 现状，供授权审批）

| 主体 | 对象 | 现状能力 | 目标能力 | 处置 |
|---|---|---|---|---|
| `YI\29436` | `FIELD` 全部（含 TLS 私钥） | FullControl（ACL） | 管理仅按需；运行账户与个人账户分离 | 迁移到专用运行账户后降权 |
| `YI\CodexSandboxUsers`（Offline/Online） | `FIELD`、`pki`、`certs\keys` | inherited Modify | **无写/无执行/无删除**；如确需调试只读且单独审批 | 移除 ACE（授权后） |
| 未知 SID `...1957477849` | 同上 | inherited Modify | 先确认身份；未确认前视为**有风险未知主体** | 身份确认后移除 ACE/清理；不在 010 执行 |
| Administrators / SYSTEM | 同上 | FullControl | 保留受控管理；操作留审计 | 保留并按变更控制 |
| 任意网络客户端 | 旧 proxy HTTPS serve | 旧 proxy 无授权校验，命中规则即可读 | 治理版只对已授权且状态合法 APK，每次 SHA + 24h 签名授权 + WORM 锚 | 迁移完成前风险开放 |

## 5. 验收标准（现场，非本阶段）

- [ ] `FIELD`、`pki`、`certs\keys` 不再出现 `CodexSandboxUsers`、未知 SID 的 Modify ACE；
- [ ] `sshd_config` 不再出现 Authenticated Users Modify；
- [ ] 旧 `proxy_server.py` 已下线或替换为治理版，且生产信任根/远程 WORM 均 `CONFIGURED`；
- [ ] serve 端每次请求校验签名授权、APK SHA-256，失败拒绝并写审计；远程锚不可用则停止发布；
- [ ] 未知 SID、管理员公钥、v407 写入者、RC2 执行主体均有结论或明确 UNKNOWN 记录；
- [ ] 独立审查真实签署；
- [ ] 上述所有现场验证均有变更单、操作者、时间、对象、前后哈希与回退记录。

## 6. 本阶段结论

- Windows 权限治理方案：**PASS（授权准备文档）**
- 现场权限治理：**FAIL / 未实施**
- 未知 SID 身份：**UNKNOWN**
- 旧注入器运行关系：**PASS（只读事实）/ 未治理**
- 现场变更：**NOT_TESTED**；等待用户逐项授权。