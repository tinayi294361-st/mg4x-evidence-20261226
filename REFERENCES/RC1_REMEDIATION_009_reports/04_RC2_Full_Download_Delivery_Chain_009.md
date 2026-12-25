# D. 历史 RC2 完整下载与投递责任链报告

- 生成时间：2026-12-26（UTC+8）
- 调查性质：仅基于已有 009 只读快照与 008 冻结证据复核；**未请求现场 serve 地址，未重新下载/投递/运行/复制 RC2 或 RC3**。
- 主要证据：`evidence/windows_readonly/snapshot_20261226_005237/48_proxy_log_snapshot_0055.log`（3,406 行，365,938B，SHA-256 `CAC9ADBEAF49AADDEA935D6D8DCB9590115E7E06EE0E3F8534A0F5FD312C7146`）、`31_apk_hashes_009.json`、`30_second_pass_state.json`、`35/60` OpenSSH 事件、`51_proxy_server_static_scan.txt`、`55_proxy_server_snapshot.py`、`evidence/analysis/proxy_serve_events_009.json`。

## 1. 结论先行

| 断言 | 结论 | 状态 | 依据 |
|---|---|---|---|
| 2026-12-25 19:56:41 存在两次 serve 规则命中 | 确认 | **PASS** | proxy.log L2753、L2757 |
| 一次 1 字节 Range 0-0 探测完成 | 确认 | **PASS** | L2752–L2755：`okhttp/3.14.9` → `投递完成 1 bytes (206, Range 0-0)` |
| 一次 59,257,992 字节完整载荷传输完成 | 确认 | **PASS** | L2756–L2768：`OkDownload/1.0.7` → `投递完成 59257992 bytes (206, Range 0-59257991)`，19:56:43 |
| APK 身份与 RC2 候选包对应 | APK 文件大小 + SHA-256 与 manifest/007/008 记录一致；proxy 日志本身不计算 SHA | **PASS**（文件身份）；**UNKNOWN**（日志未自带内容哈希） | `31_apk_hashes_009.json`：`mg4x-copilot-2.0.0-rc2.apk` 59,257,992B，SHA-256 `1350531220597183f3e01d543f3592e17878edf4e99383294bf95f5ab70e9565`；manifest `RC2-QUARANTINED` 同值 |
| 当时存在发布授权验证 | 不存在 | **FAIL** | 旧 `proxy_server.py` 静态扫描无 release/authorization/audit/governance 关键字；`Rules` 只含 serve/patch；现场无 `release_manifest.json` |
| 当时存在审计主体记录 | 不存在 | **FAIL** | 仅明文 `proxy.log`，只记录 URL、UA、规则命中、字节进度；不记录客户端 IP、进程 PID、授权主体、签名/哈希链 |
| 实际安装 | 未证实 | **UNKNOWN** | proxy.log 只证明服务端发送字节；无安装侧日志/设备取证 |
| 实际运行 | 未证实；RC2 保持隔离未运行 | **UNKNOWN** | 009 未执行/测试 RC2；无运行日志 |
| 具体执行主体（下载端/投递端） | 无法确认 | **UNKNOWN** | 无客户端 IP/PID；历史 proxy PID 日志未记录；附近 SSH 仅 B 级时间关联 |
| 其他未知投递事件 | 日志窗口内 294 次 serve 命中可列；窗口前与其他路径不可排除 | **UNKNOWN** | 日志起点 2026-12-21 21:02:30；无安全审计 |
| 其他未经授权 APK 投递路径 | 存在（旧注入器设计 + 宽 ACL） | **FAIL（未授权路径存在）** | 旧 proxy 不对 serve 做授权校验；任何可改写 `apk`/rules 的 ACL 主体可影响下一次请求 |

## 2. RC2 精确时间线与日志原文证据

