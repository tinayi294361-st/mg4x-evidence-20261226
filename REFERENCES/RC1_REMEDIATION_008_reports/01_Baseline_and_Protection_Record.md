# A. 008 基线与保护记录

- 记录时间：2026-12-26（UTC+8）
- 阶段范围：REMEDIATION 008 只读调查、隔离验证与治理设计；不包含任何现场写入/密钥处置/发布/测试。
- 工作目录（VM）：`/home/user/Doubao/chats/38461947471314178`
- 008 工作目录：`RC1_REMEDIATION_008/`
- 008 独立 worktree：`/home/user/Doubao/chats/38461947471314178/MG4X-NavVoice-Lab-wt/remediation008`

## 1. 冻结基线核验结果

| 基线项 | 期望值/来源 | 008 核验结果 | 状态 |
|---|---|---|---|
| RC1 tag | `v2.0.0-rc1` | `v2.0.0-rc1` -> `c591455aeb0f6362a4360c93101017e9e83bb735` | PASS |
| RC1 commit | `c591455aeb0f6362a4360c93101017e9e83bb735` | 完全一致 | PASS |
| RC1 APK SHA-256 | `bf2c7fe9db3b6d8e4a67f8967f8c59612029534a8b51b3f9b625b1692dd4f1e6` | 已发现的 3 份副本（含现场 `apk\mg4x-copilot-2.0.0-rc1.apk`、仓库/交付副本）全部一致 | PASS |
| 005 基线 | `d2d496c62e7e53bcc60aa769e40d3b454fa8e366` | 分支/提交未改 | PASS |
| 006 基线 | `d834abc3911d11b6b1ef07b07285720f7cc302ba` | 分支/提交未改 | PASS |
| 007 基线 | `86073c09401e4bbe814446228aab24a7a438d6fa` | 007 分支与证据 zip 保持原样，未修改、未合并 | PASS |
| 007 证据包 SHA-256 | `4071e38079c12ebc1d8a91418c6c0ddec073be3a897f16661643eb98b339c260` | 复核一致 | PASS |
| 008 分支 | `feature/rc1-remediation-008` | 从 `86073c09401e4bbe814446228aab24a7a438d6fa` 创建 | PASS |
| 008 新增提交 | 仅隔离验证工具 | `2912dd9859d7df395e2cdb593101e3c922fc46c5`（`test(rc1-remediation-008): add isolated change-control validation harness`），仅新增 `release-pipeline/tests/change_control_validation_008.py` 672 行 | PASS |
| 008 工作树 | 干净、未合并 | HEAD `2912dd9859d7df395e2cdb593101e3c922fc46c5`；工作树 clean；未切回/修改其他分支 | PASS |

## 2. 保护边界执行情况

| 保护要求 | 执行证据 | 状态 |
|---|---|---|
| RC1 保持冻结 | `git rev-parse v2.0.0-rc1`、3 份 APK 哈希复核；未构建/替换 RC1 APK | PASS |
| RC2/RC3 继续隔离 | 未运行、未复制、未再次投递；仅在 VM 只读读取现场 `proxy.log` 与 APK 元数据/哈希用于 D 报告 | PASS |
| 005/006/007 分支不修改、不合并 | 仅 checkout 新建 008 worktree；未写 005–007 目录及分支；008 未合并到任何分支 | PASS |
| 使用独立分支 `feature/rc1-remediation-008` | `git -C remediation008 branch --show-current` -> `feature/rc1-remediation-008` | PASS |
| 新增材料和工具在独立工作目录 | `RC1_REMEDIATION_008/{reports,logs,patches,evidence,tools}`；验证工具在独立 worktree 的 `release-pipeline/tests/` | PASS |
| Windows 现场只读、不写入 | 证据采集目录 `C:\Users\29436\MG4X-008-ReadOnlyEvidence\snapshot_20261226_002707`；未执行现场脚本/任务/服务控制；未改 ACL | PASS |
| 不读取/导出/复制/删除/替换私钥 | 未打开 `.key.pem`、`_secrets.json`、`_recovery.json` 内容；未计算其哈希；仅 `Get-ChildItem` 元数据、`Get-Acl`、脚本源码引用阅读 | PASS |
| 不轮换密钥、不配置生产签名密钥 | 无相关操作；生产信任根/WORM 仅设计文档 | PASS |
| 不生成/发布 APK、不生成 RC4 | 008 未执行 Gradle 构建/签名/发布；无 RC4 产物 | PASS |
| 不做 ARM64/8155P/车辆测试 | 无车机连接/安装/测试命令；车辆测试 `NOT_TESTED` | PASS |

## 3. 调查记录与日志索引

每次主要调查的命令、时间、对象和结果记录于：

- `logs/01_baseline.log`：008 启动时基线核验原始记录。
- `logs/02_windows_field_readonly_investigation_008.log`：Windows 现场只读调查全过程（00:26–00:33 +08:00）、命令类别、对象、结果与证据文件映射。
- `logs/03_evidence_transfer_and_hash_008.log`：Windows 快照 zip 生成、SHA-256、上传 URL、VM 解压与哈希一致性。
- `logs/04_post_commit_baseline_recheck_008.log`：008 提交 `2912dd9` 后基线与工作树复核。
- `logs/30_change_control_008.log`：独立目录变更控制验证原始输出。
- `logs/31_governance_007_regression.log`：007 治理回归（43/43）。
- `logs/32_report_manifest_008.log`：最终报告/清单生成记录（如有）。

## 4. 证据载体

- Windows 现场只读快照（VM 解压）：`RC1_REMEDIATION_008/evidence/windows_readonly/snapshot_20261226_002707/`（24 个文件）。
- Windows 快照 zip：`RC1_REMEDIATION_008/evidence/windows_readonly/MG4X-008-windows-readonly-evidence.zip`
  - 大小：157,277 bytes；SHA-256：`eeedef28caa18cfbb87edb212245ac7cbbfcefd22b1e80c8c42e5da47d9f8bac`
  - 上传链接（原样）：`https://aka.doubaocdn.com/s/0rEzNaHEZd`
- 说明：现场快照目录初始生成 25 个文件，其中 `22_winps_commands_0014_0028.json` 为与 MG4 现场无关键路径的外部脚本/会话命令集合，未纳入证据 zip；保留在 Windows 本地目录，不计入 008 交付证据。已通过 VM 解压与哈希比对确认 zip 完整性。
- 证据包不含任何私钥、`_secrets.json`、`_recovery.json` 内容；隔离验证证据 zip 显式排除了测试私钥 `keys/authorization.private.pem`。

## 5. 阶段结束状态

008 在完成 A–K 报告、证据包与 SHA-256 清单后立即停止。当前项目状态不变：

- RC1：唯一冻结基线（APK 未变）。
- RC2 / RC3：`QUARANTINED`，未恢复投递。
- 005–007：修复分支保留，未合并、未覆盖。
- 008：`feature/rc1-remediation-008` 保留隔离验证工具提交 `2912dd9`，未合并。
- RC4 / ARM64 / 8155P：不批准 / `BLOCKED` / `NOT_TESTED`。
- 现场注入器：未治理，旧版仍在运行。
- 生产信任根 / 远程 WORM：`NOT_CONFIGURED`。
- 外部独立审查：`BLOCKED / NOT_SIGNED`。

**结论：A 项 PASS（基线与保护范围按授权执行），等待下一阶段明确授权。**