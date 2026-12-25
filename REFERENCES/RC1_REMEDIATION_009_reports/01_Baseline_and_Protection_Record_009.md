# A. 009 总报告与基线保护记录

- 生成时间：2026-12-26（UTC+8）
- 阶段：`MG4X-RC1-REMEDIATION-009`（只读调查 + 证据整理 + 独立目录隔离验证 + 独立分支代码审查 + 治理设计）
- 交付根目录：`/home/user/Doubao/chats/38461947471314178/RC1_REMEDIATION_009/`
- 009 工作树：`/home/user/Doubao/chats/38461947471314178/MG4X-NavVoice-Lab-wt/remediation009/`

## 1. 冻结基线核验（`logs/01_baseline.log`）

| 项 | 期望值 | 009 核验结果 | 状态 |
|---|---|---|---|
| RC1 tag `v2.0.0-rc1` | `c591455aeb0f6362a4360c93101017e9e83bb735` | `c591455aeb0f6362a4360c93101017e9e83bb735` | PASS |
| RC1 APK 副本 1 | `bf2c7fe9db3b6d8e4a67f8967f8c59612029534a8b51b3f9b625b1692dd4f1e6` | `COPILOT_RC_DELIVERY/APK/MG4X-AI-Copilot-2.0.0-rc1.apk` 同值 | PASS |
| RC1 APK 副本 2 | 同上 | `COPILOT_RC_DELIVERY/project/dist/MG4X-AI-Copilot-2.0.0-rc1.apk` 同值 | PASS |
| RC1 APK 副本 3 | 同上 | `MG4X-NavVoice-Lab/dist/MG4X-AI-Copilot-2.0.0-rc1.apk` 同值 | PASS |
| 005 分支 commit | `d2d496c62e7e53bcc60aa769e40d3b454fa8e366` | 同值 | PASS |
| 006 分支 commit | `d834abc3911d11b6b1ef07b07285720f7cc302ba` | 同值 | PASS |
| 007 分支 commit | `86073c09401e4bbe814446228aab24a7a438d6fa` | 同值 | PASS |
| 008 分支 commit | `2912dd9859d7df395e2cdb593101e3c922fc46c5` | 同值 | PASS |
| 007 证据包 SHA-256 | `4071e38079c12ebc1d8a91418c6c0ddec073be3a897f16661643eb98b339c260` | `RC1_REMEDIATION_007_Evidence.zip` 同值 | PASS |
| 008 证据包 SHA-256 | `2723ebb03ea4bdf07ae39f6da04ee25e3cb85df2ae2440f929cd7a3fe4ee2c23` | `RC1_REMEDIATION_008_Evidence.zip` 同值 | PASS |
| 008 完成/停止状态 | 008 未授权 009、未启动 | 008 报告与证据包只读引用，未改 | PASS |
| 009 分支 | 新建 `feature/rc1-remediation-009`，基于 008 commit | 分支 HEAD 最终为 `8bf1158940279ab49d2ab1c9afd22c3c95bbeeae`；父 `2912dd9859d7df395e2cdb593101e3c922fc46c5` | PASS |
| RC2/RC3 状态 | 继续 QUARANTINED | manifest 与现场副本哈希未变；009 未运行/投递/复制 | PASS |
| Launcher 5.2 / Control 1.36 | 不修改 | 009 未改相关源码/构建 | PASS |

> 注：`logs/01_baseline.log` 中首次 RC1 APK glob 未匹配曾输出空串 SHA-256，随后按正确文件名重新计算三份副本并全部匹配；以“RC1 APK copies (correct filenames)”段落为准。

## 2. 009 分支与提交

| 项 | 值 |
|---|---|
| 分支 | `feature/rc1-remediation-009` |
| 基线父提交 | `2912dd9859d7df395e2cdb593101e3c922fc46c5`（008 commit，未改） |
| 009 HEAD commit | `8bf1158940279ab49d2ab1c9afd22c3c95bbeeae` |
| 提交信息 | `test(rc1-remediation-009): add isolated SSH/change-control validation harness` |
| 变更文件 | 仅 `release-pipeline/tests/change_control_validation_009.py`（新增 638 行；测试/隔离验证工具，未改生产代码、未改 RC1/005/006/007/008） |
| 工作树状态 | clean（`git status --short --branch` 仅 `## feature/rc1-remediation-009`） |
| 合并状态 | 未合并到任何分支；未触碰 RC1 tag/commit/APK；未生成 RC4 |

