# 03. Windows 现场注入器只读调查报告（007 时段）

**状态：只读调查 PASS；现场治理状态 FAIL（P0 未关闭）**  
**边界：007 未修改、未覆盖、未部署现场旧注入器；所有命令均为只读 PowerShell 查询。隔离实例验证 35/35 不代表现场已治理。**

## 1. 调查元数据

| 项 | 值 |
|---|---|
| 主机 / 用户 | 主机 `YI`，用户目录 `C:\Users\29436` |
| 现场路径 | `C:\Users\29436\MG4-APK-Injector` |
| 调查快照时间 | 2026-12-25 23:51:57 +08:00（UTC 15:51:57Z） |
| 前序对照 | 006 现场快照 23:29:17 +08:00；007 首轮 23:38 左右（v403/PID 32380）；007 复核 23:51（v404/PID 35324） |
| 方式 | 只读 `Get-Item` / `Get-FileHash` / `Get-Content` / `Get-CimInstance` / `Get-ScheduledTask` / `icacls` |
| 原始记录 | `logs/02_windows_field_survey_007.log` |

## 2. 核心文件哈希与治理判定

| 文件 | 大小 | mtime (+08:00) | SHA-256 | 判定 |
|---|---:|---|---|---|
| `proxy_server.py` | 29,187 | 2026-12-21 21:37:48 | `4c73b0a0d54faf5def65c780e14e98269c83b2bd69539cf49ea16c09a91189d3` | 旧版未治理；与 004/005/006 旧版同哈希；治理关键字命中 **0** |
| `store_rules.json` | 1,089 | 2026-12-25 23:50:11 | `15ebfc85de43f03edf5c76dafe08fb54ae872669dddbb4c0cad2f8e1838e1bd8` | 指向 `apk/MG4X-AmapCar-0.5.4-v404-cluster.apk`；缺 `candidate_id`/`apk_sha256`/`authorization_path` |
| `proxy.log` | 347,934 | 2026-12-25 23:51:21 | `6fc9a74d2d2b158531d2f52896a0d5943f4774f54ef3c16cc79cf4b50bbf45fa` | 3,231 行；含 RC1/RC2 实际投递记录与持续服务记录 |

- 治理文件存在性：`release_manifest.json=False`、`injector_audit.jsonl=False`、`trust=False`。
- `proxy_server.py` 中 `candidate_id|trust_policy|remote_anchor|release_authorization|governance` 命中 0 行，确认未接入 005/006/007 治理。
- 现场 `store_rules.json` 键集合仅 `_target_apk, apk_path, apk_size, patch, serve`；2 条 serve 规则均指向 `MG4X-AmapCar-0.5.4-v404-cluster.apk`，serve 主机为 `prod-dp-public-es33.oss-cn-shanghai.aliyuncs.com` 与 `prod-dp-public-es33-tos.z-onesoft.com`。

## 3. RC1/RC2/RC3 与未授权 APK 投递证据

`proxy.log` 3,231 行中匹配 `mg4x-copilot-2.0.0-rc[123].apk` 的记录：

- **RC1**：`19:45:39`、`19:46:00` 启动 APK；`19:46:33` patch；`19:46:34` serve 命中 2 次，目标 `mg4x-copilot-2.0.0-rc1.apk`（59,180,960 bytes）。
- **RC2（QUARANTINED）**：`19:56:09` 启动 APK；`19:56:40` patch；`19:56:41` serve 命中 **2 次**，目标 `mg4x-copilot-2.0.0-rc2.apk`（59,257,992 bytes）。现场 APK 文件 SHA-256 `1350531220597183f3e01d543f3592e17878edf4e99383294bf95f5ab70e9565`，与 005/006 隔离记录一致。
- **RC3（QUARANTINED）**：`20:05:25` 启动 APK（59,262,088 bytes；现场文件 SHA-256 `054cca8f5f9781179a8b72aa97fc90fcf4d19b0cb4fd920c93685fa4c122d6a6`）；当前日志中 **无 RC3 serve 命中行**（仅 1 条 APK 路径记录）。
- 现场 APK 目录同时存有大量其他 APK（AmapCar、Launcher、音乐/地图/微信/ADB/诊断 APK 等）；旧注入器没有任何候选白名单/签名授权约束。

## 4. 进程、任务与动态活动

- 2026-12-25 23:51:57 活跃进程：`PID=35324`，`python.exe`，父 PID 1556，命令行 `"C:\Users\29436\AppData\Local\Programs\Python\Python312\python.exe" proxy_server.py`，创建时间 `23:50:18`。
- 计划任务 `\MG4APKProxy`：State=Running，LastRunTime `2026-12-25 23:50:18`，LastTaskResult `267009`，Action 为 Python312 `proxy_server.py`，WorkingDirectory `C:\Users\29436\MG4-APK-Injector`。
- **现场在 007 调查窗口内持续被外部流程修改**：
  - 23:38：`store_rules.json` SHA-256 `7d8b6c995bd6ed06774c8e924938b69f605a4f2794f8f1d62376c00f6bb6528c`，AmapCar v403，PID 32380，日志 345,403 bytes/3,206 行；
  - 23:51：`store_rules.json` SHA-256 `15ebfc85...`，AmapCar v404，PID 35324，日志 347,934 bytes/3,231 行；
  - 最近 15 分钟变更含 `apk\MG4X-AmapCar-0.5.4-v404-cluster.apk`、`store_rules.json`、`store_rules.json.bak-before-amapcar-v404-20261225`、`detail_dump.json`、`proxy.log`。
