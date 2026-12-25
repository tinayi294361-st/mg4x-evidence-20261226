# 原始交付包索引（REFERENCES）

本目录不只是两份最终报告；已补入可公开复核的完整原始交付目录，供 ChatGPT / Muse 从 P0-REVIEW-05 的 A–G 与 RC1-REMEDIATION-005→010 修复链逐项审查，并附 PR #1/#2/#3 准入与 DSH 独立审查交接的 E0 只读证据包。**本仓库只做原文归档，不替代独立复核，也不改变冻结状态。**

## 1. P0-REVIEW-05 完整交付包（21 个文件，全部入库）

入口：[`P0-REVIEW-05/`](P0-REVIEW-05/)

包含：

- 7 份交付文件：`P0_REVIEW_05_FINAL_REPORT.md`、`P0_REVIEW_05_REPOSITORY_STATE.md`、`P0_REVIEW_05_ARTIFACT_INTEGRITY.md`、`P0_REVIEW_05_TEST_EVIDENCE_MATRIX.md`、`P0_REVIEW_05_OPEN_APP_CALL_GRAPH.md`、`P0_REVIEW_05_SIGNING_GAPS.md`、`P0_REVIEW_05_REVIEW_SUMMARY.txt`、`P0_REVIEW_05_SHA256SUMS.txt`
- 原始只读日志：`logs/`
- 远端元数据证据：`evidence/`
- 原始证据 ZIP：`P0_REVIEW_05_RAW_EVIDENCE.zip`
- 被审查源码快照：`P0_REVIEW_05_SOURCE_25f47b31.zip`

目标提交：`review-04/integrated @ 25f47b31bd9fa8ae21a36cae78883f4e7b2b09e9`。A PASS / B PASS / C PASS（含追溯限制）/ D PASS（仅静态）/ E BLOCKED / F FAIL / G PASS（可进入二轮审查，不等于 P0 关闭）。

> 原有单文件 [`P0_REVIEW_05_FINAL_REPORT.md`](P0_REVIEW_05_FINAL_REPORT.md) 与包内 `P0-REVIEW-05/P0_REVIEW_05_FINAL_REPORT.md` 内容相同（8,983 B，SHA-256 `a249529256011c528dd752d23ee59db83f284776a8baacdd0d0bfd7eb9039c23`）。

## 2. RC1-REMEDIATION-010 完整交付包（32 个文件，全部入库）

入口：[`RC1_REMEDIATION_010/`](RC1_REMEDIATION_010/)

包含：

- `reports/` 9 份报告：`00_FINAL_REPORT_010.md` … `08_Evidence_Package_SHA256_Git_State_010.md`
- `evidence/`（含 `independent_review/diffs/` 的 005→010 对比补丁、commits JSON 等）
- `patches/010_code_residuals.patch`
- `logs/`、`tools/`、`SHA256SUMS_010.txt`

基准：`c591455aeb0f6362a4360c93101017e9e83bb735`（RC1 `v2.0.0-rc1`）；009 提交 `8bf11589…`；010-code-residuals 提交 `bb222b80bbc76429efd1296d6597e374cfde423f`。状态 `AUTH-PREP COMPLETE / STOPPED`，总评 D，51/51 SIMULATED，不能批准 RC4 / ARM64 / 8155P。

## 3. RC1-REMEDIATION-005…009 报告（65 个文件，全部入库）

为避免把 278–406 MB 的中间构建目录塞进证据仓库，这里只入库 005–009 的 `reports/` 原文（修复链叙述与结论），目录如下：

- [`RC1_REMEDIATION_005_reports/`](RC1_REMEDIATION_005_reports/)
- [`RC1_REMEDIATION_006_reports/`](RC1_REMEDIATION_006_reports/)
- [`RC1_REMEDIATION_007_reports/`](RC1_REMEDIATION_007_reports/)
- [`RC1_REMEDIATION_008_reports/`](RC1_REMEDIATION_008_reports/)
- [`RC1_REMEDIATION_009_reports/`](RC1_REMEDIATION_009_reports/)

未入库的是这些轮次的大体积构建缓存、APK 与部分二进制证据；如审查需要，另行授权打包。

## 4. 校验

三个大 ZIP 在导入前均经 `sha256sum -c` 校验：

