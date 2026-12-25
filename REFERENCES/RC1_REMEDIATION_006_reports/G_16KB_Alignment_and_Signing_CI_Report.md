# G. 16KB 与签名 CI 报告（006）

**状态：自动化流水线实现 PASS；test 模式全流程 `SIMULATED`（全部构建/对齐/校验步骤通过，签名仅临时测试证书）；production 模式 `NOT_CONFIGURED` 并正确阻断（退出码 3）**  
**未发布任何 APK；未修改 RC1 原始 APK；未归档生产签名密钥。**

## G-1 流水线与顺序

`release-pipeline/ci/release_006_pipeline.py` 固定顺序：
**构建 → 预对齐检查（ZIP+ELF）→ ZIP 16KB 重排（副本）→ 对齐前后内容一致性 → 签名（test 临时测试证书 / production 需 HSM，缺失即阻断）→ `apksigner verify` → 签名后 16KB + 内容一致性 → 签名后 SHA-256 → 测试发布授权生成与验证 → 证据包 JSON**。

任何步骤失败返回非 0 并停止，不生成后续发布证据。

## G-2 test 模式执行结果（`status=SIMULATED`，退出码 0）

命令：`python3 release-pipeline/ci/release_006_pipeline.py --mode test --work-dir RC1_REMEDIATION_006/ci_006_work --report RC1_REMEDIATION_006/evidence/ci_006_report.json`  
日志：`logs/30_ci_006_test_pipeline.log`；报告：`evidence/ci_006_report.json`（SHA-256 `a9a80e35af18e6b4ecfe3b7fbf715da37cfea4abd4434d619830d2d888c056a1`）。

| # | 步骤 | 状态 | 原始结果摘要 |
|---:|---|---|---|
| 1 | `build_release` | PASS | Gradle 8.2 离线 `:android-app:assembleRelease` BUILD SUCCESSFUL；未签名 APK 59,189,327 bytes SHA-256 `7d3343d39b0d0f2ce33fbc4120cc961d571c608ea1ea6b8f1b26910ea1209b60` |
| 2 | `pre_align_zip_elf_check` | PASS | `elf_16k_ok=True`, `zip_16k_ok=False`, `so_count=4`（ELF 已 16KB 对齐，但 ZIP 数据偏移未对齐：8192/12288 mod 16384） |
| 3 | `zip_realign_16kb` | PASS | 对副本重排（原 unsigned APK 未动）；`zip_16k_ok=True`, `elf_16k_ok=True`；对齐 APK 59,243,882 bytes SHA-256 `437133ad1b7862712cd724b73f31531704fcd33e01c7a153124161cee1a349ea` |
| 4 | `content_consistency_pre_vs_aligned` | PASS | 21 entries 名称/内容全部一致；dex/resources/native/other 全 true；`differences=[]` |
| 5 | `create_ephemeral_test_keystore` | **SIMULATED** | 临时测试 RSA 2048 keystore（目录 `ci_006_work/test-signing-keys`，运行后已删除）；subject `CN=MG4X Review006 Temporary Test Signing ONLY, O=MG4X Review-Only, C=CN`；有效期 30 天 |
| 6 | `apksigner_sign_test_only` | **SIMULATED** | `apksigner sign` 对 aligned 副本签临时测试证书；输出 `signed-test-only-006.apk` 59,252,233 bytes SHA-256 `599aea06c2894fdee26c618d5d2a9d499e794ea6d6429bcc38703304bc369362`；测试专用，未发布 |
| 7 | `apksigner_verify` | PASS | rc=0，v1=False，v2=True，v3=True；DN 同测试证书；cert SHA-256 `cfc57314daaed9ec463ea8d602fdfe056312ebc3a8e995533eba6891c7e36308` |
| 8 | `post_sign_16kb_and_content_consistency` | PASS | 签名后 ZIP/ELF 16KB 均 true；20 个 payload 条目（排除签名 META-INF）内容一致；实际 ZIP 条目 21→24，新增 3 个 v1 `META-INF` 签名条目（`REVIEW00.SF`、`REVIEW00.RSA`、`MANIFEST.MF`）；对齐 APK 与签名 APK 的 20 个内容条目 SHA-256 相同 |
| 9 | `signed_apk_sha256` | PASS | `599aea06...9362`，59,252,233 bytes |
| 10 | `generate_and_verify_isolated_test_authorization` | PASS | candidate `CI-006-TEST-ONLY`，授权 SHA-256 `7ce8025fbe56a1f7318bb5189a2b214c48ef9aae62f6eafc7aa5778b4de822f1`，`expires_at=2026-12-25T17:25:21Z`，签名公钥指纹 `16fb0d89f3e606b64d4a2e81e06d6e56d67db738c0df55beaa3d1006a6849a65`，`verify_ok=true`，`trust_policy_enforced=true`，`remote_anchor_enforced=false` |
| 11 | `generate_evidence` | PASS | 生成 `evidence/ci_006_report.json`；`ephemeral_test_keystore_removed=true`；APK 未发布 |

## G-3 逐个 `.so` 对齐检查结果

所有 `.so` 均 `stored=True`（ZIP 中不压缩存储）；ELF 所有 PT_LOAD `p_align=0x4000`（16KB）；`data_offset % 16384 == 0`。

