# 06. 现场 ACL、无授权改写脚本与明文密钥风险审查（007）

**状态：审查完成，风险未治理（P1，现场主机）；007 未读取或导出私钥内容、未修改 ACL/文件。**  
**证据**：`logs/02_windows_field_survey_007.log`（2026-12-25 23:51:57 +08:00 只读快照）。

## 1. 发现

### 1.1 宽 Modify ACL（全目录继承）
`icacls` 对现场目录、`proxy_server.py`、`store_rules.json`、`proxy.log`、`update_rules.py`、`restart_proxy.ps1`、`certs`、`certs\keys` 均显示继承权限：
- `YI\CodexSandboxUsers:(I)(OI)(CI)(M)`
- `S-1-5-21-1747393165-3851474344-2974873486-1957477849:(I)(OI)(CI)(M)`
- `BUILTIN\Administrators:(I)(OI)(CI)(F)`
- `NT AUTHORITY\SYSTEM:(I)(OI)(CI)(F)`
- `YI\29436:(I)(OI)(CI)(F)`

风险：
- 任何可调用/运行于上述沙箱组或该 SID 的进程都能修改 `proxy_server.py`、替换 `store_rules.json`、删除/伪造 `proxy.log`，甚至替换计划任务脚本；与"无授权改写脚本"结合，等价于发布规则可由普通沙箱权限随意改写。
- `certs\keys` 同样对上述主体授予 `(M)`（且继承 `(OI)(CI)` 到子对象），明文密钥可被读取/替换/删除；也可通过替换密钥实施 TLS MITM/服务冒充。
- 不存在只允许单一受保护服务账户写入的权限收敛；现有计划任务以 `YI\29436` 运行，权限过宽。

### 1.2 无授权改写/重启脚本（可修改发布规则与 APK）
现场顶层至少有：
- `update_rules.py`（1,036 bytes；SHA-256 `18b0575f79dec20e6803e1acf82db23b474d8fb21802b35a0a6f8055aa403fd8`）：直接改 `store_rules.json`。
- `restart_proxy.ps1`（1,230 bytes；SHA-256 `abd71f9517ce081113e149df7f486a055c327dcffae122e95f34447a34fc0c94`）：`Stop-Process -Force` 杀 `proxy_server.py` 并重启。
- `start_proxy_task.ps1`（987 bytes；SHA-256 `152524fd98951aa6d7d300748978a5c7782ac90731a8e73500fb5cdfcf67b090`）：杀进程并 `Register-ScheduledTask -Force`。
- `setup.ps1`（10,022 bytes；SHA-256 `907cdd92f043541161cd21048594b2f2347d486efc60aa7ad1105f05cca6833a`）：含 hosts 修改、规则处理等。
- 以及 `switch_*.py/ps1`、`dl-v21*.ps1`、`selftest.py` 等 17 个顶层脚本（清单见日志）。

风险：这些脚本不要求签名授权、无审批、无审计、无规则前后哈希记录；任一方可在数秒内完成"`store_rules.json` 指向任意 APK → 杀旧进程 → 重启 → 下发"。历史 RC2 两次投递与调查期间 v403→v404 切换正是此类路径的直接证据。

### 1.3 `certs\keys` 明文密钥元数据（未读内容）
仅列目录元数据（**未读取任何文件内容、未计算哈希**）：
- `_recovery.json`：5,682 bytes，mtime 2026-11-10 08:05:20
- `_secrets.json`：1,307 bytes，mtime 2026-11-10 08:05:20
- 8 个 306-byte `.key.pem`，mtime 均为 2026-11-10 08:05:20：
  - `EM_DV_TLS_CA___G3B__aaa.key.pem`
  - `EM_DV_TLS_CA___G3C__aaa.key.pem`
  - `EM_EV_TLS_CA___G3B__aaa.key.pem`
  - `EM_EV_TLS_CA___G3C__aaa.key.pem`
  - `EM_OV_CS_CA___G3B__aaa.key.pem`
  - `EM_OV_CS_CA___G3C__aaa.key.pem`
  - `EM_OV_TLS_CA___G3B__aaa.key.pem`
  - `EM_OV_TLS_CA___G3C__aaa.key.pem`

