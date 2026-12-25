# 11. 007 证据包与 SHA-256 清单

## 1. 交付目录

`/home/user/Doubao/chats/38461947471314178/RC1_REMEDIATION_007/`

- `reports/`：00–11 共 12 份报告（本文件为索引）。
- `logs/`：基线、Windows 现场只读快照、Python 治理测试、JVM 全量测试、CI test/production 日志。
- `patches/007_code.patch`：007 提交相对 006 的完整 diff。
- `evidence/`：
  - `ci_007_test_report.json` / `ci_007_production_report.json`
  - `ci_007_artifacts/`（pre/post align JSON、post_sign_16kb JSON、CI 日志副本，不含大 APK/ELF 解包目录）
  - `windows_validation_007/`（Windows 隔离验证日志与 `validation_summary_007.json`）
  - `windows_validation_007_artifacts.zip`
  - `release_pipeline_007_code.zip`
  - 本地大目录 `ci007_test_work/`、`ci007_production_work/`（构建/对齐/测试签名 APK 与解包 ELF，约 405 MB）保留在本机用于复核，**不纳入证据 zip**；其中已复制小体积 JSON/日志到 `ci_007_artifacts/`。

证据 zip：`/home/user/Doubao/chats/38461947471314178/RC1_REMEDIATION_007_Evidence.zip`（46 条目，约 193 KB；不含 `ci007_*_work` 大目录）。证据包自身 SHA-256 记录在外置 `RC1_REMEDIATION_007_Evidence.zip.sha256`；文件级清单见 `SHA256SUMS_007.txt`。

## 2. 关键哈希

| 对象 | SHA-256 |
|---|---|
| RC1 APK（冻结，未变） | `bf2c7fe9db3b6d8e4a67f8967f8c59612029534a8b51b3f9b625b1692dd4f1e6` |
| 007 提交 | `86073c09401e4bbe814446228aab24a7a438d6fa` |
| `patches/007_code.patch` | `667029bf08138898ae05d24a2a0238b33727274474e4bf4c8814688ab9da4f3e` |
| `evidence/release_pipeline_007_code.zip` | `6e44c626467ae929806e2fc51b220bc5eb2b40bd88f240b8d0b223b70174fa92` |
| `evidence/windows_validation_007_artifacts.zip` | `c1869a17d26eeaf9c343c9611c91ca028f7f729cab1d257ac938188b220d7d3e` |
| 007 unsigned APK（CI 重建） | `7d3343d39b0d0f2ce33fbc4120cc961d571c608ea1ea6b8f1b26910ea1209b60` |
| 007 aligned APK（CI 副本） | `437133ad1b7862712cd724b73f31531704fcd33e01c7a153124161cee1a349ea` |
| 007 signed test-only APK（SIMULATED，未发布） | `5f515c1e7f424a160b7ee2af41d85925f2996d1f32621d27d77d047859b354f4` |
| 现场 `proxy_server.py`（2026-12-25 23:51 快照） | `4c73b0a0d54faf5def65c780e14e98269c83b2bd69539cf49ea16c09a91189d3` |
| 现场 `store_rules.json`（23:51 v404 快照） | `15ebfc85de43f03edf5c76dafe08fb54ae872669dddbb4c0cad2f8e1838e1bd8` |
| 现场 `proxy.log`（23:51 快照） | `6fc9a74d2d2b158531d2f52896a0d5943f4774f54ef3c16cc79cf4b50bbf45fa` |

完整文件清单见 `SHA256SUMS_007.txt`（对 `reports/`、`logs/`、`patches/`、`evidence/` 中非大目录文件逐文件计算 SHA-256）。

## 3. 复现命令（VM 环境）

```bash
# 治理测试
cd MG4X-NavVoice-Lab-wt/remediation007/release-pipeline
python3 tests/test_governance_006.py     # 17/17
python3 tests/test_governance.py         # 26/26

# JVM 全量（223/223）
cd ..
bash scripts/build_and_test.sh

# CI test / production
export JAVA_HOME=/home/user/tools/jdk17
export ANDROID_HOME=/home/user/tools/android-sdk
export PATH="$JAVA_HOME/bin:$PATH"
python3 release-pipeline/ci/release_006_pipeline.py --mode test \
  --work-dir /tmp/ci007_test --report /tmp/ci007_test_report.json
python3 release-pipeline/ci/release_006_pipeline.py --mode production \
  --work-dir /tmp/ci007_prod --report /tmp/ci007_prod_report.json   # 预期退出 3 / NOT_CONFIGURED
```

Windows 隔离验证脚本：`release-pipeline/tests/windows_instance_validation_007.py --release-pipeline <隔离副本> --instance <隔离实例目录> --keys-outside <注入器外密钥目录>`（详见 `04` 报告）。

## 4. 边界

- 证据包不包含任何私钥/`_secrets.json`/`_recovery.json` 内容，也未对其计算哈希。
- 不包含生产 HSM/KMS 凭据或生产证书（不存在）。
- 不包含发布 APK；CI signed APK 为临时测试证书 SIMULATED，仅位于本地工作目录，不发布。
- 外部独立审查签署为空；本证据包不能作为外部审查已完成或 ARM64 准入通过的证明。
- 本阶段任务已完成并停止，后续需新授权。