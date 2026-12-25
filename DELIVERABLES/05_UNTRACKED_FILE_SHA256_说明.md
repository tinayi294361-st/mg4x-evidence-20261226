> **更新（2026-12-26）**：1,243 行全表现已入库，见 [`LARGE/UNTRACKED_FILE_SHA256.csv`](../LARGE/UNTRACKED_FILE_SHA256.csv)（419,310 B，SHA-256 `ca60d700538c54c90a48cb27fc0df60e70ea8ce77ac13a396611654df5b5a596`），GitHub blob 与本地 `git hash-object` 一致。下文“为什么这里没有 1,243 行全表”为当时的历史说明，现已过时；aka 链接保留作镜像。

# UNTRACKED_FILE_SHA256.csv 说明（第 5 项交付物）

本文件是 9 项交付物中第 5 项 `UNTRACKED_FILE_SHA256.csv` 的 GitHub 可读说明页。

## 为什么这里没有 1,243 行全表

原始 `UNTRACKED_FILE_SHA256.csv` 为 **419,310 字节 / 1,243 行数据 + 1 行表头**，超过本归档逐字提交时的单文件文本体积管理限制，因此未直接把全文贴入本仓库。原文可通过以下任一路径逐字获取：

| 获取方式 | 地址 |
|---|---|
| GitHub 仓库全文（已入库） | [`LARGE/UNTRACKED_FILE_SHA256.csv`](../LARGE/UNTRACKED_FILE_SHA256.csv) |
| 直接下载（aka 直链，公开可读，镜像） | https://aka.doubaocdn.com/s/PcGw9l6aTu |
| 完整证据包 ZIP（含本 CSV + raw/00–16 + SHA256SUMS） | https://aka.doubaocdn.com/s/5xasSQDO9J |
| 合并全文 Markdown（874 KB，含全部交付物正文） | https://aka.doubaocdn.com/s/8S0p3bNIRF |
| 统一证据门户单页 HTML | https://aka.doubaocdn.com/s/eWp928H4KW |

## 文件身份（SHA-256）

- 文件名：`UNTRACKED_FILE_SHA256.csv`
- 大小：419,310 字节
- SHA-256：`ca60d700538c54c90a48cb27fc0df60e70ea8ce77ac13a396611654df5b5a596`
- 完整证据包 `MG4X-REPO-INTEGRITY-INCIDENT-001_evidence.zip` SHA-256：`0018f7fc90624a9bdac7411b79fa1a75a28965fc74456314318a93c22bd88c3a`

## 列定义（表头）

```
entry_id,untracked_entry_path,relative_path,git_mode,file_type,size_bytes,sha256,git_blob_oid,worktree_sha256_match,worktree_mtime_cst,committed_in_3470727c
```

| 列 | 含义 |
|---|---|
| `entry_id` | 9 个未跟踪条目编号 UT-01 … UT-09 |
| `untracked_entry_path` | 该条目在仓库中的相对目录 |
| `relative_path` | 逐文件相对仓库根的路径 |
| `git_mode` | git 文件模式（100644 / 100755） |
| `file_type` | 文件类型（如 regular_file、symlink 等） |
| `size_bytes` | 字节数 |
| `sha256` | 工作树内容 SHA-256（01:40:54–01:45:15 现场口径） |
| `git_blob_oid` | 对应 git blob 对象 OID |
| `worktree_sha256_match` | 工作树内容与该 blob 是否一致（YES / NO） |
| `worktree_mtime_cst` | 工作树 mtime（UTC+8） |
| `committed_in_3470727c` | 是否已在 `3470727c…` 以 A 状态入库 |

## 9 个条目聚合（逐条汇总）

