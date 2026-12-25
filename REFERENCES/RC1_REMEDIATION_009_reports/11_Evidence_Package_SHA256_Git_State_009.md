# K. 完整证据包、SHA-256 清单、Git commit 与工作树状态

- 生成时间：2026-12-26（UTC+8）
- 阶段：REMEDIATION 009（只读调查 + 证据整理 + 独立目录隔离验证 + 独立分支代码审查 + 治理设计）；完成后停止。
- 交付根目录（VM）：`/home/user/Doubao/chats/38461947471314178/RC1_REMEDIATION_009/`
- 最终证据 zip：`/home/user/Doubao/chats/38461947471314178/RC1_REMEDIATION_009_Evidence.zip`
- 最终证据 zip SHA-256：见同级 `RC1_REMEDIATION_009_Evidence.zip.sha256`（外部文件，避免自引用循环；目录内完整哈希清单 `SHA256SUMS_009.txt`）。
- 隔离测试原始工作目录：`/home/user/Doubao/chats/38461947471314178/RC1_REMEDIATION_009/isolated_change_control_20261226/`（含**测试用**私钥 `keys/authorization_009_test_only.private.pem`，非 SSH/非生产；**不整体进入证据 zip**）。

## 1. Git 状态（009 分支与基线）

| 项 | 值 |
|---|---|
| 分支 | `feature/rc1-remediation-009` |
| 基线父提交 | `2912dd9859d7df395e2cdb593101e3c922fc46c5`（008 commit，未改） |
| 009 HEAD commit | `8bf1158940279ab49d2ab1c9afd22c3c95bbeeae` |
| 提交信息 | `test(rc1-remediation-009): add isolated SSH/change-control validation harness` |
| 变更文件 | 仅 `release-pipeline/tests/change_control_validation_009.py`（新增 638 行；测试/隔离验证工具，未改生产代码） |
| 工作树状态 | clean（`git status --short --branch` 仅 `## feature/rc1-remediation-009`；无未提交/未跟踪文件） |
| 合并状态 | 未合并到任何分支；未触碰 RC1 / 005 / 006 / 007 / 008 |
| worktree 路径 | `/home/user/Doubao/chats/38461947471314178/MG4X-NavVoice-Lab-wt/remediation009` |
| 009 补丁（format-patch） | `patches/009_code.patch`；SHA-256 `18fba9c9621ad9f0802e7903138674c418a6eb4e8a42540ec80581f4035c39d8` |
| 009 差异（008..HEAD） | `patches/009_code_from_008.patch`；SHA-256 `f00dae761d4bf4ea1baac63ed78397bea73216197e147119e0d971a15bf906eb` |

关键基线/引用哈希（`logs/07_post_commit_baseline_recheck_009.log` 复核一致）：
- RC1 tag `v2.0.0-rc1` → `c591455aeb0f6362a4360c93101017e9e83bb735`；RC1 APK `bf2c7fe9db3b6d8e4a67f8967f8c59612029534a8b51b3f9b625b1692dd4f1e6`（3 份副本）
- 005：`d2d496c62e7e53bcc60aa769e40d3b454fa8e366`
- 006 分支 tip：`d834abc3911d11b6b1ef07b07285720f7cc302ba`（含 `d6ca691777ab`、`54361e499518`）
- 007：`86073c09401e4bbe814446228aab24a7a438d6fa`；007 证据包 `4071e38079c12ebc1d8a91418c6c0ddec073be3a897f16661643eb98b339c260`
- 008：`2912dd9859d7df395e2cdb593101e3c922fc46c5`；008 证据包 `2723ebb03ea4bdf07ae39f6da04ee25e3cb85df2ae2440f929cd7a3fe4ee2c23`

> 注：005 分支父提交是 `a2c9d11`（RC1 后代）；006 分支包含 3 个提交（`d6ca691`/`54361e4`/`d834abc`）；完整 005–009 提交与 diff 见 `evidence/independent_review/commits_005_009.json` 与 `diffs/`。008 已完成并停止，009 未修改 008。

## 2. 关键产物 SHA-256（除最终 zip 外直接计算）