| 包 | SHA-256 |
|---|---|
| `P0-REVIEW-05.zip` | `bc216a0e451d08d40d8b13c522ff40684c087f5a5669313223d957dfddfdacad` |
| `RC1_REMEDIATION_010.zip` | `59a19ec37729a1261a3e10f1986eb5496c103e5b52b434f68586083d8afb0820` |
| `RC1_REMEDIATION_005_009_reports.zip` | `63bc88a43e93ea6838e39f9c0ba482335102c25b20ff5ad26df9e2f7a04ae07e` |
| `E0_PACKAGE.zip` | `8385175646633aebd8dd3ecabd1cbac909846f30652c95207f9a65697f2948b4` |

工作流：[`.github/workflows/import-large-evidence.yml`](../.github/workflows/import-large-evidence.yml)。run #1–#4 completed successfully；E0 导入在 run #5 遇到 aka 下载链路的 `curl` code 55（传输失败），工作流增加重试后 run #6 completed successfully，已重新校验并入库。

## 5. 给 ChatGPT / Muse 的复核导航（只指路，不代替独立审查）

### 5.1 P0-REVIEW-05 的 A–G 对应证据

| 项 | 报告原文（`P0-REVIEW-05/` 下） | 复核重点与第一手材料 |
|---|---|---|
| A 仓库状态 | `P0_REVIEW_05_REPOSITORY_STATE.md` | 目标分支/提交链/父链/原功能分支；`logs/repo_state.txt`；`P0_REVIEW_05_SOURCE_25f47b31.zip` |
| B 交付材料完整性 | `P0_REVIEW_05_ARTIFACT_INTEGRITY.md` | 8 份材料、ZIP CRC、`SHA256SUMS.txt` 77 条重算、diff 与目标提交链比对；`logs/artifact_integrity.txt` |
| C 测试证据真实性 | `P0_REVIEW_05_TEST_EVIDENCE_MATRIX.md` | JUnit XML、日志、APK 哈希/证书、Release 无凭据退出 1；`logs/test_evidence_raw_inspection.txt` |
| D OPEN_APP 调用链 | `P0_REVIEW_05_OPEN_APP_CALL_GRAPH.md` | 四入口/快捷方式→OpenAppGate、`performApprovedLaunch`、`LaunchEngine.launch`、`startActivity`、CHECK_APP 只读路径；`logs/code_evidence_*.txt` |
| E SigningDetails 缺口 | `P0_REVIEW_05_SIGNING_GAPS.md` §1–3 | 只做了 JVM/Robolectric；真实 Android 11 E2E 方案与断言矩阵见 §3；该缺口为 BLOCKED |
| F P12 远端状态 | `P0_REVIEW_05_SIGNING_GAPS.md` §4 + `evidence/github_remote_evidence_v5.json` | PR #3 head 与 main 仍跟踪 `signing/appbridge-release.p12`（blob `40b2ddd3…`）；本轮只读未删除 |
| G 进入二轮审查条件 | `P0_REVIEW_05_FINAL_REPORT.md` §1/§5 | 只表示可进入二轮审查，不等于 P0 关闭，也不构成合并/发布/实车授权 |

### 5.2 RC1-REMEDIATION-005→010 修复链

| 轮次 | 提交/基线 | 入口 | 审查关注点 |
|---|---|---|---|
| 005 | `d2d496c62e7e53bcc60aa769e40d3b454fa8e366` | [`RC1_REMEDIATION_005_reports/00_FINAL_REPORT.md`](RC1_REMEDIATION_005_reports/00_FINAL_REPORT.md) | 004 遗留代码级安全缺陷的修复与 A–K 交付；外部审查 NOT_SIGNED、现场未治理 |
| 006 | `d834abc3911d11b6b1ef07b07285720f7cc302ba` | [`RC1_REMEDIATION_006_reports/00_FINAL_REPORT.md`](RC1_REMEDIATION_006_reports/00_FINAL_REPORT.md) | 发布治理闭环、Windows 现场只读调查/隔离验证、外部审查、信任根/远程锚设计 |
| 007 | `86073c09401e4bbe814446228aab24a7a438d6fa` | [`RC1_REMEDIATION_007_reports/00_FINAL_REPORT.md`](RC1_REMEDIATION_007_reports/00_FINAL_REPORT.md) | P0 风险隔离与发布信任链强制化；现场仍是旧版且持续外部改写 |
| 008 | `2912dd9859d7df395e2cdb593101e3c922fc46c5` | [`RC1_REMEDIATION_008_reports/00_FINAL_REPORT.md`](RC1_REMEDIATION_008_reports/00_FINAL_REPORT.md) | 现场变更归因（SSH 入口）、RC2 投递链、密钥资产、独立目录变更控制 |
| 009 | `8bf1158940279ab49d2ab1c9afd22c3c95bbeeae` | [`RC1_REMEDIATION_009_reports/00_FINAL_REPORT_009.md`](RC1_REMEDIATION_009_reports/00_FINAL_REPORT_009.md) | SSH 身份归因、现场 ACL/权限风险、历史 RC2 下载、生产信任链准入；总评 D |
| 010 | 基准 009；代码残余分支 `bb222b80bbc76429efd1296d6597e374cfde423f` | [`RC1_REMEDIATION_010/reports/00_FINAL_REPORT_010.md`](RC1_REMEDIATION_010/reports/00_FINAL_REPORT_010.md) | 011 前授权准备；3 项 P1 残余修复仅在独立分支，51/51 SIMULATED，AUTH-PREP COMPLETE / STOPPED |

