# B. Windows 现场只读调查报告（006 时段）

**状态：只读调查 PASS；现场治理状态 FAIL（P0 未关闭）**  
**边界：006 未修改、未覆盖、未部署现场旧注入器；隔离实例验证通过不代表现场已治理。**

## B-1 调查元数据

| 项 | 值 |
|---|---|
| 主机 / 用户 | 主机 `YI`，用户 `yi\29436`（会话账户 `29436`） |
| 现场路径 | `C:\Users\29436\MG4-APK-Injector` |
| 首次调查时间 | 2026-12-25T23:27:26+08:00（UTC 15:27:26Z） |
| 最终快照时间 | 2026-12-25T23:29:17+08:00 |
| 调查方式 | PowerShell 只读枚举/哈希/进程/服务/计划任务/ACL，无写入 |
| 原始日志 | `logs/40_windows_006_field_survey.log`（95,895 bytes，742 行）、`logs/41_windows_006_delivery_summary.log`、`logs/45_windows_006_field_final_snapshot.log` |

## B-2 关键文件哈希与版本状态

| 文件 | 大小 | mtime (+08:00) | SHA-256 | 治理判定 |
|---|---:|---|---|---|
| `proxy_server.py` | 29,187 | 2026-12-21T21:37:48 | `4c73b0a0d54faf5def65c780e14e98269c83b2bd69539cf49ea16c09a91189d3` | 旧版未治理（与 004/005 旧版同一哈希） |
| `store_rules.json` | 1,075 | 2026-12-25T23:22:25 | `eb8c7aefed47ab5cfa05cd83fbea4b207a1b3e4594df5748e6d91e4922be7e32` | 缺 `candidate_id`/`apk_sha256`/`authorization_path`；指向 `apk/MG4X-AmapCar-0.5.2-v402-cluster.apk` |
| `proxy.log` | 340,664 | 2026-12-25T23:23:13 | `95881a273289f171e349fcca87fa908f62694af4b080fbad4aff93aa7b9f14f6` | 含 RC1/RC2 实际投递记录（见 B-4） |
| `proxy_server.py.bak-dump` | 28,898 | 2026-12-21T21:37:48 | `d19caeb47be306f455f3962266f1eafeb08ad567250748880ae665e4887d1ab5` | 旧版备份 |
| `proxy_stderr.log` | 0 | 2026-12-25T22:43:18 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 空 |
| `proxy_stdout.log` | 301 | 2026-12-25T22:43:19 | `954e4b74102c6db3f64c628e160d80b1f8871f1b3217c1b9c4c05e8240479294` | 启动输出 |

- `proxy_server.py` 治理标记扫描：`release_manifest=0, authorization=0, AuditLog=0, candidate_id=0, release_authorization=0, governance=0, sha256=1, verify_for_serve=0, open_verified=0`。
- 其他现场 Python（`selftest.py`、`switch_doubao.py`、`switch_inspector.py`、`switch_weixin_1907.py`、`switch_weixin.py`、`switch_yecai.py`、`update_rules.py`）治理标记均为 0（仅部分含 `sha256`）。
- 现场不存在 `release_manifest.json`、`injector_audit.jsonl`、`trust/`、`bak-governed-*`；`governance_files_present=False`（最终快照）。
- 现场存在大量 `.bak-before-*` 规则备份（含 `copilot-rc1/rc2/rc3-20261225`、`amapcar-v383/v3831/v40/v401/v402`、`gaode-20261225`、`qqmusic-20261225` 等），说明现场长期由本机流程直接改写 `store_rules.json`。

## B-3 当前配置与规则文件

现场 `store_rules.json`（1,075 bytes）显示：
- `apk_path = apk/MG4X-AmapCar-0.5.2-v402-cluster.apk`（71,474,600 bytes）
- `_target_apk` 为 `MG4X AmapCar C 0.5.2-v402-cluster`（`com.mg4x.amapcar.cluster`）
- 含 patch 与 2 条 serve 规则
- **无** `candidate_id`、`apk_sha256`、`authorization_path`

按 006 治理版代码，此规则文件会在启动时报错 `store_rules.json missing explicit candidate_id`，即当前现场规则不可被治理版直接服务。

## B-4 RC2/RC3 与其他未授权 APK 投递记录