**结论边界**：
- 文件名提示为 TLS CA/协议相关私钥；306 bytes 为 PEM 私钥常见长度量级，但**未读取内容，不能确认是否有效、用途、关联域名/CA、是否被使用、对应密码/恢复口令**。
- 同目录 `_secrets.json`、`_recovery.json` 文件名提示 secrets/恢复材料；未读内容，不能断言其字段与用途。
- 无论具体用途，**明文私钥 + 继承宽 Modify ACL + 活跃外部分发脚本 + 同目录 secrets/恢复文件**构成高风险暴露面（未授权读取、替换、离线复制、服务冒充、MITM、凭据恢复）。不应以"只是测试证书"或"未读取"排除风险。
- 这些文件不是当前 CI 的发布签名密钥（CI 临时测试 keystore 已在运行后删除）；但它们位于持续运行且面向局域网提供 HTTPS 注入的现场主机，风险独立存在。

## 2. 风险分级

| 项 | 等级 | 理由 |
|---|---|---|
| 现场规则/APK/脚本可由宽权限账户任意修改且无审计 | **P0（现场发布治理）** | 历史已实际投递 QUARANTINED RC2 两次；调查期间持续外部改写换包 |
| `certs\keys` 明文 TLS 私钥 + `_secrets.json` + `_recovery.json` + 宽 ACL | **P1（主机凭据安全）** | 明文密钥可被读取/替换；可能与 TLS MITM/服务身份有关；须最小权限/迁移/按风险评估轮换 |
| 无授权改写/重启脚本未隔离或停用 | **P1** | 直接破坏发布授权与审计闭环；现场部署治理版前必须清理/隔离 |
| `certs\keys` 文件有效性/用途未知 | **信息缺口（按 P1 处理）** | 在不读取内容约束下无法判定；由有权限的负责人通过受控流程确认 |

## 3. 建议治理（本轮均不执行，需另行授权）

### 阶段 A：隔离与只读确认（不读私钥内容）
1. 明确外部持续改写来源（计划任务/开机脚本/父进程/远程控制/同步盘/用户脚本）；先获授权停用外部自动化，保留现场快照（哈希/ACL/日志），避免继续换包。
2. 在停用旧 `MG4APKProxy` 与所有改写/重启脚本前，先做只读备份与哈希清单（**只对非密钥文件做哈希**；私钥保持受控，不打印/上传内容）。
3. 将现场旧版 `proxy_server.py` 与 `store_rules.json` 移到只读隔离区；确认没有旧版继续监听 `192.168.137.1:443`。

### 阶段 B：权限收敛
1. 新建专用低权限服务账户（或明确 `YI\29436` 服务身份 + 最小权限），目录 `C:\Users\29436\MG4-APK-Injector` 禁用继承，只保留 `Administrators`/`SYSTEM`/服务账户的所需权限；移除 `CodexSandboxUsers` 与无关 SID 的 `M`（对密钥目录只需服务账户读取/管理员）。
2. 将规则/审计/信任配置放在 ACL 保护的治理目录；注入器仅对 `store_rules.json` 的变更走带签名授权 CLI，不允许任意进程写规则。
3. 移除/禁用/归档 `update_rules.py`、`restart_proxy.ps1`、`start_proxy_task.ps1`、`setup.ps1`、`switch_*.py/ps1`、`dl-v21*.ps1`；统一由受控服务管理与日志审计。
4. 对计划任务 `\MG4APKProxy` 使用最小权限、固定工作目录、无交互、记录操作者与变更前后哈希。

### 阶段 C：私钥/凭据处置（由安全负责人授权）
1. 先由有权限负责人**受控确认** 8 个 `.key.pem` 的证书/用途/有效期以及 `_secrets.json`/`_recovery.json` 的实际用途（不通过无授权代理读取/导出，不在日志/报告打印内容）。
2. 如果确认属于不再使用/测试用途：按受控流程销毁并记录；如仍用于生产/服务：迁移到 Windows 证书存储/DPAPI/密码库/HSM，删除明文目录副本，限定仅服务账户访问。
3. 因长期明文 + 宽权限暴露，建议安全评估后将这些 TLS 证书视为可能已暴露，按 TLS CA/服务证书流程决定轮换；**本轮不执行密钥轮换**，且该轮换不等同于 APK 正式签名密钥轮换。
4. 审计历史日志/进程/计划任务/外部脚本，确认私钥/`_secrets.json` 是否被复制或外传；补齐审计证据后再决定影响范围。

### 阶段 D：部署治理版（授权后）
- 清理外部改写源、完成 ACL 收敛与密钥处置后，才可在授权下部署 007 强制版注入器（或后续修复版），并要求生产 trust policy + 真实远程锚已 `CONFIGURED`，否则保持拒绝启动。
- 本轮 007 未部署现场治理版；现场继续为旧版（见 `03`、`07` 报告）。