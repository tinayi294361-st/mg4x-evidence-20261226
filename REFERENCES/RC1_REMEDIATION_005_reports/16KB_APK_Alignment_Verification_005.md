# 16KB APK 对齐专项复测报告（MG4X-RC1-REMEDIATION-005，补充验证）

> 说明：本任务 A–K 中 E 为 Gateway 报告；本报告作为验收项 10 “16KB 发布流程可验证方案”的 005 复测证据补充，**不是发布物，未修改 RC1 原始 APK，未生成 RC4**。

## 1. 验证对象与方法

- 对象：005 在 `feature/rc1-remediation-005` @ `d2d496c6` 的未签名 Release 构建副本 `android-app/build/outputs/apk/release/android-app-release-unsigned.apk`，复制到 `evidence/16k_005/005-unsigned.apk` 做独立验证；RC1 原始 APK 未触碰。
- 正确顺序：**构建 → ZIP 对齐 → 签名 → 签名验证 → SHA-256**；未对签名后 APK 做任何对齐或修改。签名前先对齐，符合顺序要求。
- 脚本：仓库内 `release-pipeline/tools/align_apk_16k.py`、`release-pipeline/tools/check_16kb_alignment.py`；`align_apk_16k.py` 参数为 `--in-apk` / `--out-apk`（005 使用的实际参数）。
- 工具链：JDK 17 `/home/user/tools/jdk17`；Android SDK build-tools 34.0.0 `apksigner`（`/home/user/tools/android-sdk/build-tools/34.0.0/apksigner`）。工具版本/参数差异说明：004 中 `zipalign -P 16` 不可用，005 沿用仓库的 Python ELF/ZIP 对齐脚本 `align_apk_16k.py`（不是 `zipalign`）；004 E 已记录该工具选择原因，005 未切换工具，因此结果与 004 的可比性一致。

## 2. 构建产物与哈希

| 阶段 | 文件 | SHA-256 | 说明 |
|---|---|---|---|
| 构建（未签名） | `005-unsigned.apk` | `e3e1d48cfa178325d5a03e090ab9d3eb8fd86ad6867bd941706e64fdd9de15fb` | T2 产物复制；59189327 bytes |
| ZIP 对齐（未签名） | `005-aligned-unsigned.apk` | `7c005c41f944ccb09b6a8601145d7733a3ff66876be7c1cb00574aa111cb8911` | 对齐后大小略增（padding） |
| 临时测试签名 | `005-aligned-signed-TEST-ONLY.apk` | `a74b68d56987eb9407071267e5b25d3588185e8f5a5e747048f196a1d1016875` | **仅临时非生产验证，不是发布物/RC4** |

日志：`logs/60_16k_005_build_sha256.log`、`63_16k_005_aligned_sha256.log`、`69_16k_005_signed_sha256.log`。

## 3. ELF PT_LOAD 与 ZIP 数据偏移逐个 `.so` 结果

005 构建配置 `abiFilters 'arm64-v8a'`，APK 含 4 个 `.so`（全部在 `lib/arm64-v8a/`，均 STORED）：

| `.so` | 大小（bytes） | ELF PT_LOAD `p_align`（所有 LOAD） | 对齐前 ZIP data offset / mod 16384 | 对齐后 ZIP data offset / mod 16384 | 签名后 ZIP data offset / mod 16384 |
|---|---:|---|---|---|---|
| `lib/arm64-v8a/libonnxruntime.so` | 22249560 | `0x4000`（16384），全部 LOAD `align_16k_ok=true` | `811008` / `8192`（FAIL） | `819200` / `0`（PASS） | `819200` / `0`（PASS） |
| `lib/arm64-v8a/libsherpa-onnx-c-api.so` | 6535656 | `0x4000`，全部 LOAD OK | `23064576` / `12288`（FAIL） | `23085056` / `0`（PASS） | `23085056` / `0`（PASS） |
| `lib/arm64-v8a/libsherpa-onnx-cxx-api.so` | 1490296 | `0x4000`，全部 LOAD OK | `29601792` / `12288`（FAIL） | `29622272` / `0`（PASS） | `29622272` / `0`（PASS） |
| `lib/arm64-v8a/libsherpa-onnx-jni.so` | 6957408 | `0x4000`，全部 LOAD OK | `31092736` / `12288`（FAIL） | `31113216` / `0`（PASS） | `31113216` / `0`（PASS） |

汇总检查结果：

- 对齐前（`16k_before.json`）：`elf_16k_ok=true`，`zip_16k_ok=false`，`ok=false` → 检查脚本按设计返回退出码 1。
- ZIP 对齐后（`16k_after_align.json`）：`elf_16k_ok=true`，`zip_16k_ok=true`，`ok=true`。
- 签名后（`16k_signed.json`）：`elf_16k_ok=true`，`zip_16k_ok=true`，`ok=true`；四个 `.so` 的 data offset 与对齐后一致，无签名后重排破坏对齐。

