# K. 完整证据包、SHA-256 清单、Git commit 与工作树状态

- 生成时间：2026-12-26（UTC+8）
- 阶段：REMEDIATION 008（只读调查 + 隔离验证 + 治理设计）；完成后停止。
- 交付根目录（VM）：`/home/user/Doubao/chats/38461947471314178/RC1_REMEDIATION_008/`
- 最终证据 zip：`/home/user/Doubao/chats/38461947471314178/RC1_REMEDIATION_008_Evidence.zip`
- 最终证据 zip SHA-256：见同级 `RC1_REMEDIATION_008_Evidence.zip.sha256`（外部文件，避免自引用循环）；目录内完整哈希清单见 `SHA256SUMS_008.txt`。
- 本 K 报告生成的最终 manifest 记录：`logs/32_report_manifest_008.log`。

## 1. Git 状态（008 分支与基线）

| 项 | 值 |
|---|---|
| 分支 | `feature/rc1-remediation-008` |
| 基线父提交 | `86073c09401e4bbe814446228aab24a7a438d6fa`（007 commit，未改） |
| 008 HEAD commit | `2912dd9859d7df395e2cdb593101e3c922fc46c5` |
| 提交信息 | `test(rc1-remediation-008): add isolated change-control validation harness` |
| 变更文件 | 仅 `release-pipeline/tests/change_control_validation_008.py`（新增 672 行；测试/隔离验证工具，未改生产代码） |
| 工作树状态 | clean（`git status --short --branch` 仅显示 `## feature/rc1-remediation-008`；无未提交/未跟踪文件） |
| 合并状态 | 未合并到任何分支；未触碰 RC1 / 005 / 006 / 007 |
| worktree 路径 | `/home/user/Doubao/chats/38461947471314178/MG4X-NavVoice-Lab-wt/remediation008` |
| 008 补丁（format-patch） | `patches/008_code.patch`，SHA-256 `ef002a9b6775e1d3bd7f78fd9a71f249d379739107e9af83af4a30451d60ccbf` |
| 008 差异（86073c0..HEAD） | `patches/008_code_from_007.patch`，SHA-256 `96bc26efac70625e24c767dc6ab133a3586c5ffc49f30415e338f535ed88f8b0` |

关键基线/引用哈希（复核一致）：
- RC1 tag `v2.0.0-rc1` → `c591455aeb0f6362a4360c93101017e9e83bb735`；RC1 APK `bf2c7fe9db3b6d8e4a67f8967f8c59612029534a8b51b3f9b625b1692dd4f1e6`
- 005：`d2d496c62e7e53bcc60aa769e40d3b454fa8e366`
- 006：`d834abc3911d11b6b1ef07b07285720f7cc302ba`
- 007：`86073c09401e4bbe814446228aab24a7a438d6fa`；007 证据包 `4071e38079c12ebc1d8a91418c6c0ddec073be3a897f16661643eb98b339c260`

## 2. 证据包与关键产物 SHA-256（除最终 zip 外均直接计算）

| 产物 | 相对/绝对路径 | 大小（bytes） | SHA-256 |
|---|---|---:|---|
| Windows 现场只读快照 zip | `RC1_REMEDIATION_008/evidence/windows_readonly/MG4X-008-windows-readonly-evidence.zip` | 157,277 | `eeedef28caa18cfbb87edb212245ac7cbbfcefd22b1e80c8c42e5da47d9f8bac` |
| 隔离验证结果 JSON | `RC1_REMEDIATION_008/evidence/isolated_change_control/validation_report_008.json`（与 `isolated_change_control_20261226/validation_report_008.json` 同一文件） | 见清单 | `222719a42daa6b660f76d0904b2946950b586b556d802b0528899d9ae403c885` |
| 隔离验证原始日志 | `RC1_REMEDIATION_008/logs/30_change_control_008.log` | 见清单 | `6b89fb52a96ebef923edbeb6b535da81186dbbea11f61070c51f0d7193ab12a2` |
| 007 治理回归日志（43/43） | `RC1_REMEDIATION_008/logs/31_governance_007_regression.log` | 见清单 | `fc90c34dd44e3485b234da0e453aba7a7ab8dcd66bf626e1f33315405c204b0c` |
| 008 基线日志 | `RC1_REMEDIATION_008/logs/01_baseline.log` | 见清单 | `540d851c200f324ed31f3221118b322aca171bcfe564badf6e01a7208ed862e6` |
| Windows 调查过程日志 | `RC1_REMEDIATION_008/logs/02_windows_field_readonly_investigation_008.log` | 见清单 | `b786d78f47e9e675ee9ed1a3df0ea7ee81ccb39b7fc4b57243f42007c213f4fd` |
| 证据传输/哈希日志 | `RC1_REMEDIATION_008/logs/03_evidence_transfer_and_hash_008.log` | 见清单 | `b092688665c8eaaaf1113a92f81f68e0feb7d4d9e50918243402939d49ef7e85` |
| 提交后基线复核日志 | `RC1_REMEDIATION_008/logs/04_post_commit_baseline_recheck_008.log` | 见清单 | `629197d0b414b80780c92d67cb5c539bb23983a27550a8e8cb24474f59d7259d` |
| 008 代码快照 zip（仅新增工具） | `RC1_REMEDIATION_008/evidence/release_pipeline_008_code.zip` | 见清单 | `805f5e4465701962fbc904f4ad8ec95680c8593b77e4ee54f6f6483dc12ea47c` |
| 隔离验证证据 zip（排除测试私钥） | `RC1_REMEDIATION_008/evidence/isolated_change_control_008_artifacts.zip` | 见清单 | `a05acf9eac89957f5e372ecab76b04a2724d75f8aec3d382011c1bc151c4e746` |
| 008 format-patch | `RC1_REMEDIATION_008/patches/008_code.patch` | 见清单 | `ef002a9b6775e1d3bd7f78fd9a71f249d379739107e9af83af4a30451d60ccbf` |
| 008 diff from 007 | `RC1_REMEDIATION_008/patches/008_code_from_007.patch` | 见清单 | `96bc26efac70625e24c767dc6ab133a3586c5ffc49f30415e338f535ed88f8b0` |

