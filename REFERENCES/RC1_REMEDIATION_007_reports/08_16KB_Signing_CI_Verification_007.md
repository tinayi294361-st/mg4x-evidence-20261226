# 08. 16KB APK 对齐、测试签名与 CI 流水线复验（007）

**状态：test 模式 `SIMULATED PASS`；production 模式 `NOT_CONFIGURED`（退出 3，fail-closed）；未发布 APK，RC1 未修改。**  
**证据**：`logs/30_ci_007_test_pipeline.log`、`logs/31_ci_007_production_mode_block.log`、`evidence/ci_007_test_report.json`、`evidence/ci_007_production_report.json`。

## 1. 方法与顺序

流水线 `release-pipeline/ci/release_006_pipeline.py` 使用 007 更新后的代码，严格执行：

1. `gradle :android-app:assembleRelease` 构建 unsigned APK；
2. `check_16kb_alignment` 预检：只读原 APK，检查 ELF `PT_LOAD` 的 `p_align` 与 ZIP 数据偏移；
3. 复制到 `work/aligned-006.apk` 并用 `align_apk_16k.py` 重排 ZIP（不修改原始 unsigned APK，更不修改 RC1）；
4. 重排前后内容一致性：ZIP 条目清单、DEX、资源、`.so`、其他文件逐项 SHA-256；
5. 临时测试 keystore（仓库/工作区外生成，使用后删除）→ `apksigner sign`；
6. `apksigner verify --verbose --print-certs`；
7. 签名后再次 16KB ELF/ZIP 对齐与内容一致性检查（忽略新增 `META-INF` 签名条目）；
8. 计算签名后 APK SHA-256 与大小；
9. 写审计/授权/报告（测试模式使用本地 HTTPS anchor 测试替身与临时测试授权）。

**顺序正确**：构建 → 对齐 → 签名 → 签名验证 → 对齐复验 → SHA-256；没有在签名后修改 APK。

## 2. 工具版本与参数

| 工具 | 版本/参数 | 说明 |
|---|---|---|
| Gradle | 8.2（Build time 2023-06-30 18:02:30 UTC，Revision `5f4a070a62a31a17438ac998c2b849f4f6892877`） | Release 构建，无签名配置 |
| JDK | `/home/user/tools/jdk17` | 构建/签名/验证 |
| Android SDK Build-Tools | 34.0.0（`apksigner` 版本输出 `0.9`） | sign + verify |
| `readelf` | GNU Binutils 2.38（Ubuntu） | ELF `PT_LOAD` 对齐检查 |
| `keytool` | JDK17 `keytool` | 仅生成临时测试 RSA keystore（日志仅保留帮助/版本行） |
| ZIP 重排器 | `release-pipeline/ci/align_apk_16k.py`（仓库内工具） | 纯副本重排，保持所有条目内容，修正数据偏移至 16KB 边界；平台自带 `zipalign` 存在但流水线改用可审计的 Python 实现，避免工具版本/参数差异 |
| 签名参数 | `apksigner sign --ks <tmp> --ks-key-alias review006 --out signed.apk aligned.apk` | 临时 test-only 证书；未启用 v1（verify 输出 v1=False, v2=True, v3=True） |

**差异说明**：不同 `apksigner`/`zipalign` 版本可能影响签名块布局与可用的 v2/v3 方案；本流水线固定 Build-Tools 34.0.0、Gradle 8.2、JDK17，并在报告中记录工具版本输出。由于 `keytool -help` 输出不含版本行，报告保留了帮助文本；不依赖 `zipalign` 版本。生产接入时必须锁定同一工具链镜像并复核。

## 3. 构建与对齐前状态

| 对象 | 值 |
|---|---|
| unsigned APK | `android-app/build/outputs/apk/release/android-app-release-unsigned.apk`，59,189,327 bytes，SHA-256 `7d3343d39b0d0f2ce33fbc4120cc961d571c608ea1ea6b8f1b26910ea1209b60` |
| 构建结果 | `BUILD SUCCESSFUL`，退出 0 |
| 预检 `elf_16k_ok` | `true`（4 个 `.so` 的 `PT_LOAD` 均已 0x4000 对齐） |
| 预检 `zip_16k_ok` | `false`（4 个 `.so` 的 ZIP 数据偏移未满足 16KB） |
| 预检结论 | `ok=false`；因为 ELF 已对齐，ZIP 重排可安全修复 |

**对齐前逐个 `.so`：**

| ZIP 条目 | 本地头偏移 | 数据偏移 | 数据偏移 mod 16384 | ELF PT_LOAD align |
|---|---:|---:|---:|---|
| `lib/arm64-v8a/libonnxruntime.so` | 810,901 | 811,008 | 8,192（FAIL） | 0x4000 ×4 |
| `lib/arm64-v8a/libsherpa-onnx-c-api.so` | 23,060,568 | 23,064,576 | 12,288（FAIL） | 0x4000 ×3 |
| `lib/arm64-v8a/libsherpa-onnx-cxx-api.so` | 29,600,232 | 29,601,792 | 12,288（FAIL） | 0x4000 ×3 |
| `lib/arm64-v8a/libsherpa-onnx-jni.so` | 31,092,088 | 31,092,736 | 12,288（FAIL） | 0x4000 ×3 |