| 时间（+08:00） | 行号 | 事件 | 证据等级 |
|---|---:|---|---|
| 19:56:09 | L2744 | `代理已启动: https://192.168.137.1:443 (单 SSLContext, 多 SAN)` | A |
| 19:56:09 | L2745 | `serve 规则 2 条 / patch 规则 1 条` | A |
| 19:56:09 | L2746 | `APK: C:\Users\29436\MG4-APK-Injector\apk\mg4x-copilot-2.0.0-rc2.apk` | A |
| 19:56:39 | L2748 | `POST prod-r-platform.z-onesoft.com/eco/ippf/appMarket/vehicle/app/detail UA=okhttp/3.14.9` | A |
| 19:56:40 | L2750 | patch 改写 6 字段：`data.appName: 澎湃新闻→MG4X AI Copilot`、`appVersionCode 1040→20002`、`appPackage com.thepaper.carplay.gwm→com.mg4x.copilot`、`appVersionName 1.0.4→2.0.0-rc2` 等 | A |
| 19:56:41 | L2752 | `GET prod-dp-public-es33-tos.z-onesoft.com/ecology/ecofile-3e9a865de0364c5b90c4769b06d23ff0.apk UA=okhttp/3.14.9` | A |
| 19:56:41 | L2753 | `[serve] 规则命中 ... -> 本地 APK mg4x-copilot-2.0.0-rc2.apk (59257992 bytes)` | A |
| 19:56:41 | L2754–2755 | `投递进度 1/1 bytes (100%)`；`投递完成 1 bytes (206 部分内容, Range 0-0)` | A |
| 19:56:41 | L2756 | 同 URL GET，`UA=OkDownload/1.0.7` | A |
| 19:56:41 | L2757 | 第二次 `[serve] 规则命中 ... -> 本地 APK mg4x-copilot-2.0.0-rc2.apk (59257992 bytes)` | A |
| 19:56:41–43 | L2758–2767 | 10%→100% 进度（每次约 6MB，10 个进度点） | A |
| 19:56:43 | L2768 | `投递完成 59257992 bytes (206 部分内容, Range 0-59257991)` | A |

**日志边界**：`proxy.log` 不记录客户端 IP、远端请求连接来源地址、进程 PID、规则授权签名/授权主体，也不计算文件哈希；因此不能从日志得出下载端设备、安装或运行。UA `okhttp/3.14.9` 与 `OkDownload/1.0.7` 只是客户端库/下载器名称，不是主体身份。

**APK 现场元数据（只读）**：文件名 `mg4x-copilot-2.0.0-rc2.apk`，59,257,992B，mtime `2026-12-25 19:55:29.906`，SHA-256 `1350531220597183f3e01d543f3592e17878edf4e99383294bf95f5ab70e9565`。该 APK 的 producer/state 在 007/008 manifest 中为 `RC2-QUARANTINED`，签名证书 `CN=probe`，009 未读取/执行其内容。

## 3. 授权验证与审计检查（直接静态证据）

- `51_proxy_server_static_scan.txt`：全文仅命中 `ctx.check_hostname=False`（264）、`ctx.verify_mode=ssl.CERT_NONE`（265）、`import hashlib`（636）、`hashlib.sha256(path.encode())`（639，用于临时文件名），**无** `release`、`authorization`、`audit`、`governance`、`trust` 关键字。
- `55_proxy_server_snapshot.py`：`Rules.__init__(path)` 只 `json.load` 读取 `serve`/`patch`/`apk_path`；`do_serve` 直接 `os.path.exists`、`os.path.getsize`、`open(apk,"rb")` 发送；没有签名验证、manifest candidate 检查、SHA-256 比对、授权有效期检查或审计事件记录。
- 现场文件列表与 manifest-like 搜索：仅 `_recovery.json`、`_secrets.json`，无 `release_manifest.json`；现场规则为 v409 仍无 candidate/authorization 字段（旧版格式）。
- **授权验证 = FAIL（不存在）**；**主体审计 = FAIL（不存在）**。

## 4. 与 RC2 时间相邻的 SSH 事件（仅 B 级）

| 时间 | 事件 | 等级 |
|---|---|---|
| 19:55:29.906 | RC2 APK mtime（文件已落盘） | A |
| 19:55:36.305 / 19:55:46.395 / 19:55:55.195 / 19:56:03.592 / 19:56:20.706 | 5 次 Accepted publickey（29436 / 100.101.178.3 / `Hv0w...`） | A（登录）/ B（与 RC2 相邻） |
| 19:56:09 | proxy 重启加载 RC2 | A |
| 19:56:41–43 | 1B 探测 + 59,257,992B 完整传输 | A |

**不能写成因果**：SSH 登录在 RC2 下载前后均有发生（窗口内共 5 次），但 proxy.log 不知道请求由谁发起；下载端 UA 表明是 HTTP 客户端 okhttp/OkDownload，可能是车机/客户端应用自动下载，不是 SSH 会话直接执行 `curl` 的证据。执行主体 UNKNOWN。