| 产物 | 相对路径（`RC1_REMEDIATION_009/`） | 大小（bytes） | SHA-256 |
|---|---|---:|---|
| Windows 现场只读快照 zip | `evidence/windows_readonly/MG4X-009-windows-readonly-evidence.zip` | 189,527 | `d06d4879744dcdfa3ced5a217d3f73f1a7de364c286801bca8e040cfe382b49b` |
| 隔离验证脱敏产物 zip | `evidence/isolated_change_control_009_artifacts.zip` | 9,311 | `2eaa084c660321998616384ed4d5f5293f90a6cad804683b1516c2aab46242b1` |
| 009 代码快照 zip | `evidence/release_pipeline_009_code.zip` | 9,195 | `423b8572f27a0f022e7b46aaa6db8dc797d6303c94021e722cb471bf7680d3b5` |
| 隔离验证结果 JSON（脱敏副本） | `evidence/isolated_change_control/validation_report_009.json` | 14,496 | `a83f000ba643160259aa18a06fb844514d25dc2eea130bdb6ec54a136f4703e8` |
| 009 隔离测试日志 | `logs/03_isolated_validation_009.log` | 11,046 | `62415abaa36af870d71acf6a532825a0791ae281b13f03da70d64a9d9572b514` |
| 既有治理测试日志（43/43） | `logs/04_existing_governance_tests_009.log` | 8,600 | `964bb60f4746cfd3abb1a290c36fb9fba00545f156c64301c69851a565387f26` |
| 代码探针结果 JSON | `evidence/probes/runtime_policy_probe_009.json` | 2,012 | `b7060ec53269c24d20fac9dd18c6fcdd1702558ea0ad984d80160e133d27f0a2` |
| 代码探针日志 | `logs/05_runtime_policy_probe_009.log` | 2,013 | `436fa0e1ebd081f3832bbc2ce4ff09edef960771665ea4e800b746aae7f0f2b2` |
| 009 基线日志 | `logs/01_baseline.log` | 2,064 | `3d704974c3abb4252221ec2b1e7528bb57ea05c4a061aca2c19e2aa15ff27e52` |
| Windows 证据下载校验日志 | `logs/02_windows_evidence_download.log` | 303 | `0958f5efa39e161e54144564fe2bae4cea996f8b240a97fe0270b619a3a422e5` |
| 归一化分析生成日志 | `logs/06_build_analysis_009.log` | 807 | `1b74b69bf0059e4e090ffd2944254a91d197ac0b76ccc929bdad1159dcd37eca` |
| 提交后基线复核日志 | `logs/07_post_commit_baseline_recheck_009.log` | 1,739 | `afb13a34ffc89888dcaf61087a3ace24fad7106a2ff750880796fddc2603178c` |
| 009 format-patch | `patches/009_code.patch` | 32,821 | `18fba9c9621ad9f0802e7903138674c418a6eb4e8a42540ec80581f4035c39d8` |
| 009 diff from 008 | `patches/009_code_from_008.patch` | 32,519 | `f00dae761d4bf4ea1baac63ed78397bea73216197e147119e0d971a15bf906eb` |
| 独立审查材料索引 | `evidence/independent_review/README_INDEX_009.md` | 3,406 | `3c2f5baf137715085361753d9eb0eba96f754cf76cd72aec873aab99e31cf9d8` |
| 009 签署模板 | `evidence/independent_review/SIGNATURE_TEMPLATE_009.md` | 6,069 | `79f85706f059d759a057be15dc71551d18e55bc9dfd314e30058eaca2bd476c9` |
| 归一化分析 acl_permission_matrix_009.json | `evidence/analysis/acl_permission_matrix_009.json` | 16,744 | `251963c2f75a7e3989a4c62eded5397326d3899bafee5539c96158e01ecb149b` |
| 归一化分析 acl_records_normalized_009.json | `evidence/analysis/acl_records_normalized_009.json` | 15,760 | `834b321195149fb27549ad61f7aaaccfd2aca17cef586e40ba7951df849db092` |
| 归一化分析 identity_matrix_009.json | `evidence/analysis/identity_matrix_009.json` | 7,020 | `e353626737b37fc138cf5b954a64f34a9a1ecf6bfedd4cf40f5d54cbbaaaad51` |
| 归一化分析 openssh_combined_summary_009.json | `evidence/analysis/openssh_combined_summary_009.json` | 1,945 | `bc2de9e270ebe83994872da357ba9e476d18df13b16b77a14988dbfc3e7d2961` |
| 归一化分析 proxy_serve_events_009.json | `evidence/analysis/proxy_serve_events_009.json` | 224,094 | `4ebe93bdb0bbebc63df7a35d752c43a6c923b3294dac339af7444565eb282e4d` |
| 归一化分析 secret_asset_inventory_009.json | `evidence/analysis/secret_asset_inventory_009.json` | 20,934 | `628141fe004ad97d1fc85f00240937380c6af6ddb1e7a3063893a5a3fd6be14f` |
| 归一化分析 timeline_009.json | `evidence/analysis/timeline_009.json` | 7,601 | `2bd873df3900b37e2f58edd859408c8736106e1c8ad974530f0fda514f284377` |
| 审查 diff 2912dd9859d7.patch | `evidence/independent_review/diffs/2912dd9859d7.patch` | 32,641 | `e98c4e99deac61e5143fab8b44063d0d547edd8c0387bd456f154a35852fc6d3` |
| 审查 diff 54361e499518.patch | `evidence/independent_review/diffs/54361e499518.patch` | 4,292 | `bf336acdc1b35475cb65bd29afb33879343a0376bc8611f701a189b23e2fd9c5` |
| 审查 diff 86073c09401e.patch | `evidence/independent_review/diffs/86073c09401e.patch` | 107,880 | `4ca1da95c0e3320df282ba87218c695de172a6dc93325873a50cdedd2c6572e3` |
| 审查 diff 8bf115894027.patch | `evidence/independent_review/diffs/8bf115894027.patch` | 32,821 | `18fba9c9621ad9f0802e7903138674c418a6eb4e8a42540ec80581f4035c39d8` |
| 审查 diff d2d496c62e7e.patch | `evidence/independent_review/diffs/d2d496c62e7e.patch` | 206,442 | `55a2d8eaca1714ef3aa3a333857e057f6892db430a99f52ed4439aa696ebb59b` |
| 审查 diff d6ca691777ab.patch | `evidence/independent_review/diffs/d6ca691777ab.patch` | 140,894 | `1cb172d6cd83f4b0896ef138f3bfae9c1958251bf90d1bf93085d4398aca6ef4` |
| 审查 diff d834abc3911d.patch | `evidence/independent_review/diffs/d834abc3911d.patch` | 1,533 | `ef44b1efc00d076eebf05fe6abba9895a09e0582a23053322373615a5817b383` |
| 审查 diff diff_005_parent_to_008.patch | `evidence/independent_review/diffs/diff_005_parent_to_008.patch` | 403,383 | `11effed0cbbd9627d4148b5f0ed20015f76e4a36ffd4abbb47313ae5ed0350ab` |
| 审查 diff diff_008_to_009.patch | `evidence/independent_review/diffs/diff_008_to_009.patch` | 32,519 | `f00dae761d4bf4ea1baac63ed78397bea73216197e147119e0d971a15bf906eb` |

