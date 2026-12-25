# J. Git Diff、原始日志与证据包报告（MG4X-RC1-REMEDIATION-005）

## J-1. Git 状态与提交元数据

| 项 | 值 |
|---|---|
| 工作树 | `/home/user/Doubao/chats/38461947471314178/MG4X-NavVoice-Lab-wt/remediation005` |
| 分支 | `feature/rc1-remediation-005` |
| HEAD | `d2d496c62e7e53bcc60aa769e40d3b454fa8e366` |
| 父提交 | `a2c9d116bcb1db82dac34e384aa36ee001726758`（004 整合提交） |
| tree | `50c4809bdf33fc48a8425a6fa324a75d9e475f0f` |
| 提交时间 | 2026-12-25T23:01:21+08:00 |
| 提交信息 | `fix(rc1-remediation-005): signed release auth, concurrent audit chain, real-model evidence, endpoint redaction, sherpa lifecycle and ABI fail-closed` |
| 工作树状态 | clean（`git status --short` 为空；`logs/02_final_git_protection.log`） |
| 变更规模 | 27 files changed, 2451 insertions(+), 394 deletions(-) |
| 完整 diff | `patches/005_remediation_full.patch`，SHA-256 `56d0a81ec6762d178e2fc9c2fa96eebb9caf280fe18ed91c1525f0b086c555aa` |
| 提交 patch | `patches/005_remediation_commit.patch`，SHA-256 `6a90e78dfd3e8d789008ebea3e15dcc2a97563904b496be756a26bde00a7cb0f` |
| 文件清单/diffstat | `patches/005_changed_files.txt`、`patches/005_diffstat.txt` |
| 元数据文件 | `evidence/git_commit_metadata.txt` |

## J-2. 基线保护复核（全部通过）

- 主仓 `MG4X-NavVoice-Lab`：分支 `feature/ai-copilot-2.0-rc` @ `c591455aeb0f6362a4360c93101017e9e83bb735`；tag `v2.0.0-rc1` 指向同一提交；主仓工作树 clean。
- 受保护 refs：
  - `feature/ai-copilot-2.0-rc` = `c591455a...`
  - `feature/doubao-navigation-ai` = `c253c2ed76fc4c21507f5181c6d7c80bb221f0be`
  - `feature/rc1-gateway-security` = `c1c6bcad9e069d3f5ff12baa1f16cea34d238efc`
  - `feature/rc1-remediation-003-integration` = `a2c9d116bcb1db82dac34e384aa36ee001726758`
  - `feature/rc1-sherpa-lifecycle-hardening` = `e2a48739e88d44ca95960272188e8109cd4c2898`
  - `feature/release-pipeline-integrity` = `b4e560bebbd57425715c75fcb546611f9d530089`
  - `feature/rc1-review-004` = `87db5f9af27bd7f48b1caf6e7c0f107dff9128a7`（独立审查分支，不是 005 父链；`git merge-base --is-ancestor` 对 HEAD^ 为 no，属预期）
  - `feature/rc1-remediation-005` = `d2d496c62e7e53bcc60aa769e40d3b454fa8e366`
- RC1 APK：`COPILOT_RC_DELIVERY/APK/MG4X-AI-Copilot-2.0.0-rc1.apk` SHA-256 `bf2c7fe9db3b6d8e4a67f8967f8c59612029534a8b51b3f9b625b1692dd4f1e6`（未变）。
- RC1 `SHA256SUMS`：`cd1ff6e253323e7bdb140389262f89f7b16fd05fa81920fb784cf03b2e9c79a6`（未变）。
- 004 证据包 SHA-256 `64c46f13699264f142e7379c6dcd20a94ddddb9eb51c975f7e404a4005bee1a5`（未变）。
- 未生成 RC4、未发布 APK、未执行密钥轮换、未覆盖 Windows 现场；未改动 Launcher 5.2 / Control 1.36 / 稳定分支 / RC1 原始 APK。
- 仓库无 005 新增私有签名密钥：`git ls-files` 中 `copilot-core/src/test/resources/test-tls.p12` 是基线已有的本地 TLS 测试 fixture（密码 `changeit`，仅测试用，非 APK 发布证书）；`release_authorization_public_DEV_005.pem` 是公钥；005 私钥未入库（Windows 测试临时私钥验证后删除）。

## J-3. 原始日志清单（`logs/`）