## 4. ZIP 重排结果（副本 `aligned-006.apk`）

- 重排 APK：59,243,882 bytes，SHA-256 `437133ad1b7862712cd724b73f31531704fcd33e01c7a153124161cee1a349ea`
- `zip_16k_ok=true`，`elf_16k_ok=true`，整体 `ok=true`

**重排后逐个 `.so`：**

| ZIP 条目 | 本地头偏移 | 数据偏移 | 数据偏移 mod 16384 | ELF PT_LOAD align |
|---|---:|---:|---:|---|
| `lib/arm64-v8a/libonnxruntime.so` | 810,901 | 819,200 | **0（PASS）** | 0x4000 ×4 |
| `lib/arm64-v8a/libsherpa-onnx-c-api.so` | 23,068,760 | 23,085,056 | **0（PASS）** | 0x4000 ×3 |
| `lib/arm64-v8a/libsherpa-onnx-cxx-api.so` | 29,620,712 | 29,622,272 | **0（PASS）** | 0x4000 ×3 |
| `lib/arm64-v8a/libsherpa-onnx-jni.so` | 31,112,568 | 31,113,216 | **0（PASS）** | 0x4000 ×3 |

**重排前后内容一致性**（`content_consistency_pre_vs_aligned`）：
- 条目数：21 → 21；`entry_names_identical=true`；`added=[]`、`removed=[]`、`differences=[]`；
- `content_shas_identical=true`、`dex_identical=true`、`resources_identical=true`、`native_identical=true`、`other_identical=true`。
- 结论：重排只调整对齐填充/偏移，未改变 DEX、资源、原生库或其他条目内容。

## 5. 测试签名与验证（SIMULATED，非生产）

- 临时 keystore：RSA，位于仓库/工作区外的临时目录，`CN=MG4X Review006 Temporary Test Signing ONLY, O=MG4X Review-Only, C=CN`；运行后删除。
- `apksigner verify --verbose --print-certs`：`rc=0`，`ok=true`；`v1=False`、`v2=True`、`v3=True`；以该测试证书验证通过（**不是生产证书**）。
- 签名后 APK：59,252,233 bytes，SHA-256 `5f515c1e7f424a160b7ee2af41d85925f2996d1f32621d27d77d047859b354f4`。
- **签名后 16KB 复验**（`post_sign_16kb`）：4 个 `.so` 的 ELF `PT_LOAD`（0x4000）与 ZIP 数据偏移 mod 16384 = 0 全部保持 PASS；`ok=true`。
- **签名前后内容一致性**（`ignore_signature=True`）：20 → 20 条目（忽略签名 `META-INF` 条目）；名称、DEX、资源、native、其他内容全一致，`differences=[]`。
- 授权验证：CI 使用临时测试密钥签发 candidate `CI-006-TEST-ONLY`（APK SHA `5f515c1e...54f4`，`expires_at=2026-12-25T17:50:31Z`，有效期 2h，≤24h），经 `governance_cli verify` 通过（`trust_policy_enforced=true`、`remote_anchor_enforced=true`）。该 candidate 仅用于流水线验证，**不是 RC4/发布候选**。

## 6. Production 模式结果

- `python3 release_006_pipeline.py --mode production ...` 返回 **退出码 3**，报告 `status=NOT_CONFIGURED`。
- 原因：无 `MG4X_HSM_SIGNING_ENDPOINT`/`MG4X_HSM_SIGNING_TOKEN`/`MG4X_HSM_KEY_ID`、无生产 trust policy、无生产远程锚；流水线拒绝测试证书回退。符合 fail-closed 要求。

## 7. 结论与限制

- **通过**：16KB 对齐接入 CI 的安全顺序、4 个 `.so` 的 ELF/ZIP 双重对齐、重排/签名后内容一致性、签名验证、签名后对齐复验；RC1 原始 APK 未被触碰。
- **仅为 SIMULATED**：签名使用临时 test-only 证书，不是正式生产签名；production 模式为 `NOT_CONFIGURED`，无真实 HSM/KMS 签名。
- **未发布**：签名后的测试 APK 仅位于本地 CI 工作目录，未进入发布通道；不得当作可安装/可发布包。
- **依赖前提**：`align_apk_16k.py` 对 ZIP 重排行为已在本构建验证；更换 AGP/Gradle/打包工具后须重新执行预检与一致性复验；若 ELF `PT_LOAD` 失败则必须源码修复编译参数，不可用 ZIP 重排"修复"。