现场快照关键内容（均位于 `RC1_REMEDIATION_008/evidence/windows_readonly/snapshot_20261226_002707/`，24 个文件）：
- 核心归因：`00_meta.txt`、`01_field_top_metadata.json`、`02_core_hashes.txt`、`03_apk_dir.json`、`04_rules_timeline.json`、`05_all_processes.json`、`06_relevant_processes.json`、`07_proxy_parent_chains.json`、`08_network.json`、`10_task_MG4APKProxy.xml`、`19_logs_available.json`、`20_powershell_events.json`、`21_winps_field_commands.json`、`23_temp_scripts_hits.json`、`24_process_sampling_18s.json`、`26_openssh_events.json`、`27_proxy_log_snapshot_0029.log`、`28_matching_tasks.json`、`29_certs_metadata.txt`、`30_acl_evidence.json`、`31_startup_autoruns.json`、`32_services_matching.json`、`33_wmi_subscriptions.json`、`34_proxy_server_field_snapshot.py`、`09_task_MG4APKProxy.txt`。
- 现场快照 zip 上传链接（原样）：`https://aka.doubaocdn.com/s/0rEzNaHEZd`；VM 解压哈希与 Windows 生成 zip 哈希一致。
- 证据包不含任何现场私钥、`_secrets.json`、`_recovery.json` 内容；不含隔离测试私钥 `keys/authorization.private.pem`。

## 3. 目录结构与交付清单

`RC1_REMEDIATION_008/`：
- `reports/`：A–K 报告 12 份（`00_FINAL_REPORT.md` 至 `11_Evidence_Package_SHA256_and_Git_State_008.md`）。
- `logs/`：`01_baseline.log`、`02_windows_field_readonly_investigation_008.log`、`03_evidence_transfer_and_hash_008.log`、`04_post_commit_baseline_recheck_008.log`、`30_change_control_008.log`、`31_governance_007_regression.log`、`32_report_manifest_008.log`、`SHA256SUMS_008.txt`（清单索引）。
- `patches/`：`008_code.patch`、`008_code_from_007.patch`。
- `evidence/windows_readonly/`：`MG4X-008-windows-readonly-evidence.zip` 与 `snapshot_20261226_002707/`。
- `evidence/isolated_change_control/`：隔离验证报告、审计 JSONL、授权后规则、发布 manifest、回归/原始输出（`isolated_change_control_008_artifacts.zip` 同内容打包；**不含测试私钥**）。
- `evidence/code_snapshot/`：008 新增测试工具快照（`release_pipeline_008_code.zip` 源目录）。
- `evidence/release_pipeline_008_code.zip`、`evidence/isolated_change_control_008_artifacts.zip`。
- `isolated_change_control_20261226/`：完整隔离测试工作目录（含 mock field、测试用私钥 `keys/authorization.private.pem` mode 0600；**该目录不整体进入证据 zip**）。
- `tools/`：如为空/无新增工具，保留目录占位；实际新增工具位于 Git worktree。

## 4. 复现步骤（Linux VM）

```bash
BASE=/home/user/Doubao/chats/38461947471314178
WT="$BASE/MG4X-NavVoice-Lab-wt/remediation008"
cd "$WT"
git status --short --branch   # 期望 clean, feature/rc1-remediation-008
git rev-parse HEAD            # 2912dd9859d7df395e2cdb593101e3c922fc46c5

# 007 治理回归（43/43）
cd "$WT/release-pipeline"
/opt/python3.12/bin/python3 tests/test_governance_006.py
/opt/python3.12/bin/python3 tests/test_governance.py

# 008 隔离变更控制验证（独立脚本 CLI 方式；请使用新的 --work-dir，避免覆盖原始证据目录）
/opt/python3.12/bin/python3 tests/change_control_validation_008.py \
  --release-pipeline "$WT/release-pipeline" \
  --work-dir "$BASE/RC1_REMEDIATION_008/isolated_change_control_recheck_$$" \
  --unauthorized-user nobody

# 哈希核对
sha256sum -c "$BASE/RC1_REMEDIATION_008/SHA256SUMS_008.txt"
```

> 注：复现命令中的测试入口来自 008 回归日志头部与工具 argparse 定义；若脚本运行后清理/重建工作目录导致与 008 原始结果哈希不同，以 zip 内原始 `validation_report_008.json`/日志为准。

## 5. 阶段停止声明与结论

- 008 已完成 A–K 交付与证据封存；**未执行**任何现场修改、现场 ACL/计划任务/服务/进程更改、私钥读取/导出/复制/删除/替换/轮换、生产签名配置、APK 发布、RC4 生成、RC2/RC3 测试、ARM64 测试、8155P 实车测试或车辆控制。
- 最终证据 zip SHA-256 见外部 `.sha256`；本报告不内嵌最终 zip 自身哈希以避免循环。
- **K 项结论：A–K 交付 **PASS（文档/证据完整性）**；基线保护 **PASS**；现场/密钥/生产信任链风险仍未关闭（见 J）；最终总评维持 **C**，至此停止，等待下一阶段明确授权。**