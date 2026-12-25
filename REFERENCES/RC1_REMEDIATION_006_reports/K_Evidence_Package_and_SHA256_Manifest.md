# K. 完整证据包及 SHA-256 清单（MG4X-RC1-REMEDIATION-006）

**状态：证据收集与打包 PASS（证据包 `RC1_REMEDIATION_006_Evidence.zip` 已生成；大体积构建测试 APK 留在 OUT 工作目录，不纳入 ZIP，但其逐文件 SHA-256 已纳入清单）。**

## K-1 证据包内容

压缩包：`/home/user/Doubao/chats/38461947471314178/RC1_REMEDIATION_006/RC1_REMEDIATION_006_Evidence.zip`

包含：
- `reports/`：`00_FINAL_REPORT.md`、`A`～`K` 全部报告、`EVIDENCE_INDEX.md`；
- `logs/`：基线/最终保护、治理测试（VM/Windows）、JVM 全量、CI test/production 阻断、Windows 现场调查/投递摘要/隔离验证/最终快照（`01`、`02`、`10`、`11`、`20`、`30`、`31`、`40`～`45`）；
- `patches/`：`006_remediation_full.patch`、`006_diffstat.txt`、`006_changed_files.txt`、`005_remediation_full_for_external_review.patch`、`006_release_pipeline_code.zip`；
- `evidence/`：`ci_006_report.json`、`ci_006_production_mode_report.json`、`ci_006_work_artifact_hashes.txt`、`006_git_commit_metadata.txt`、`windows006/`（Windows 证据压缩包与解压后的总结/审计/日志/清单）；
- 根目录 `SHA256SUMS.txt`：包内除自身外所有文件的 SHA-256 清单。

**不纳入 ZIP 的大体积工作产物**（保留在 `RC1_REMEDIATION_006/ci_006_work/` 与 `ci_006_prod_block_work/`，共 4 份 APK ~59MB 等；未发布）：
- unsigned APK SHA-256 `7d3343d39b0d0f2ce33fbc4120cc961d571c608ea1ea6b8f1b26910ea1209b60`，59,189,327 bytes；
- aligned APK SHA-256 `437133ad1b7862712cd724b73f31531704fcd33e01c7a153124161cee1a349ea`，59,243,882 bytes；
- signed test-only APK SHA-256 `599aea06c2894fdee26c618d5d2a9d499e794ea6d6429bcc38703304bc369362`，59,252,233 bytes（仅临时测试证书，未发布）；
- 大产物逐文件清单：`evidence/ci_006_work_artifact_hashes.txt`（已纳入 ZIP）。

## K-2 关键原始证据 SHA-256（摘要）

| 文件 | SHA-256 |
|---|---|
| `patches/006_remediation_full.patch` | `86bf625ea403769ddb9f617e2b1c44fe7e9f72d81ab57fa08944b418eb311dd9` |
| `patches/005_remediation_full_for_external_review.patch` | `56d0a81ec6762d178e2fc9c2fa96eebb9caf280fe18ed91c1525f0b086c555aa` |
| `patches/006_release_pipeline_code.zip` | `f597c22c5c08c1dac004d1bed371f2604ee20ef555c4346d0eb4ef8268a5b179` |
| `evidence/ci_006_report.json` | `a9a80e35af18e6b4ecfe3b7fbf715da37cfea4abd4434d619830d2d888c056a1` |
| `evidence/ci_006_production_mode_report.json` | `7cca8f3404545d53e93d5b5f856904099724a03ab6a63b028f248edcd46fdbd7` |
| `logs/01_baseline.log` | `dd577b4d413afe6ea8b2b87cacd6ddcbead3846fe0cd140104527a437751aeb5` |
| `logs/02_final_git_protection.log` | `bb82a855a929657098f8a7bda337c6935e090368c14c79011aac134cd61df7a8` |
| Windows 证据 zip | `evidence/windows006/windows_006_evidence_bundle.zip`（解压内容哈希见 `SHA256SUMS.txt`） |
| RC1 APK（基线，未改） | `bf2c7fe9db3b6d8e4a67f8967f8c59612029534a8b51b3f9b625b1692dd4f1e6` |
| RC1 `SHA256SUMS`（基线，未改） | `cd1ff6e253323e7bdb140389262f89f7b16fd05fa81920fb784cf03b2e9c79a6` |
| 005 证据包（基线，未改） | `4392dacdf426c1c36ad32a50947f1782985e93815907aebfdb023b028a46631a` |
| 006 证据包 `RC1_REMEDIATION_006_Evidence.zip` | 最终值见包外 sidecar `RC1_REMEDIATION_006_Evidence.zip.sha256`（自引用包无法在包内写自身哈希） |

## K-3 复核方法

```bash
cd /home/user/Doubao/chats/38461947471314178/RC1_REMEDIATION_006
sha256sum -c SHA256SUMS.txt
sha256sum -c RC1_REMEDIATION_006_Evidence.zip.sha256
unzip -l RC1_REMEDIATION_006_Evidence.zip
```

**边界**：证据包中的日志为对应命令原始输出；`SIMULATED`/`BLOCKED`/`NOT_CONFIGURED` 字样保持原样，未将模拟/测试证书结果改写为生产结果；未包含私钥（仅 006 临时测试公钥 pem；无生产密钥；Windows 现场 `certs/keys` 未读取未纳入）。
