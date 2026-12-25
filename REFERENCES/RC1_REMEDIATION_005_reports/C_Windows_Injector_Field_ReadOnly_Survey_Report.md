# C. Windows 注入器现场只读调查报告（MG4X-RC1-REMEDIATION-005）

- **状态：只读调查完成；现场未被本轮修改、覆盖、重启或部署。**
- 调查环境：`client:582478:1470518639728419`（YI，Windows）
- 现场目录：`C:\Users\29436\MG4-APK-Injector`
- 快照时间：2026-12-25 22:58–22:59 +08:00；23:03:29 再次只读复核关键文件哈希，结果未变化
- 原始日志：`logs/50_windows_field_and_validation_evidence_005.log`、`logs/51_windows_field_readonly_detail_005.log`、`logs/58_windows_field_copilot_history_005.log`

## C-1. 现场文件与进程快照

| 项目 | 只读观测值 |
|---|---|
| `proxy_server.py` | SHA-256 `4c73b0a0d54faf5def65c780e14e98269c83b2bd69539cf49ea16c09a91189d3`；29187 bytes；mtime 2026-12-21 21:37:48；与 004 记录的原始未治理副本字节级一致（004 原始副本哈希同值） |
| 治理标记扫描 | `proxy_server.py` 中 `governance` / `release_manifest` / `injector_audit` / `candidate_id` 命中均为 0 → 现场是未治理旧版 |
| `store_rules.json` | SHA-256 `55b13283fa781db215366687bd3e8b2085fdcef28c92a333b7825f14caddf116`；1615 bytes；mtime 2026-12-25 22:38:22；无 `candidate_id`、`rules_version`、`apk_sha256`、`authorization_id` 字段 |
| 当前规则目标 | `apk/MG4X-AmapCar-0.4.1-v3831-keyinput.apk`；71466408 bytes；SHA-256 `c0ec1be012862a195342cc2d19747a1c7af2af91d31d20bf1a87adf9a079e93c`；包 `com.mg4x.amapcar`，versionCode 5，versionName `0.4.1-v3831-keyinput` |
| 缺失治理文件 | 现场 `release_manifest.json`、`injector_audit.jsonl`、`trust` 目录均不存在；`bak-governed-*` 数量 0 |
| 当前进程 | `python.exe proxy_server.py`，PID `6412`，进程创建时间 2026-12-25 22:43:44 |
| 计划任务 | `MG4APKProxy` 状态 Running |
| `proxy.log` | SHA-256 `7b17fa568af8de81baaa91ef18665388028a073978f6008aa235eb08e5e4457b`；325849 bytes；mtime 2026-12-25 22:44:41 |

## C-2. 现场实际投递历史（只读证据）

`proxy.log` 保留历史 Copilot 投递行（原始行号见 `logs/58_windows_field_copilot_history_005.log`）：

- 19:45:39 / 19:46:00 启动指向 `mg4x-copilot-2.0.0-rc1.apk`；19:46:33 patch 把 `com.thepaper.carplay.gwm` 1.0.4 改写为 `com.mg4x.copilot` 2.0.0-rc1；19:46:34 两次 serve `mg4x-copilot-2.0.0-rc1.apk`（59180960 bytes）。
- 19:56:09 启动指向 `mg4x-copilot-2.0.0-rc2.apk`；19:56:40 patch 改写为 `2.0.0-rc2`；19:56:41 两次 serve `mg4x-copilot-2.0.0-rc2.apk`（59257992 bytes）。**被隔离的 RC2 曾在现场被实际投递。**
- 20:05:25 启动指向 `mg4x-copilot-2.0.0-rc3.apk`；后续日志显示 22:24 起切换为 AmapCar 0.4.0，22:43 指向 AmapCar 0.4.1；22:44:40 两次 serve `MG4X-AmapCar-0.4.1-v3831-keyinput.apk`（71466408 bytes）。
- 现场 `proxy.log` 未见对治理版、签名授权、SHA-256 校验或审计链的任何记录。

历史备份：

- `store_rules.json.bak-before-copilot-rc1-20261225`（1500 bytes）
- `store_rules.json.bak-before-copilot-rc2-20261225`（1559 bytes）
- `store_rules.json.bak-before-copilot-rc3-20261225`（1557 bytes）
- 备份均为无 candidate/hash/authorization 字段的原始规则；未发现 `bak-governed-*`。

## C-3. 现场 APK 哈希

| 文件 | 大小 | SHA-256 |
|---|---:|---|
| `apk/mg4x-copilot-2.0.0-rc1.apk` | 59180960 | `bf2c7fe9db3b6d8e4a67f8967f8c59612029534a8b51b3f9b625b1692dd4f1e6`（与冻结 RC1 基线一致） |
| `apk/mg4x-copilot-2.0.0-rc2.apk` | 59257992 | `1350531220597183f3e01d543f3592e17878edf4e99383294bf95f5ab70e9565`（与 RC2 QUARANTINED 记录一致） |
| `apk/mg4x-copilot-2.0.0-rc3.apk` | 59262088 | `054cca8f5f9781179a8b72aa97fc90fcf4d19b0cb4fd920c93685fa4c122d6a6`（与 RC3 QUARANTINED 记录一致） |
| `apk/MG4X-AmapCar-0.4.1-v3831-keyinput.apk` | 71466408 | `c0ec1be012862a195342cc2d19747a1c7af2af91d31d20bf1a87adf9a079e93c`（当前规则服务目标，第三方/非 Copilot 包） |

现场还存在既有 HTTPS MITM 证书/私钥目录 `pki`/`certs`（非 APK 发布签名密钥）；本轮未读取内容、未修改。

## C-4. 现场与 004 记录对比

- 004 时现场进程为 PID `7548`、规则指向高德 Auto `amap-auto-9.5.0.600013.apk`、`store_rules.json` 838 bytes、哈希 `c9c908...37a4`；005 快照中这些均已变化（PID 6412、AmapCar 0.4.1、规则 1615 bytes、哈希 `55b132...f116`）。
- 但**现场 `proxy_server.py` 未变**（仍与原始未治理副本字节级一致），且仍无 manifest/audit/trust；说明现场使用的仍是未治理旧版代理，只是运维/用户手动切换了 `store_rules.json` 与 APK。
- 结论：004 遗留 R1 **在现场仍未闭环**（代码治理已实现并在隔离目录验证，但现场部署尚未执行，本轮禁止覆盖现场）；这是一项 P0 发布链治理阻塞，需要在后续授权下按 D/A 报告方案备份、部署、重启与验证。

## C-5. 本轮只读边界确认

- 本轮未在 `C:\Users\29436\MG4-APK-Injector` 内执行写入、重命名、删除、启动/停止进程或修改规则。
- 新增的 `windows_005_field_copilot_history.log` 写入用户临时目录 `C:\Users\29436\AppData\Local\Temp\` 并回传 VM；隔离实例验证只在 `C:\Users\29436\MG4X-Injector-005-Validation` 进行。
- 两次只读复核（22:58–22:59 与 23:03:29）中 `proxy_server.py`、`store_rules.json` 哈希和 mtime 一致；`proxy.log` 未见本轮新增服务行（mtime 停在 22:44:41）。

## C-6. 证据

- `logs/50_windows_field_and_validation_evidence_005.log`
- `logs/51_windows_field_readonly_detail_005.log`
- `logs/58_windows_field_copilot_history_005.log`
- 004 对照：`RC1_REMEDIATION_004/reports/G_Injector_Repo_vs_Field_Diff_Report.md`、`logs/50_windows_injector_readonly.log`