## 4. 文件清单与内容一致性

- 对齐前后 ZIP 条目数：21 → 21；条目顺序 `order_unsigned_vs_aligned=true`。
- `entry_consistency.json`：
  - `content_diff_unsigned_vs_aligned=[]`（全部条目内容一致）
  - `dex_consistent=true`、`resources_consistent=true`、`native_libs_consistent=true`
  - `aligned_count=21`、`signed_count=24`、`order_aligned_vs_signed=false`
  - `content_diff_aligned_vs_signed_non_meta_inf=[]`：忽略新增 META-INF 后，21 个 payload 条目内容全部一致。
- 签名后新增 3 个 META-INF 条目：`META-INF/REVIEW00.SF`、`META-INF/REVIEW00.RSA`、`META-INF/MANIFEST.MF`（`apksigner sign` 命令默认生成 v1 签名文件；`apksigner verify` 输出仍为 v1 scheme false、v2 true、v3 true——按工具实际输出记录，不误称 v2/v3 不新增 META-INF，这一点与 004 E 的 21 条目测试签名输出不同）。
- 对齐后/签名后 APK 的 21 个非 META-INF 条目（DEX、资源、4 个 `.so`、assets 等）内容 SHA-256 与未对齐一致；签名未改变 payload。

## 5. 签名与 `apksigner verify` 结果

- 临时测试证书（`logs/66_16k_005_test_cert.log`）：
  - Subject：`CN=MG4X Review005 NonProduction 16KB Validation ONLY, O=MG4X Review-Only, C=CN`
  - RSA 2048；证书 SHA-256：`4690d503148bfc57cb16047527ccb660d7417c9ec6bcf751b831babe6ec99016`
  - 用途：仅 16KB 对齐/签名验证；**不是生产证书、不是 RC1 测试证书、不是 CN=probe**；私钥生成于临时目录并在验证后删除（不入仓、不发布）。
- `logs/68_16k_005_verify.log`：`apksigner verify --print-certs` 返回码 0：
  - v1 (JAR signing): `false`
  - v2 (APK Signature Scheme v2): `true`
  - v3 (APK Signature Scheme v3): `true`
  - v3.1: `false`；v4: `false`；SourceStamp: `false`
  - Number of signers: 1；Signer #1 certificate DN/SHA-256 与临时测试证书一致。
- 签名后 16KB 检查（`logs/70_16k_005_signed_check.log`）：`elf_16k_ok=true`，`zip_16k_ok=true`，`ok=true`。
- 签名后 SHA-256：`a74b68d56987eb9407071267e5b25d3588185e8f5a5e747048f196a1d1016875`。

## 6. 结论与限制

- 005 副本验证了正确顺序（构建 → ZIP 对齐 → 签名 → 签名验证 → SHA-256）：签名前对齐成功，签名后仍满足 ELF PT_LOAD 16KB 与 ZIP data offset 16KB 对齐，签名验证 v2/v3 通过，payload 内容一致。
- 这证明**当前工具与参数在 005 构建副本上可复现 16KB 对齐与签名验证流程**；但：
  1. 只是手动/独立副本验证，尚未接入 Gradle/CI 自动发布流水线（P1 待实施）；
  2. 使用的是临时非生产测试证书，不代表生产签名治理完成；
  3. 未在真实 ARM64 设备上安装/运行验证 16KB 兼容性（K 第 6–8 项 NOT PASS）；
  4. 未修改 RC1 原始 APK，也未将任何 005 测试签名 APK 作为 RC4/发布物。
- 与 004 E 对照：004 未签名 `3457c721...c6cb` → 对齐后 `768494b4...4a52` → 临时签名 `f7fc1823...0a2f`；005 复测结果如本报告，方法、顺序与结论一致，工具参数同为 `--in-apk/--out-apk`。

## 7. 证据

- `logs/60_16k_005_build_sha256.log`、`61_16k_005_before_check.log`、`62_16k_005_align.log`、`63_16k_005_aligned_sha256.log`、`64_16k_005_after_align_check.log`、`65_16k_005_keygen.log`、`66_16k_005_test_cert.log`、`67_16k_005_sign.log`（0 字节，`apksigner sign` 无标准输出；签名结果由 `68_16k_005_verify.log` 验证）、`68_16k_005_verify.log`、`69_16k_005_signed_sha256.log`、`70_16k_005_signed_check.log`
- `evidence/16k_005/16k_before.json`、`16k_after_align.json`、`16k_signed.json`、`entry_consistency.json`
- 004 对照报告：`RC1_REMEDIATION_004/reports/E_16KB_APK_Alignment_Verification.md`