**报告 00–10 哈希**（本报告 `11_...md` 不内嵌自身哈希，见 `SHA256SUMS_009.txt`）：

| 报告 | 大小（bytes） | SHA-256 |
|---|---:|---|
| `00_FINAL_REPORT_009.md` | 20,200 | `10e21ca4f032b3e429d3c021c7b42364c4993257d6281eac8747ba17256d466f` |
| `01_Baseline_and_Protection_Record_009.md` | 6,905 | `2c42648049b2eba11595c2c9a5d79eb9faa57706e397e8c89490745628700042` |
| `02_SSH_Identity_Attribution_009.md` | 16,070 | `612d5ded93b43f2b17a68843e0b391c6007379c6a22eade8dbdc7afc2e0eaf63` |
| `03_Muse_SSH_PublicKey_Session_Evidence_Matrix_009.md` | 11,328 | `7ef7febccfeac8cb4ce9b094ea2daafb6ab9a8e5640c9ecce9b38804fdcee248` |
| `04_RC2_Full_Download_Delivery_Chain_009.md` | 10,397 | `0339626db6f1f80a8b0bb970ff26f3a54e0dc35f40b98e8f2088ea9b17c22fcf` |
| `05_Windows_ACL_Unknown_SID_Change_Capability_009.md` | 14,221 | `5370311bd4733e501b1fe3eb87a7cc223da9145c40dbbbdc22efbe98a025e17e` |
| `06_TLS_Private_Key_Asset_Inventory_009.md` | 11,683 | `809d1f58861b345027be447fd69323e02f890dec385cf1333f0838cc8f5ad7bf` |
| `07_SSH_Change_Control_Isolation_Test_009.md` | 10,432 | `07fe11674b48daf8c85b45e87972280991f81118fc79bf0bebd3624cd107053e` |
| `08_HSM_KMS_WORM_CI_Admission_Assessment_009.md` | 14,568 | `f734f5a7bc3aa7f6364ebe787cb7aafe99c31e3f37e3c4979f9a8ec01a491be4` |
| `09_Independent_Review_Materials_and_Signature_Template_009.md` | 12,386 | `c72c989e31682f97844ff066fdacf6dbd66a86a2f3669620e8661a9c625a9b19` |
| `10_Issues_Priorities_Responsibility_009.md` | 19,389 | `40db4b451f1199032ef24c0fcdd99d39f130bbbffda8c1af19b2c37856402d2c` |