| 文件 | 说明 | SHA-256（完整清单见 `SHA256SUMS.txt`） |
|---|---|---|
| `01_baseline.log` | 005 启动基线核验 | 见 `SHA256SUMS.txt` |
| `02_final_git_protection.log` | 最终 Git/受保护 refs/RC1 哈希复核 | 见 `SHA256SUMS.txt` |
| `10_governance_tests_initial.log` | governance 首轮（21 项） | 见 `SHA256SUMS.txt` |
| `10_governance_tests_final.log` | governance 最终 22/22 OK | `8a144db42a7df501ae0a4458b9d1ee0b8832f50c13d16a72a2fce88d6a7a0a93` |
| `gov_tests.log` | 旧 governance 日志 22/22 | 见 `SHA256SUMS.txt` |
| `t1_sherpa3.log` | T1 Java 全量 220/220、0 失败 0 跳过 | `deec37c7599d35c8a95cddd721930c82786b7e791376dcef87625325db32130f` |
| `t2_build.log` | T2 `:android-app:assembleRelease` BUILD SUCCESSFUL in 41s | `917e96baa46b1c242d01b1a608afaac50c4799bf272a85b90171f7e9d1057ea1` |
| `50_windows_field_and_validation_evidence_005.log` | Windows 现场只读与隔离验证汇总 | `5de43fc93490c399c150a4419d745f51af812006919733d981bdb81d147db921` |
| `51_windows_field_readonly_detail_005.log` | Windows 现场只读细节 | `f7cc17072658c0106233a72f2bea874a3b22874f5e5dc4b30e344bcaaa1eda02` |
| `52_windows_governance_tests_pass.log` | Windows governance 22/22 通过 | `f490a9be441c75cf24e036793669d3bfdae0a76e57748abb72a28424baede0db` |
| `53_windows_governance_tests_first_attempt.log` | Windows governance 首轮失败记录 | `42ff996a94180a7e6b37165ce0b23aca837110cd591f9d91b84ec0510bf9be83` |
| `54_windows_instance_validation_final.log` | Windows 隔离实例 19/19 通过 | `465e0d678776d70131eec66091e44bcead1965c870f95d51a1bc6c091af4b5af` |
| `55_windows_instance_validation_first_attempt.log` | 隔离实例首轮失败记录 | `eafdad6dcd5df96c025154e5d5cb3b15a132d18d72a6889db0ea3d9c2c0f04f7` |
| `56_windows_validation_summary.json` | 19 项检查结果 JSON | `4ff31d9d380639723cc70e6bec94200e90d7c26bffa6829233af77a44e153f0c` |
| `57_windows_validation_audit.jsonl` | 审计链 4 条记录 | `be9c06e758721041e9b41f7e6aa0b25551b5f03cbbee6f8a9b238727ac8511a7` |
| `58_windows_field_copilot_history_005.log` | 现场 proxy.log 历史/备份/23:03 只读复核 | `7df130162319f8c6f147bad9e2e2e1ae8298e7db63b9f740881e0313905a9304` |
| `60_16k_005_build_sha256.log` | 005 未签名构建 APK SHA-256 | 见 `SHA256SUMS.txt` |
| `61_16k_005_before_check.log` | 对齐前检查（失败退出码 1） | 见 `SHA256SUMS.txt` |
| `62_16k_005_align.log` | `align_apk_16k.py --in-apk --out-apk` | 见 `SHA256SUMS.txt` |
| `63_16k_005_aligned_sha256.log` | 对齐后未签名 APK SHA-256 | 见 `SHA256SUMS.txt` |
| `64_16k_005_after_align_check.log` | 对齐后检查 ok=true | 见 `SHA256SUMS.txt` |
| `65_16k_005_keygen.log` | 临时测试密钥生成日志 | 见 `SHA256SUMS.txt` |
| `66_16k_005_test_cert.log` | 临时测试证书详情 | 见 `SHA256SUMS.txt` |
| `67_16k_005_sign.log` | `apksigner sign` 日志 | 见 `SHA256SUMS.txt` |
| `68_16k_005_verify.log` | `apksigner verify --print-certs` | 见 `SHA256SUMS.txt` |
| `69_16k_005_signed_sha256.log` | 临时测试签名 APK SHA-256 | 见 `SHA256SUMS.txt` |
| `70_16k_005_signed_check.log` | 签名后 16KB 检查 ok=true | 见 `SHA256SUMS.txt` |
| `release_pipeline_005.zip` | 发送 Windows 验证的发布链源码包 | `542fd761d287ad30d8c4ba4e05dc5d52a322bed275211452c1763366c9ee6aeb` |

## J-4. 证据文件与证据包

`evidence/` 目录（打包入 `RC1_REMEDIATION_005_Evidence.zip`）：

- `git_commit_metadata.txt`
- `16k_005/16k_before.json`、`16k_after_align.json`、`16k_signed.json`、`entry_consistency.json`
- 不打包大体积临时 APK（`005-unsigned.apk`、`005-aligned-unsigned.apk`、`005-aligned-signed-TEST-ONLY.apk`、`.idsig`）与解压目录，以遵循“不发布 APK”并为证据包减重；这些临时文件仅保留在本地 `evidence/16k_005/` 作核验，**不是发布物/RC4**，签名证书是 `CN=MG4X Review005 NonProduction 16KB Validation ONLY` 临时测试证书，验证用私钥已删除。

`RC1_REMEDIATION_005_Evidence.zip` 包含：`reports/` 全部 Markdown、`logs/` 全部原始日志（含 release_pipeline_005.zip）、`patches/`（full diff、commit patch、diffstat、changed files）、`evidence/`（JSON + metadata）；SHA-256 记录在 `SHA256SUMS.txt` 和最终回复中。

## J-5. 未纳入证据包/未执行事项

- T3/T4/T5 未执行；未连接真实 ARM64 Android 设备或 8155P 车机；未做真实 Sherpa native/ASR/TTS/AudioFocus 运行。
- 未部署/覆盖 Windows 现场注入器；现场只读证据来自快照。
- 外部独立审查未签署（I 报告 `BLOCKED/NOT_SIGNED`）。
- 未生成 RC4、未发布 APK、未执行密钥轮换、未修改 RC1/Launcher 5.2/Control 1.36/受保护分支。

## J-6. 复现命令（供外部审查）

```bash
# 工作树与 diff
git -C /home/user/Doubao/chats/38461947471314178/MG4X-NavVoice-Lab-wt/remediation005 status --short
git -C /home/user/Doubao/chats/38461947471314178/MG4X-NavVoice-Lab-wt/remediation005 show --stat --oneline d2d496c62e7e53bcc60aa769e40d3b454fa8e366
git -C /home/user/Doubao/chats/38461947471314178/MG4X-NavVoice-Lab-wt/remediation005 diff --binary a2c9d116bcb1db82dac34e384aa36ee001726758..d2d496c62e7e53bcc60aa769e40d3b454fa8e366
sha256sum /home/user/Doubao/chats/38461947471314178/COPILOT_RC_DELIVERY/APK/MG4X-AI-Copilot-2.0.0-rc1.apk
```