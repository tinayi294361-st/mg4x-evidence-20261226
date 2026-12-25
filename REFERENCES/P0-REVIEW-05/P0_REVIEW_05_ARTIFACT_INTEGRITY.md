# P0_REVIEW_05_ARTIFACT_INTEGRITY

- 范围：`/home/user/Doubao/chats/38461970002679042/P0-REVIEW-04/`（REVIEW-04 交付目录）
- 本轮仅只读检查；未修改、未重打包、未重新上传 REVIEW-04 文件。
- 原始核验输出：`P0-REVIEW-05/logs/artifact_integrity.txt`、`P0-REVIEW-05/logs/artifact_diff_and_zip_coverage.txt`
- 目标分支：`review-04/integrated` @ `25f47b31bd9fa8ae21a36cae78883f4e7b2b09e9`

## 1. 8 份指定审查材料存在性、大小与 SHA-256

8 份文件均真实存在、非空、可读取，命名与任务清单完全一致：

| 文件 | 存在 | 大小（bytes） | SHA-256 |
|---|---:|---:|---|
| `P0_REVIEW_04_CODE_DIFFS.zip` | 是 | 82,073 | `1943ff5fd04f850a7ce7cc8bdfb15f4d438650c71701f8c0d88844d4006350a1` |
| `P0_REVIEW_04_TEST_OUTPUTS.zip` | 是 | 81,392 | `6a8a3943bce18d773f3c01c7c2946c27ee4684459bcdcb7ae5c7e4ddb24a1bda` |
| `SHA256SUMS.txt` | 是 | 9,356 | `3da5126520520bcf27ee651b741a22cd45c9cbb7d85df4187c50432d44f92f1d` |
| `OPEN_APP_GATE_FINAL_TESTS.md` | 是 | 10,380 | `b9e28f7484027c4f956d6ca2695144767e02c5e373f00d0d573fe80ed7813bbf` |
| `CI_VERSION_FINAL_TESTS.md` | 是 | 5,180 | `b6dac6af0839ec83e3ac5709414976ef089027d0a406de8daa198e7a4a3dea45` |
| `P0_INTEGRATED_BUILD_VALIDATION.md` | 是 | 13,364 | `d4a7c2ca7d456188ae54c84f528a244c56e868f7925fbcf1468215603a58ecee` |
| `V2_SIGNING_DETAILS_E2E_PLAN.md` | 是 | 14,736 | `4e4f9331151f1e5444843e2e6480dd4791a24950df0faac66565293be98b8abc` |
| `PR3_SIGNING_CLEANUP_PLAN.md` | 是 | 6,793 | `9342d0dea4553da9dea2209a1ca99b86695d30da76fb49fbf3c67b9f41f8cafa` |

补充：REVIEW-04 目录总计 78 个文件，除上述 8 份外还包括 `P0_REVIEW_04_FINAL_REPORT.md`、`GITHUB_ACTIONS_RUNNER_EVIDENCE_V3.md`、`diffs/`、`evidence/` 等 70 个文件。所有 78 个文件均纳入清单覆盖范围（清单自身除外）。`evidence/release_apk_absence.txt` 为 0 bytes，是“Release 无凭据时无 APK 输出”的空内容证据文件，属于有意保留的 0 字节证据，不在 8 份指定材料内。

## 2. ZIP 完整性与内容覆盖

| ZIP | `testzip()` | entry 总数 | 文件 entry | 目录 entry | 重复 entry | CRC 读取 | 与磁盘集合对应 |
|---|---:|---:|---:|---:|---:|---|---|
| `P0_REVIEW_04_CODE_DIFFS.zip` | `None`（无损坏） | 16 | 14 | 2 | 0 | 全部成功，无异常 | 14 个文件与 `diffs/`、`evidence/patches/` 及 5 个固定证据文件完全相等；无缺失、无多余 |
| `P0_REVIEW_04_TEST_OUTPUTS.zip` | `None`（无损坏） | 71 | 63 | 8 | 0 | 全部成功，无异常 | 63 个文件与 `evidence/` 下磁盘文件集合完全相等；`disk_not_in_zip=[]`、`zip_not_on_disk=[]` |