基于 `proxy.log` 只读统计（`logs/41_windows_006_delivery_summary.log`，日志 3,160 行）：
- **RC1**：`19:46:34` 规则命中本地 APK `mg4x-copilot-2.0.0-rc1.apk`（59,180,960 bytes），2 次命中（同一日志轮次重复记录）。RC1 文件 SHA-256 仍为基线 `bf2c7fe9...f1e6`。
- **RC2（QUARANTINED）**：`19:56:41` 规则命中本地 APK `mg4x-copilot-2.0.0-rc2.apk`（59,257,992 bytes），2 次命中。文件 SHA-256 `1350531220597183f3e01d543f3592e17878edf4e99383294bf95f5ab70e9565`，与隔离记录一致。
- **RC3（QUARANTINED）**：`20:05:25` 启动日志记录 APK 为 `mg4x-copilot-2.0.0-rc3.apk`；当前日志中 `rc3` 出现 1 次，**无** `规则命中 ... rc3` 投递命中行（`rc3_count_serve_hits=0`）。RC3 文件 SHA-256 `054cca8f5f9781179a8b72aa97fc90fcf4d19b0cb4fd920c93685fa4c122d6a6`。
- **其他未授权 APK 路径**：日志记录现场历史服务过数十个与 Copilot 无关的本地 APK（AmapCar 0.4.0/0.4.1/0.5.0/0.5.1/0.5.2、Launcher、音乐/地图/微信/ADB/诊断 APK 等），且现场不存在按候选/授权白名单限制的机制。现场有 `update_rules.py`（1,036 bytes，SHA `18b0575f...03fd8`）、`restart_proxy.ps1`（1,230 bytes，SHA `abd71f95...0c94`）、`start_proxy_task.ps1`（987 bytes，SHA `152524fd...b090`）、`setup.ps1`、`switch_*.py` 等脚本可直接改写 `store_rules.json`、杀进程并重启代理，**无签名授权、无人工审批、无审计、无规则前后哈希记录**。

## B-5 运行进程、服务依赖与自启动

- 活跃进程：`PID=42104`，`python.exe`，PPID `1556`，创建时间 `2026-12-25 23:22:31`，命令行 `"C:\Users\29436\AppData\Local\Programs\Python\Python312\python.exe" proxy_server.py`，工作目录现场，监听 `192.168.137.1:443`（`logs/40`、`logs/45`）。
- 计划任务：`\MG4APKProxy`，State=Running，Action 为 Python312 执行 `proxy_server.py`，WorkDir=`C:\Users\29436\MG4-APK-Injector`，Trigger `2027-12-25T23:14:51+08:00`，Principal `29436` Limited。
- 服务：无注入器专用 Windows 服务；仅有系统 `WinHttpAutoProxySvc`。
- 注册表 Run/Startup：无注入器自启动项（仅有 OneDrive、iKF Audio 等用户项）。

## B-6 现场动态性与 ACL 风险

- **现场在 006 调查期间被外部会话/本机流程持续修改**：调查开始时 `MG4X-AmapCar-0.5.3-v403-cluster.apk` 正在写入并被占用（初次 261,120 bytes，之后增至 522,240 bytes，mtime `23:27:38`）；`store_rules.json`/`proxy.log` mtime 为 23:22–23:23；`detail_dump.json`、`dl-v21*.ps1`、`proxy_stdout/stderr.log`、`restart_proxy.ps1` 等为 005 后新增/变更文件。隔离验证前后快照（23:28:27 前后）该三文件哈希未变，证明 006 验证脚本未写入现场，但现场本身处于活跃外部控制下。
- ACL：现场目录允许 `YI\CodexSandboxUsers`（Modify, Synchronize）、`S-1-5-21-1747393165-3851474344-2974873486-1957477849`（Modify, Synchronize）、`BUILTIN\Administrators`（FullControl）、`NT AUTHORITY\SYSTEM`（FullControl）、`YI\29436`（FullControl）。任一具备本机 Modify 权限的进程都可改写 `proxy_server.py`、`store_rules.json`、APK 与（未来）审计文件。
- 其他路径：除现场外仅存在 `C:\Users\29436\MG4X-Injector-005-Validation\...` 的 005 隔离副本，以及临时目录 `tmp3ipzyz_6\` 下 005 临时测试残留；未发现第二个现场注入器目录。桌面/下载目录存在大量用户 APK，属个人文件，本轮未动。

## B-7 结论与证据

- **只读调查：PASS**（路径、哈希、版本、运行状态、规则/日志、RC2/RC3 记录、其他 APK 路径、进程/服务依赖、ACL 均已记录）。
- **现场治理：FAIL**（P0）：现场仍为未治理旧版，缺 manifest/audit/trust/签名授权；当前规则缺 candidate_id/apk_sha256/authorization_path；历史已投递 RC2；现场存在无授权规则改写脚本、宽 ACL 与活跃外部写入。
- 006 **未部署/未覆盖**现场；迁移、回滚与部署风险详见 C 与 J。原始证据：`logs/40_windows_006_field_survey.log`、`logs/41_windows_006_delivery_summary.log`、`logs/45_windows_006_field_final_snapshot.log`、`evidence/windows006/`。
