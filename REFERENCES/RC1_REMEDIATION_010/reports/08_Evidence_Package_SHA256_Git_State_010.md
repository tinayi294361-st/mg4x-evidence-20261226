# 010 证据包、SHA-256 清单与 Git 状态

- 报告时间：2026-12-26（UTC+8）
- 交付根目录（VM）：`/home/user/Doubao/chats/38461947471314178/RC1_REMEDIATION_010/`
- 证据 zip：`/home/user/Doubao/chats/38461947471314178/RC1_REMEDIATION_010_Evidence.zip`
- 证据 zip SHA-256：见同级 `RC1_REMEDIATION_010_Evidence.zip.sha256`（外部文件，避免自引用循环）
- 目录内完整哈希清单：`RC1_REMEDIATION_010/SHA256SUMS_010.txt`
- 证据等级：010 为授权准备与代码回归材料；**不包含任何现场私钥、`_secrets.json`、`_recovery.json`、SSH 私钥或测试私钥**。

## 1. Git 状态

| 对象 | commit / 状态 |
|---|---|
| RC1 冻结基线 | `v2.0.0-rc1` @ `c591455aeb0f6362a4360c93101017e9e83bb735`（未改） |
| 005 | `d2d496c62e7e53bcc60aa769e40d3b454fa8e366`（未改） |
| 006 tip | `d834abc3911d11b6b1ef07b07285720f7cc302ba`（未改） |
| 007 | `86073c09401e4bbe814446228aab24a7a438d6fa`（未改） |
| 008 | `2912dd9859d7df395e2cdb593101e3c922fc46c5`（未改） |
| 009 | `8bf1158940279ab49d2ab1c9afd22c3c95bbeeae`（未改） |
| 010 治理分支 | `feature/rc1-remediation-010` @ `8bf1158940279ab49d2ab1c9afd22c3c95bbeeae`（无提交；工作树 clean） |
| 010 代码残余分支 | `feature/rc1-remediation-010-code-residuals` @ `bb222b80bbc76429efd1296d6597e374cfde423f`（工作树 clean；未合并） |
| 010 代码提交 | `53997a03110b49750552289ce502899e8e980ac2`（三项修复）、`bb222b80bbc76429efd1296d6597e374cfde423f`（CLI/rule-switch/startup 边界加固） |

## 2. 关键产物 SHA-256

| 产物 | 相对路径（`RC1_REMEDIATION_010/`） | 说明 |
|---|---|---|
| 010 代码补丁 | `patches/010_code_residuals.patch` | 71,594B；SHA-256 `e2846d853a9b672b011b39b092311da05d069a4027b986e4e73a2ea9ed102c85` |
| 代码回归日志 | `logs/03_all_tests_with_010.log` | 最终代码 `bb222b8` 上 51/51 OK |
| 既有测试日志 | `logs/02_existing_tests_after_fix.log` | 43/43 OK |
| 审查基线 | `evidence/independent_review/baseline_010.json` | RC1/005–010/009 证据/代码对照包/010 补丁哈希；状态 BLOCKED / NOT_SIGNED |
| 审查提交清单 | `evidence/independent_review/commits_005_010.json` | 9 个提交 |
| 审查索引 | `evidence/independent_review/README_INDEX_010.md` | 索引与核验命令 |
| 签署模板 | `evidence/independent_review/SIGNATURE_TEMPLATE_010.md` | 未签署 |
| 审查 diff 目录 | `evidence/independent_review/diffs/` | 005–010 逐提交 patch + 累计 diff |

## 3. 报告清单（00–07；08 自身哈希见 SHA256SUMS_010.txt）

- `reports/00_FINAL_REPORT_010.md`
- `reports/01_Baseline_and_Protection_Record_010.md`
- `reports/02_SSH_Exposure_Risk_Authorization_Prep_010.md`
- `reports/03_Windows_Permission_Governance_Authorization_Prep_010.md`
- `reports/04_Code_Residual_Fix_and_Regression_Report_010.md`
- `reports/05_Production_Trust_Chain_Admission_Prep_010.md`
- `reports/06_Independent_Review_Package_010.md`
- `reports/07_Issues_and_Authorization_Boundaries_010.md`
- `reports/08_Evidence_Package_SHA256_Git_State_010.md`

## 4. 关联但不在 010 zip 内的交付物

| 交付物 | 位置 | 说明 |
|---|---|---|
| RC1/009 代码对照包 | `MG4X_RC1_vs_009_code/` | 两棵 `git archive` 树 + `diff_RC1_to_009.patch` + 005–009 `history/MG4X_RC1_005_009.bundle` + README + SHA256SUMS；另提供 zip |
| 009 证据包 | `RC1_REMEDIATION_009_Evidence.zip` | 已封存；SHA-256 `cd93de0b...78e46` |

## 5. 保护与边界复核

- **基线保护 PASS**：RC1/005–009 未改；009 证据包哈希未变；010 两个分支工作树 clean；未合并。
- **现场零写入**：未修改 Windows 现场、SSH、ACL、服务、任务、进程；未连接 muse。
- **私钥零接触**：未读取/导出/复制/删除/替换/哈希任何现场或测试私钥；私钥标记扫描未发现命中。
- **未发布**：未生成/发布 RC4，未发布 APK，未测试 RC2/RC3，未做 ARM64 或 8155P 实车测试。
- **证据限制**：51/51 测试为 Linux VM SIMULATED/代码回归；008/009 Windows harness 本阶段未运行；外部审查 **BLOCKED / NOT_SIGNED**；生产信任链 **NOT_CONFIGURED**。

## 6. 复核命令

```bash
BASE=/home/user/Doubao/chats/38461947471314178
cd "$BASE/RC1_REMEDIATION_010"
sha256sum -c SHA256SUMS_010.txt
cd "$BASE" && sha256sum -c RC1_REMEDIATION_010_Evidence.zip.sha256
cd "$BASE/MG4X-NavVoice-Lab-wt/remediation010-code-residuals"
git status --short --branch && git rev-parse HEAD
cd "$BASE/MG4X-NavVoice-Lab-wt/remediation010"
git status --short --branch && git rev-parse HEAD
```

010 完成后立即停止，等待用户逐项授权 SSH-010-A/B、WIN-010-A/B/C/D 或独立审查安排。