## 3. 保护范围执行记录

### 3.1 未修改项（逐项确认）

- RC1 tag、commit、APK、冻结源码及 `SHA256SUMS`：未修改。009 仅对 RC1 APK 做只读 `sha256sum` 核验。
- 005、006、007、008 分支：未修改、未合并、未覆盖；git rev-parse 与 008 基线一致。
- Launcher 5.2 / Control 1.36：未修改。
- Windows 现场目录 `C:\Users\29436\MG4-APK-Injector`：未写入、未改文件、未改 ACL、未替换 `proxy_server.py`、未改 `store_rules.json`、未改计划任务 `MG4APKProxy`、未启停服务/进程。
- 现场 `sshd_config`、`authorized_keys`、`administrators_authorized_keys`：未修改、未撤销公钥、未改 SSH 服务；未连接生产 muse 执行测试命令；未改 Tailscale。
- 私钥：未读取、未导出、未复制、未删除、未替换、未轮换、未运行 openssl 内容检查、未计算私钥/秘密文件 SHA-256；未改 TLS 配置。
- 未接入生产 HSM/KMS；未执行生产 WORM 写入；未配置生产签名密钥；未发布 APK；未生成 RC4；未测试 RC2/RC3；未做 ARM64/MG4X 8155P/车辆控制。

### 3.2 Windows 只读采集边界

- 采集目标目录（Windows 新建、仅写证据）：`C:\Users\29436\MG4X-009-ReadOnlyEvidence\snapshot_20261226_005237`（58 文件）。
- 传输包：`evidence/windows_readonly/MG4X-009-windows-readonly-evidence.zip`（189,527B；SHA-256 `D06D4879744DCDFA3CED5A217D3F73F1A7DE364C286801BCA8E040CFE382B49B`；上传 URL `https://aka.doubaocdn.com/s/7hhXx2zqwz`；`logs/02_windows_evidence_download.log` 校验一致）。
- 解压目录：`evidence/windows_readonly/snapshot_20261226_005237/`；未覆盖或修改 008 快照 `RC1_REMEDIATION_008/evidence/windows_readonly/snapshot_20261226_002707/`。
- 采集命令/时间/对象/结果：`logs/01_baseline.log`、`logs/02_windows_evidence_download.log` 及原始快照内 `00_009_collection_log.txt`（Windows 采集日志）。
- 采集期间现场仍在变化：`store_rules.json` 在 008 快照后继续 v407→v408→v409；00:45–00:51 记录到客户端两次完整下载 v409；快照后 00:54:30–00:56:06 仍有 8 次 Accepted SSH。快照是某个时点的只读切片，不是现场冻结状态。
- 采集未请求现场 serve 地址（`100.69.50.55:443` / `192.168.137.1:443`）；未触发服务/任务/进程；仅读取既有日志、任务 XML、进程/网络/ACL/元数据；未读取私钥/秘密文件内容、未哈希私钥；`administrators_authorized_keys` 读取被拒并如实记录为 BLOCKED。
- 当前现场状态（快照后未再变更或触碰）：`proxy_server.py` 仍为旧版 `4C73B0A0...89D3`；规则 v409；当前 APK v409 `3B68D6A7...2B3A`；`MG4APKProxy` Running，python PID 43988；旧注入器无授权验证是已证实未授权路径；现场宽 ACL 未整改。

### 3.3 证据完整性约定

- `logs/03_isolated_validation_009.log`：隔离测试 12/12 SIMULATED PASS。
- `logs/04_existing_governance_tests_009.log`：既有治理测试 `Ran 43 tests in 2.798s OK`（存在 ResourceWarning，不影响结果）。
- `logs/05_runtime_policy_probe_009.log` + `evidence/probes/runtime_policy_probe_009.json`：只读探针 3 项残余缺陷。
- `logs/06_build_analysis_009.log`：归一化分析 JSON 生成记录（`evidence/analysis/` 7 个文件）。
- 最终证据包 zip 与 SHA-256 清单见 K 报告 `11_Evidence_Package_SHA256_Git_State_009.md` 及外部 `.sha256`。

## 4. 基线保护结论

**PASS（基线保护）**：RC1、005–008、007/008 证据包和现场保护边界均未被 009 修改；009 仅新增独立分支测试工具与独立工作目录内报告/证据/日志/隔离测试产物。**FAIL（现场治理）**：现场旧注入器、宽 ACL、SSH 暴露与未知 SID 均未整改；本阶段禁止整改，留待明确授权。