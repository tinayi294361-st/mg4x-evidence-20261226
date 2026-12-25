# 证据索引（MG4X-RC1-REMEDIATION-006）

| 阶段/主题 | 报告 | 关键日志/证据 |
|---|---|---|
| 基线与分支保护 | `A_Baseline_and_Branch_Protection_Record.md` | `logs/01_baseline.log`, `logs/02_final_git_protection.log`, `evidence/006_git_commit_metadata.txt`, `patches/*` |
| Windows 现场只读调查 | `B_Windows_Injector_Field_ReadOnly_Survey_Report.md` | `logs/40_windows_006_field_survey.log`, `logs/41_windows_006_delivery_summary.log`, `logs/45_windows_006_field_final_snapshot.log` |
| Windows 隔离验证 | `C_Windows_Isolated_Injector_Validation_Report.md` | `logs/42_windows_006_isolated_validation.log`, `logs/43_windows_006_governance_tests.log`, `logs/44_windows_006_governance_005_regression.log`, `evidence/windows006/*` |
| 外部审查材料/签署状态 | `D_External_Independent_Review_Materials_and_Signoff_Status.md` | 本索引 + `patches/005_...`、`patches/006_...`；无外部签署（BLOCKED/NOT_SIGNED） |
| 生产信任根与签名治理 | `E_Production_Trust_Root_and_Signing_Governance_Report.md` | `logs/10/11/43/44`；`release-pipeline/trust/*`；`evidence/ci_006_production_mode_report.json` |
| 远程审计锚 | `F_Remote_Audit_Anchor_Design_and_Test_Report.md` | `logs/10_governance_006_tests.log`, `logs/43_windows_006_governance_tests.log` |
| 16KB 与签名 CI | `G_16KB_Alignment_and_Signing_CI_Report.md` | `evidence/ci_006_report.json`, `evidence/ci_006_production_mode_report.json`, `logs/30`, `logs/31`, `evidence/ci_006_work_artifact_hashes.txt` |
| 005 残余复核 | `H_Residual_Engineering_Issues_Review_Report.md` | `logs/20_junit_all_006.log`, `logs/42`, `logs/44` |
| ARM64 设备准备 | `I_ARM64_Device_Preparation_Report.md` | 无真机日志（BLOCKED/NOT_TESTED） |
| 全部问题 | `J_Issues_and_Priorities_006.md` | 各报告引用 |
| 证据包与清单 | `K_Evidence_Package_and_SHA256_Manifest.md` | `SHA256SUMS.txt`, `RC1_REMEDIATION_006_Evidence.zip`, sidecar `.sha256` |
| 总报告 | `00_FINAL_REPORT.md` | 综合以上 |