ZIP 内差异文件与目标分支真实 Git 差异的反向核对（`git diff --binary <base> <target>` 与 ZIP 内文件逐一比较 SHA-256）：

| ZIP 内文件 | Git 比较范围 | 重新计算的文件 SHA-256 | 是否一致 |
|---|---|---|---:|
| `diffs/01_A_OPENAPP_GATE.patch` | `40393b6 → 672ade9` | `d1b6f4cdda0b90b10262ab6a0285f48ac801c8dc0d2ecd39d72c617fdb45571f` | 是 |
| `diffs/02_C_SIGNING_CLEANUP.patch` | `672ade9 → ced2479` | `80e92d9e07973b646eebf57d77e40a549c86c43fbb40dfbb8901a865b7fe9878` | 是 |
| `diffs/03_B_CI_VERSION.patch` | `ced2479 → 7b29afe` | `c86b5b76e48d4c64c3fae842ce0f407f969141b15f72b5c1a87f902a3278b84b` | 是 |
| `diffs/04_REVIEW04_SHORTCUT_TESTS.patch` | `7b29afe → 25f47b3` | `6580030d2225ae3ec96cd7b78f15add600bd9961f28c723ffcd9c456fe913527` | 是 |
| `diffs/P0_REVIEW_04_FULL_INTEGRATED.diff` | `40393b6 → 25f47b3` | `eee9032db348b164220debae86052f1b7824f6239204a58945c19e1ef950e4a2` | 是 |

该核对证明代码差异包不是人工拼写的摘要，而是与目标任务提交链的真实 Git 差异逐字节一致。

## 3. `SHA256SUMS.txt` 覆盖与逐项重算

| 核验项 | 结果 |
|---|---|
| 清单行数 / 可解析条目 | 77 / 77 |
| 非法格式行 | 0 |
| 重复路径 | 0 |
| 清单中的缺失文件 | 0 |
| 重新计算 SHA-256 不一致项 | 0 |
| 磁盘文件（除清单自身）但不在清单中 | `[]`（无） |
| 在清单中但磁盘不存在 | `[]`（无） |
| 是否覆盖全部 8 份指定材料 | 是；8 份指定材料均在其中且哈希一致 |
| `all_manifest_entries_ok` | `True` |

## 4. 报告中的提交 SHA 一致性

对报告正文检索目标提交 `25f47b31bd9fa8ae21a36cae78883f4e7b2b09e9`：

| 文件 | 是否包含目标 SHA | 结论 |
|---|---:|---|
| `P0_INTEGRATED_BUILD_VALIDATION.md` | 是 | 多处引用 `25f47b31...`，与目标分支一致 |
| `OPEN_APP_GATE_FINAL_TESTS.md` | 是 | 引用 `25f47b31...`，与目标分支一致 |
| `CI_VERSION_FINAL_TESTS.md` | 是 | 引用 `25f47b31...`，与目标分支一致 |
| `P0_REVIEW_04_FINAL_REPORT.md` | 是 | 引用 `25f47b31...`，与目标分支一致 |
| `V2_SIGNING_DETAILS_E2E_PLAN.md` | 否 | 为签名 E2E 方案文档，正文未嵌入整合提交 SHA；无冲突 SHA |
| `PR3_SIGNING_CLEANUP_PLAN.md` | 否（正文以 PR #3 head/文件元数据为主） | 方案文档；无冲突 SHA |
| `GITHUB_ACTIONS_RUNNER_EVIDENCE_V3.md` | 未作为目标提交声明 | 记录远端 Actions 证据，不构成提交 SHA 冲突 |

未发现报告之间互相矛盾的整合 SHA。

## 5. 结论

**B. 交付材料完整性：PASS。**

8 份指定审查材料真实、完整、非空、可读取；两个 ZIP 可完整列出目录且 CRC 无损坏，文件集合与磁盘证据完全一致；代码差异包与目标分支真实 Git diff 逐字节一致；`SHA256SUMS.txt` 覆盖全部交付文件且逐项重算全部一致；报告引用的整合 SHA 与目标分支一致。未发现缺失文件、重复文件或命名不一致。