- 说明存在外部/既有自动化脚本持续执行"换包 → 改规则 → 杀进程重启 → 日志投递"闭环；具体执行主体本轮未进一步追踪（未获授权）。

## 5. 无授权改写/重启脚本

顶层 `*.py/*.ps1` 枚举含：
- `update_rules.py`（1,036 bytes，SHA-256 `18b0575f79dec20e6803e1acf82db23b474d8fb21802b35a0a6f8055aa403fd8`）：直接操作 `store_rules.json`。
- `restart_proxy.ps1`（1,230 bytes，SHA-256 `abd71f9517ce081113e149df7f486a055c327dcffae122e95f34447a34fc0c94`）：查找并 `Stop-Process -Force` 所有 `proxy_server.py` 进程后 `Start-Process` 重启。
- `start_proxy_task.ps1`（987 bytes，SHA-256 `152524fd98951aa6d7d300748978a5c7782ac90731a8e73500fb5cdfcf67b090`）：杀进程并 `Register-ScheduledTask -Force` 注册/启动 `MG4APKProxy`。
- `setup.ps1`（10,022 bytes，SHA-256 `907cdd92f043541161cd21048594b2f2347d486efc60aa7ad1105f05cca6833a`）：含 hosts 修改、规则处理等。
- `switch_doubao.py`、`switch_inspector.py`、`switch_mdprobe22.ps1`、`switch_weixin*.py`、`switch_yecai.py`、`switch-link32.ps1`、`dl-v21*.ps1`、`selftest.py` 等。

这些脚本均无签名授权、无审批、无治理审计、无规则前后哈希记录；且均对 `CodexSandboxUsers` 等组可 Modify。

## 6. ACL 与 `certs\keys` 元数据风险

- `icacls` 结果显示：现场目录、`proxy_server.py`、`store_rules.json`、`proxy.log`、`update_rules.py`、`restart_proxy.ps1`、`certs`、`certs\keys` 均继承：
  - `YI\CodexSandboxUsers:(I)(OI)(CI)(M)`
  - `S-1-5-21-1747393165-3851474344-2974873486-1957477849:(I)(OI)(CI)(M)`
  - `BUILTIN\Administrators:(I)(OI)(CI)(F)`
  - `NT AUTHORITY\SYSTEM:(I)(OI)(CI)(F)`
  - `YI\29436:(I)(OI)(CI)(F)`
- `certs\keys` 仅做目录元数据枚举，**未读取文件内容、未计算文件哈希**：
  - `_recovery.json` 5,682 bytes（2026-11-10 08:05:20）
  - `_secrets.json` 1,307 bytes（2026-11-10 08:05:20）
  - 8 个 306-byte `.key.pem`：`EM_DV_TLS_CA___G3B__aaa.key.pem`、`EM_DV_TLS_CA___G3C__aaa.key.pem`、`EM_EV_TLS_CA___G3B__aaa.key.pem`、`EM_EV_TLS_CA___G3C__aaa.key.pem`、`EM_OV_CS_CA___G3B__aaa.key.pem`、`EM_OV_CS_CA___G3C__aaa.key.pem`、`EM_OV_TLS_CA___G3B__aaa.key.pem`、`EM_OV_TLS_CA___G3C__aaa.key.pem`，mtime 均为 2026-11-10 08:05:20。
- 文件名提示 TLS CA 相关密钥，但按约束未读内容，无法确认是否有效、用途、对应服务、是否仍被使用；**不能**将其与 APK 发布签名密钥混同，也不能把"未读"表述为"无风险"。明文私钥 + 宽 Modify ACL + 同目录 `_secrets.json`/`_recovery.json` + 现场活跃外部脚本已构成高风险，详见 `06_Field_ACL_and_PrivateKey_Risk_Review_007.md`。

## 7. 结论

- 只读调查 **PASS**：已覆盖关键文件/规则/日志/进程/任务/脚本/ACL/密钥元数据及动态变化。
- 现场治理 **FAIL（P0）**：仍是未治理旧版；无 manifest/audit/trust；规则缺 candidate/APK 哈希/授权路径；历史实际投递 RC2 两次；调查期间持续被外部流程换包/改规则/重启；宽 ACL、无授权脚本、明文 TLS 密钥风险未治理。
- 007 未向现场写入/部署/覆盖任何内容。现场状态随时可能继续变化；任何后续治理须先由用户明确授权，并先隔离外部自动化流程。