| `.so` 条目 | 大小 (bytes) | 对齐前 data_offset | 对齐前 mod 16384 | 对齐后 data_offset | 签名后 data_offset | 签名后 mod 16384 | ELF PT_LOAD align | ELF 16K | ZIP 16K |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| `lib/arm64-v8a/libonnxruntime.so` | 22,249,560 | 811,008 | 8,192 | 819,200 | 819,200 | 0 | 4×`0x4000`（R/R E/RW/RW） | PASS | PASS |
| `lib/arm64-v8a/libsherpa-onnx-c-api.so` | 6,535,656 | 23,064,576 | 12,288 | 23,085,056 | 23,085,056 | 0 | 3×`0x4000`（R E/RW/RW） | PASS | PASS |
| `lib/arm64-v8a/libsherpa-onnx-cxx-api.so` | 1,490,296 | 29,601,792 | 12,288 | 29,622,272 | 29,622,272 | 0 | 3×`0x4000`（R E/RW/RW） | PASS | PASS |
| `lib/arm64-v8a/libsherpa-onnx-jni.so` | 6,957,408 | 31,092,736 | 12,288 | 31,113,216 | 31,113,216 | 0 | 3×`0x4000`（R E/RW/RW） | PASS | PASS |

- 对齐前 local_header_offset 分别为 810,901 / 23,060,568 / 29,600,232 / 31,092,088；对齐后 local_header_offset 分别为 810,901 / 23,068,760 / 29,620,712 / 31,112,568（其余有变化，见 `evidence/ci_006_report.json`）；四种 `.so` 对齐前后/签名后内容 SHA-256 一致。
- 层级检查：预对齐步骤对 ELF 失败会直接 FAIL 阻断（不会用 ZIP 重排掩盖 ELF 不对齐）；ZIP 不对齐是预期基线状态，重排后必须为 true。
- 静态/非对齐参数：全部 4 个 `.so` 位于 `lib/arm64-v8a/`；APK 仅含 arm64-v8a（`abiFilters`）——与 RC1 历史 manifest 记录 4 ABI/16 `.so` 不同，见 J P3 说明。

## G-4 production 模式阻断验证

命令：`python3 release-pipeline/ci/release_006_pipeline.py --mode production --work-dir RC1_REMEDIATION_006/ci_006_prod_block_work --report RC1_REMEDIATION_006/evidence/ci_006_production_mode_report.json`  
日志：`logs/31_ci_006_production_mode_block.log`；报告：`evidence/ci_006_production_mode_report.json`（SHA-256 `7cca8f3404545d53e93d5b5f856904099724a03ab6a63b028f248edcd46fdbd7`）。

- `build_release` PASS、`pre_align_zip_elf_check` PASS、`zip_realign_16kb` PASS、`content_consistency_pre_vs_aligned` PASS；
- `production_sign` = **NOT_CONFIGURED**，缺失环境变量：`MG4X_HSM_SIGNING_ENDPOINT`、`MG4X_HSM_SIGNING_TOKEN`、`MG4X_HSM_KEY_ID`；明确拒绝用临时测试证书冒充生产签名；
- 报告 `status=NOT_CONFIGURED`，进程退出码 **3**，未生成签名 APK/证据链。

## G-5 工具版本/参数与差异观察

| 工具/参数 | 观测 | 说明 |
|---|---|---|
| Gradle | 8.2（离线、`--no-daemon`） | 构建输出 unsigned APK；未改构建参数 |
| JDK | `/home/user/tools/jdk17`（JDK17） | Android 构建与 keytool |
| Android SDK | platforms android-33；build-tools 34.0.0 | `apksigner` 路径 `/home/user/tools/android-sdk/build-tools/34.0.0/apksigner` |
| apksigner | 版本输出 `0.9` | `sign` 未显式指定 v1/v2/v3 开关，使用默认参数；verify 结果 v1=False、v2=True、v3=True；实际签后新增 3 个 `META-INF` v1 条目，记录为工具默认行为 |
| readelf | GNU readelf (GNU Binutils for Ubuntu) 2.38 | 用于 ELF 程序头解析 |
| keytool | 版本采集命令 `-help` 仅输出帮助文本，未解析到版本号 | 工具版本记录不完整（P3 观测项，建议用 `keytool -version` 或 `java -version`） |
| ZIP 重排工具 | 仓库自带 `release-pipeline/tools/align_apk_16k.py`（非 zipalign） | 通过副本重排；重排前后 21 条目内容一致；未修改原始 unsigned/RC1 |
| 签名参数 | 临时 RSA 2048、validity 30、alias `review006`、显式测试 DN | 临时 keystore 密码硬编码在脚本中仅用于一次性测试 keystore，目录已删除；无生产密钥/凭据 |
| 签名后内容比较 | `consistency(..., ignore_signature=True)` 排除 META-INF 签名条目，报告 20 payload entries 一致 | 实际 ZIP 总条目 21→24（+3 v1 签名条目）；报告字段 `entry_count_a/b=20` 指排除签名后的 payload 条目 |
| 发布授权验证 | 临时 Ed25519 测试公钥 + DEV 策略（trust_policy_enforced=true）；无远程锚（`remote_anchor_enforced=false`） | 仅流程自验证；不构成生产信任根 |

## G-6 原始证据与结论

- 原始证据：`evidence/ci_006_report.json`、`evidence/ci_006_production_mode_report.json`、`logs/30_ci_006_test_pipeline.log`、`logs/31_ci_006_production_mode_block.log`、`ci_006_work/{pre_align,post_align,post_sign_16kb}.json`、`ci_006_work/logs/{build,keytool,sign,verify,auth_keygen,auth_sign,auth_verify_cli}.log`、`evidence/ci_006_work_artifact_hashes.txt`。
- **结论**：16KB 对齐与签名验证顺序（构建→ZIP 对齐→签名→verify→签名后 16KB→SHA-256）已在 test 模式（临时测试证书）完整通过，`SIMULATED`；production 签名因无真实 HSM/KMS 正确 `NOT_CONFIGURED` 阻断；生产签名/真实生产授权接入未完成（P1），不得将 test 签名当作正式发布。