**原始 Windows 快照关键内容**（位于 `evidence/windows_readonly/snapshot_20261226_005237/`，58 个文件；未修改 008 快照）：
- 关键归因：`32_processes_sshd_proxy_009.json`（90 条，sshd 后代 51）、`33_task_info.json`、`34_tailscale_identity.json`、`35_openssh_events_009.json`（Count 1173）、`60_openssh_delta_after_0048.json`（16 条/8 Accepted）、`38_winps_commands_009.json`、`39_winps_field_commands_009.json`（9 条）、`40_switch_switch409.ps1`、`42_tasks_related_009.json`、`43_user_automation_scripts_metadata.json`、`44_persistence_scan.json`、`45_handle_query_attempt.txt`、`46_secret_assets_metadata.json`（41 条）、`47_secret_backup_filename_search.json`、`48_proxy_log_snapshot_0055.log`、`50_proxy_log_matches_009.json`、`51_proxy_server_static_scan.txt`、`52_icacls_admin_authorized_keys.txt`、`53_openssh_summary_009.json`、`54_store_rules_snapshot.json`、`55_proxy_server_snapshot.py`、`56_rules_backups_009.json`、`57_apk_dir_009.json`、`58_group_members_selected_009.json`、`59_key_processes_009.json`。
- 现场只读快照 zip 上传 URL（原样）：`https://aka.doubaocdn.com/s/7hhXx2zqwz`；VM 下载校验 SHA-256 与 Windows 生成 zip 一致。
- **证据包不含任何现场私钥、`_secrets.json`、`_recovery.json` 内容**；不含 SSH 私钥；不含隔离测试私钥（仅保留脱敏后的 `validation_report_009.json` 与不含私钥的审计/日志副本）。
- 009 未修改现场目录/ACL/脚本/任务/服务/SSH/Tailscale；未读取/导出/复制/删除/轮换私钥；未发布 APK；未生成 RC4；未运行 RC2/RC3；未做 ARM64/8155P/车辆测试。

## 3. 目录结构与交付清单