### 5.3 必须保留的验证边界

- 本目录中的报告、模板、Agent 自评和本索引均**不构成独立第三方审查或独立签字**；DSH 七份独立审查交付物仍须单独完成。
- 所有 JVM/Robolectric 结果只能按 `SIMULATED` 读取；真实 Android 11 `SigningDetails`、真实 ARM64、MG4X 8155P 实车和车辆控制均为 `NOT_TESTED`。
- 冻结条件保持：**P0-01/P0-02 FAIL/OPEN；PR #1 HOLD；PR #2/#3 禁止合并；G0 FAIL；P6 暂停；E1–E7 未授权**。本归档不构成任何工程实施授权。

## 6. PR #1/#2/#3 准入与 DSH 独立审查交接：E0 只读证据包

入口：[`E0_PACKAGE/`](E0_PACKAGE/)（16 个文件，全部入库；原 ZIP SHA-256 `8385175646633aebd8dd3ecabd1cbac909846f30652c95207f9a65697f2948b4`）

| 入口 | 可复核内容 |
|---|---|
| [`E0_PACKAGE/PR_ADMISSION_MATRIX.md`](E0_PACKAGE/PR_ADMISSION_MATRIX.md) / `.csv` | PR #1/#2/#3 的独立准入矩阵（E0-05）：各 PR 的 HOLD / 禁止合并判据与证据指针 |
| [`E0_PACKAGE/DSH_INDEPENDENT_REVIEW_HANDOFF.md`](E0_PACKAGE/DSH_INDEPENDENT_REVIEW_HANDOFF.md) + `DSH_DELIVERABLE_REGISTER.csv` | DSH 七份独立审查交付物登记、审查交接范围与“不代签/不预判”边界 |
| [`E0_PACKAGE/P0_01_ENTRY_BYPASS_EVIDENCE_LEDGER.md`](E0_PACKAGE/P0_01_ENTRY_BYPASS_EVIDENCE_LEDGER.md) / `.csv` | P0-01 OPEN_APP 入口旁路证据台账 |
| [`E0_PACKAGE/P0_02_GIT_SIGNING_ASSET_LEDGER.md`](E0_PACKAGE/P0_02_GIT_SIGNING_ASSET_LEDGER.md) / `.csv` | P0-02 Git 签名资产/历史密钥风险台账 |
| [`E0_PACKAGE/GATE_LEDGER.md`](E0_PACKAGE/GATE_LEDGER.md) + `GATE_BLOCKER_MATRIX.csv` | G0/G1… 门禁与阻断项矩阵：PR #1 等待独立审查、PR #2 因 P0-01、PR #3 因 P0-02/历史密钥风险 |
| [`E0_PACKAGE/EXECUTION_RECORD.md`](E0_PACKAGE/EXECUTION_RECORD.md) + `E0_EVIDENCE_SNAPSHOT.json` + `UNVERIFIED_CAPABILITIES.csv` | 本轮只读执行记录、证据快照和未验证能力清单 |
| [`E0_PACKAGE/README.md`](E0_PACKAGE/README.md) + `DELIVERY_MANIFEST.csv` + `SHA256SUMS.txt` | 包说明、交付清单与可重算的 SHA-256 校验清单 |

**边界：**E0 是只读文档/台账包，不是 DSH 独立审查结论，也不替代独立签字。任务书与 E0 台账均把 PR #1 记为 HOLD（等待独立审查，远端实时状态 UNKNOWN），PR #2/#3 禁止合并；本仓库仍只归档原文，不构成放行。
