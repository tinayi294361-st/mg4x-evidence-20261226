# 010 独立审查材料包索引（DSH / 第三方）

- 生成时间：2026-12-26（UTC+8）
- 审查状态：**BLOCKED / NOT_SIGNED**
- 说明：本目录是 010 交付给真实独立审查人的只读索引、基线、diff 与签署模板；未改 RC1、005–009 分支，未改 Windows 现场，未伪造签署。

## 1. 核心材料

| 材料 | 位置 |
|---|---|
| 010 总报告 | `RC1_REMEDIATION_010/reports/00_FINAL_REPORT_010.md` |
| 010 基线保护/对照包记录 | `RC1_REMEDIATION_010/reports/01_Baseline_and_Protection_Record_010.md` |
| SSH 暴露风险授权准备 | `RC1_REMEDIATION_010/reports/02_SSH_Exposure_Risk_Authorization_Prep_010.md` |
| Windows 权限治理授权准备 | `RC1_REMEDIATION_010/reports/03_Windows_Permission_Governance_Authorization_Prep_010.md` |
| 代码残余修复与回归 | `RC1_REMEDIATION_010/reports/04_Code_Residual_Fix_and_Regression_Report_010.md` |
| 生产信任链准入准备 | `RC1_REMEDIATION_010/reports/05_Production_Trust_Chain_Admission_Prep_010.md` |
| 独立审查材料说明 | `RC1_REMEDIATION_010/reports/06_Independent_Review_Package_010.md` |
| 问题清单与授权边界 | `RC1_REMEDIATION_010/reports/07_Issues_and_Authorization_Boundaries_010.md` |
| 证据包哈希与 Git 状态 | `RC1_REMEDIATION_010/reports/08_Evidence_Package_SHA256_Git_State_010.md` |
| 审查基线 | `baseline_010.json` |
| 005–010 提交清单 | `commits_005_010.json` |
| 逐提交 diff + 累计 diff | `diffs/*.patch`（含 `53997a03110b.patch`、`bb222b80bbc7.patch`、`diff_009_to_010code.patch`） |
| 010 代码补丁 | `RC1_REMEDIATION_010/patches/010_code_residuals.patch` |
| 签署模板（未签署） | `SIGNATURE_TEMPLATE_010.md` |
| RC1 / 009 代码对照包 | `MG4X_RC1_vs_009_code/`（README、diff、bundle、SHA256SUMS） |
| 009 完整证据包 | `RC1_REMEDIATION_009_Evidence.zip` + `.sha256`（SHA-256 `cd93de0b...78e46`） |
| 010 证据包（封存后） | `RC1_REMEDIATION_010_Evidence.zip` + `.sha256`（以 `.sha256` 文件为准） |

## 2. 010 待审阅核心结论

1. **代码残余三项**：运行时 DEV policy 拒绝、rules/patch 授权签名绑定、远程锚发布失败回滚，均已在独立分支 `feature/rc1-remediation-010-code-residuals` 修复；`53997a0` + `bb222b8`；51/51 治理测试在 Linux VM 通过（SIMULATED PASS，未合并、未部署、未独立复核）。
2. **现场风险未变**：SSH 暴露、旧注入器运行、宽 ACL/未知 SID、TLS 私钥权限问题仍开放；010 未修改 Windows 现场（NOT_TESTED）。
3. **生产信任链**：HSM/KMS、生产签名、远程 WORM 仍 NOT_CONFIGURED；CI production 仍正确 fail-closed。
4. **外部审查**：本材料包与模板存在不等于审查通过；无真实审查人签署时为 **BLOCKED / NOT_SIGNED**。
5. **基线决定**：RC1 唯一冻结；RC2/RC3 隔离；005–010 代码残余分支不合并；RC4 不批准；ARM64/8155P 不测试。

## 3. 审查人核验命令

```bash
BASE=/home/user/Doubao/chats/38461947471314178
cd "$BASE/RC1_REMEDIATION_010"
sha256sum -c SHA256SUMS_010.txt
cd "$BASE" && sha256sum -c RC1_REMEDIATION_010_Evidence.zip.sha256
cd "$BASE/MG4X-NavVoice-Lab-wt/remediation010-code-residuals"
git status --short --branch
git rev-parse HEAD
git show --stat --oneline 53997a0 bb222b8
cd "$BASE/MG4X-NavVoice-Lab-wt/remediation010"
git status --short --branch
git rev-parse HEAD
```

> 任何对 010 报告的修改、签署或批准，必须由真实审查人按 `SIGNATURE_TEMPLATE_010.md` 独立填写；本 Agent 不代签、不伪造日期/身份/意见。