`RC1_REMEDIATION_009/`：
- `reports/`：A–K 报告（`00_FINAL_REPORT_009.md` 至 `11_Evidence_Package_SHA256_Git_State_009.md`，共 12 份）。
- `logs/`：`01_baseline.log`、`02_windows_evidence_download.log`、`03_isolated_validation_009.log`、`04_existing_governance_tests_009.log`、`05_runtime_policy_probe_009.log`、`06_build_analysis_009.log`、`07_post_commit_baseline_recheck_009.log`、`08_packaging_009.log`（包装记录）；根目录 `SHA256SUMS_009.txt`（清单索引；含最终文件清单）。
- `patches/`：`009_code.patch`、`009_code_from_008.patch`。
- `evidence/windows_readonly/`：`MG4X-009-windows-readonly-evidence.zip` 与 `snapshot_20261226_005237/`（58 文件，原始只读采集）。
- `evidence/analysis/`：7 个归一化 JSON（SSH 合并汇总、proxy serve 事件、时间线、身份矩阵、ACL 归一化、权限矩阵、密钥资产清单）。
- `evidence/isolated_change_control/`：脱敏的 `validation_report_009.json`、身份/注入器 audit、service_state、规则/清单副本、mock 脚本等（**不含测试私钥**）。
- `evidence/isolated_change_control_009_artifacts.zip`、`evidence/release_pipeline_009_code.zip`。
- `evidence/code_snapshot/release_pipeline_009_code/`：009 新增 harness 快照。
- `evidence/probes/`：`runtime_policy_probe_009.json`、`work_runtime_policy/`（隔离复制；非现场）。
- `evidence/independent_review/`：`README_INDEX_009.md`、`SIGNATURE_TEMPLATE_009.md`、`baseline_009.json`、`commits_005_009.json`、`diffs/*.patch`（7 个逐提交 + 2 个累计 diff）。
- `tools/`：`probe_runtime_policy_009.py`、`build_analysis_009.py`（只读/分析工具，位于 009 工作目录，不修改现场）。
- `isolated_change_control_20261226/`：完整隔离测试工作目录（含测试私钥 `keys/authorization_009_test_only.private.pem` mode 0600；**不整体进入最终证据 zip**）。

## 4. 复现步骤（Linux VM）

```bash
BASE=/home/user/Doubao/chats/38461947471314178
WT="$BASE/MG4X-NavVoice-Lab-wt/remediation009"
cd "$WT"
git status --short --branch       # 期望 clean, feature/rc1-remediation-009
git rev-parse HEAD                # 8bf1158940279ab49d2ab1c9afd22c3c95bbeeae

# 009 隔离验证（新目录，避免覆盖原始证据）
cd "$WT/release-pipeline"
/opt/python3.12/bin/python3 tests/change_control_validation_009.py \
  --release-pipeline "$WT/release-pipeline" \
  --work-dir "$BASE/RC1_REMEDIATION_009/isolated_change_control_recheck_$$" \
  --unauthorized-user nobody

# 既有治理测试（43/43）
/opt/python3.12/bin/python3 -m unittest -v test_governance.py test_governance_006.py

# 哈希核对（在最终打包后执行）
cd "$BASE/RC1_REMEDIATION_009"
sha256sum -c SHA256SUMS_009.txt
sha256sum -c ../RC1_REMEDIATION_009_Evidence.zip.sha256
```

> 测试 harness 的 CLI 参数来自其 argparse 定义与 `logs/03_isolated_validation_009.log` 头部；如重新运行产生不同时间戳/临时 PID，以原始 `validation_report_009.json` 为准。009 隔离目录含测试私钥，禁止当作生产/现场材料。

## 5. 证据包边界与保护结论

- **保护检查 PASS**：基线 refs 未变；RC1 APK 3 份副本一致；007/008 证据包哈希未变；005–008 分支未改未合并；009 工作树 clean；未改动 Windows 现场。
- **私钥保护 PASS**：未读/未导出/未复制/未删除/未替换/未轮换现场私钥；未计算私钥哈希；证据包不含现场秘密。
- **隔离测试 SIMULATED PASS（12/12）**，不代表 Windows 现场或生产验证；现场治理 **FAIL**。
- **验证链完整**：Windows 快照 zip SHA-256 `D06D...B49B`；日志/快照/分析/探针/隔离结果/审查包/报告哈希均入 `SHA256SUMS_009.txt`；最终 zip 哈希见外部 `.sha256`。

## 6. K 项结论与阶段停止声明

- **K：PASS（证据包与哈希清单完整，工作树 clean，提交可追溯）**；**基线保护 PASS**；**现场治理/密钥处置/生产信任链/独立审查 P0/P1 未关闭**。
- 009 完成 A–K 后**立即停止**：不自动启动 010；不申请 RC4；不申请 ARM64 测试；不进入 MG4X 8155P 实车测试；不发布 APK；不操作密钥；不修改现场。等待用户明确授权下一阶段。