| ID | 相对路径 | 文件数 | 字节 | 聚合 SHA-256 |
|---|---|---:|---:|---|
| UT-01 | `docs/plans/` | 80 | 1,023,193 | `2b8323d718a856455e992e2b0ba907539fe7a9738d1e4ad4843d078f02f5d060` |
| UT-02 | `legacy/MG4X-AppBridge-CrashSentinel/p0-remediation-doubao-01/` | 48 | 277,030 | `7b1c9dcf87573020b047495ec20fe8d316131cf055e10371543e85d6a90612aa` |
| UT-03 | `legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-007/` | 269 | 2,356,056 | `5c322e925498e3788a62202fc0e4b8afd4c08d6b697b7903d0904f47f2cb0418` |
| UT-04 | `legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-008/` | 270 | 2,387,433 | `a599f0c5f553d60892e542e5a7604c4e16ec7a439272f41e06e63ff5105d69e2` |
| UT-05 | `legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-009/` | 271 | 2,419,020 | `ba98629c0bbbd8118d9cf63cc7c41353cb6ef66f25b89f18c32fffc7b41d8773` |
| UT-06 | `legacy/MG4X-NavVoice-Lab/deliverables/rc1-remediation-007/` | 58 | 355,812 | `e8e456cc07ef913346f6de44c886342d03886284ca146161067087c3f9f0f605` |
| UT-07 | `legacy/MG4X-NavVoice-Lab/deliverables/rc1-remediation-008/` | 81 | 1,477,840 | `d85a0289e084832fc09b11c1b41a96719fd8c6be2c9f5aacaebfdae8266a5e79` |
| UT-08 | `legacy/MG4X-NavVoice-Lab/deliverables/rc1-remediation-009/` | 163 | 3,527,298 | `86cfdd0660e682eca33413a886e87500a0ac77db2dc0cfedc27305ebf6068f04` |
| UT-09 | `legacy/MG4X-NavVoice-Lab/deliverables/rc1-vs-009-code-diff/` | 3 | 657,040 | `372cb7a540ae05e47789885af027b32c74d17a1f992c234efcf2565c13227ead` |
| **合计** | | **1,243** | **14,480,722** | 逐文件 SHA-256 见原始 CSV |

聚合 SHA-256 定义：对该条目下所有文件按相对路径排序，逐行 `"<sha256>␠␠<相对路径>\n"` 串联后再取 SHA-256。

## 样本行（前 3 行 + 末 1 行）

```
UT-01,docs/plans/,docs/plans/MG4X-COCKPIT-INTEGRATION-AUDIT/BLOCKER_REGISTER.md,100644,regular_file,17434,1e50a2adb61aa4fc5b913574cc2b8e292bf98eaf60d186a4b093fc65d5ceee59,d7923fd4954e05a6cc927cf334651aabad8e44a8,YES,2026-12-25T23:12:27+08:00,YES
UT-01,docs/plans/,docs/plans/MG4X-COCKPIT-INTEGRATION-AUDIT/BUILD_COMPATIBILITY_MATRIX.csv,100644,regular_file,10315,5fe439b80607025400236c3895e78d315f1c92c970394acc7a6d3b1aae59d0da,f8a8c8781cc29bbd3d0bfa262ff2b28e2ae6b32c,YES,2026-12-25T23:08:19+08:00,YES
UT-01,docs/plans/,docs/plans/MG4X-COCKPIT-INTEGRATION-AUDIT/DUPLICATE_AND_CONFLICT_REPORT.md,100644,regular_file,12271,41fa8add4a595eca1692840f70320573df95b5974fde048dbfd518af656bd275,4a236d4f4fdda33f4ee4eb9b6654153e30b97dc7,YES,2026-12-25T23:11:50+08:00,YES
UT-09,legacy/MG4X-NavVoice-Lab/deliverables/rc1-vs-009-code-diff/,legacy/MG4X-NavVoice-Lab/deliverables/rc1-vs-009-code-diff/diff_RC1_to_009.patch,100644,regular_file,578998,46edff2a8092fa718217d2c7898da02772ad405e24e79a8af0fb9b817e005c23,3b02c410184ff0fde72dd240a07dfabcf70b575e,YES,2026-12-26T01:29:00+08:00,YES
```

## 关联事实（与主报告一致）

- 9 个条目共 **1,243 个文件 / 14,480,722 字节**，全部在 `3470727c…`（2026-12-26 01:50:58）中入库；1,242 个文件的 blob sha256 与 02:06 工作树一致。
- 唯一 `worktree_sha256_match=NO`：`docs/plans/README.md`（02:04:56 被第二轮写入修改）。
- 主证据 cutoff：2026-12-26 02:14:00 +08:00；post-cutoff 追加至 02:21:35。
- 完整 9 项交付物判定：见 `DELIVERABLES/01_INCIDENT_EXECUTIVE_SUMMARY.md`。

---

*本说明页不修改任何原始证据；原始 CSV 的 SHA-256 见上，可用 `sha256sum` 对比下载文件。*