## 5. 其他投递事件与未知路径

- **窗口内全日志统计**（`evidence/analysis/proxy_serve_events_009.json`）：
  - 日志首行 2026-12-21 21:02:30，末行 2026-12-26 00:51:55；总行 3,406。
  - serve 规则命中 **294** 次；投递完成 **269** 次（1 字节 Range 探测 **135** 次，完整下载 **134** 次；无其他大小）；唯一本地 APK **85** 个。
  - 包含 AmapCar v383–v409、Launcher/Control/探针/构建、第三方 APK（qishui-music、amap-auto、douyin、qqmusic、netease、kugou、baidu、weixin 等）以及 RC1、RC2；均由旧 proxy 无发布授权/无审计主体地 serve。
  - RC2 3 个日志点（加载、2 次命中/完成）；RC3 加载一次（L2771 20:05:25）但 0 次 serve 命中。
- **其他未知投递（UNKNOWN）**：日志起点前（2026-12-21 21:02:30 之前）的投递无日志；`proxy.log` 只有明文追加，无完整性链，不能排除删除/改写；系统无 Security 4663/4624/PowerShell 对象审计。无法确认其他未记录投递事件。
- **其他未经授权 APK 投递路径（存在，FAIL）**：
  1. 旧 proxy 的 `do_serve` 只按 rules 路径打开 APK 发送，无授权校验；任何能写 `apk\` 或 `store_rules.json` 的主体（`29436`、Administrators、SYSTEM、`CodexSandboxUsers`、未知 SID）均可造成未授权投递；改写当前 v409 APK 文件内容时无需重启即可在下一次请求被 serve（代码静态推导；**现场未实施测试**）。
  2. `store_rules.json` 被改写后需重启 `MG4APKProxy` 才加载新规则；`29436` 在 switch409 中 `schtasks /End`、`/Run` 时间关联成功，其他主体非管理员 RPC 控制能力 NOT_TESTED。
  3. 现场缺少 `release_manifest.json`，无法以 manifest 授权状态阻断。
- **本阶段边界**：009 未请求 `https://100.69.50.55/...` 或现场 serve URL，未下载 RC2/RC3，未验证安装/运行；`RC2/RC3` 保持 QUARANTINED。

## 6. 责任链矩阵

| 环节 | 009 可证实内容 | 责任主体/状态 |
|---|---|---|
| 谁把 RC2 APK 放入现场 `apk\` | 文件 mtime 19:55:29.906；无创建操作日志/命令正文关联 | **UNKNOWN** |
| 谁在 19:56:09 重启 proxy 加载 RC2 | proxy.log 记录启动；历史 python PID、父进程、任务 LastRun 未记录 | **UNKNOWN**（历史 PID/执行者） |
| 谁发起 19:56:41 两次请求 | 远端 URL + UA `okhttp/3.14.9` / `OkDownload/1.0.7`；proxy.log 不记录客户端 IP | **UNKNOWN** |
| 谁执行了 serve | 旧 `proxy_server.py` 在 port 443 服务；历史 PID 未记录 | **UNKNOWN（具体 PID/进程）** |
| 谁授权 | 无授权机制；不是“授权者 unknown”，而是**未授权验证（FAIL）** | **FAIL（控制缺失）** |
| 谁审计 | 仅 proxy.log 明文日志；无主体审计 | **FAIL（审计缺失）** |
| 是否安装/运行 | 无安装/运行日志，仅完整下载 | **UNKNOWN / NOT_TESTED** |
| 是否再次投递/测试 | 009 未重新投递/下载/运行/复制 RC2/RC3 | **PASS（保护）** |

## 7. 总结

- **已证实（A）**：19:56:41 两次 serve 命中；1 字节探测 + 59,257,992 字节完整下载；文件大小/哈希与 RC2 QUARANTINED 候选包一致；旧 proxy 无授权验证、无主体审计、无每请求 SHA。
- **时间关联（B）**：RC2 落盘/重启/下载窗口与 5 次同一 SSH 主体登录时间相邻，但无会话/命令/客户端 IP 因果证据。
- **UNKNOWN**：下载端设备/操作者、历史 proxy PID、精确安装与运行状态、日志窗口外与其他投递事件、APK 首次放入现场的写入者。
- **FAIL**：当时发布授权验证不存在、审计主体不存在；旧 proxy + 宽 ACL 仍构成未授权投递路径（本阶段禁止整改）。