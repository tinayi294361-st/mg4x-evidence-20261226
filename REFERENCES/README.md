# 原始交付包索引（REFERENCES）

本目录不只是两份最终报告；已补入可公开复核的完整原始交付目录，供 ChatGPT / Muse 从 P0-REVIEW-05 的 A–G 与 RC1-REMEDIATION-005→010 修复链逐项审查。**本仓库只做原文归档，不替代独立复核，也不改变冻结状态。**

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

三个 ZIP 在导入前均经 `sha256sum -c` 校验：

| 包 | SHA-256 |
|---|---|
| `P0-REVIEW-05.zip` | `bc216a0e451d08d40d8b13c522ff40684c087f5a5669313223d957dfddfdacad` |
| `RC1_REMEDIATION_010.zip` | `59a19ec37729a1261a3e10f1986eb5496c103e5b52b434f68586083d8afb0820` |
| `RC1_REMEDIATION_005_009_reports.zip` | `63bc88a43e93ea6838e39f9c0ba482335102c25b20ff5ad26df9e2f7a04ae07e` |

工作流：[`.github/workflows/import-large-evidence.yml`](../.github/workflows/import-large-evidence.yml)，run #3 completed successfully。
