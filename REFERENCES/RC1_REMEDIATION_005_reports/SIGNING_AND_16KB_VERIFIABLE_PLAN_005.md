# 正式签名与 16KB 发布流程可验证方案（MG4X-RC1-REMEDIATION-005）

> 本文件是验收项 10 的汇总说明：**仅方案与验证记录，未生成生产证书、未轮换密钥、未改 RC1、未发布 APK**。生产签名治理详细方案见 004 F 报告，本文件不改变其结论；005 已验证 16KB 流程和发布授权签名实现。

## 1. 当前状态

| 项目 | 状态 | 证据 |
|---|---|---|
| 生产签名证书 | **未建立（仅方案）** | 004 F `RC1_REMEDIATION_004/reports/F_Production_Signing_Governance_Plan.md`；本轮未生成生产密钥/证书 |
| RC1 测试证书 | 仅 RC/测试用途，**不是生产证书** | Subject `CN=MG4X AI Copilot 2.0 RC Test Signing, O=MG4X, C=CN`；RC1 原始 APK 未动，SHA-256 `bf2c7fe9...4f1e6` |
| 发布授权签名 | 005 已实现并测试（DEV 测试锚） | 本目录 `A_Release_Authorization_Signing_Design_Implementation.md`；Ed25519 detached 签名绑定 APK/包/commit/signer；可信锚 `release-pipeline/trust/release_authorization_public_DEV_005.pem` 为 DEV ONLY |
| 注入器现场治理 | **未部署，现场仍是未治理版** | 本目录 `C_Windows_Injector_Field_ReadOnly_Survey_Report.md`；现场 `proxy_server.py` `4c73b0a0...89d3`；历史已投递 RC2 |
| 16KB 对齐与签名验证 | 005 副本验证通过（临时测试证书） | 本目录 `16KB_APK_Alignment_Verification_005.md`；未接入自动化 CI |
| 真实 ARM64 设备/语音闭环 | 未准备/未验证 | 本目录 `K_ARM64_Admission_Checklist.md` 第 6–8 项 NOT PASS |

## 2. 16KB 发布流水线（必须固定顺序，禁止签名后改包）

1. **构建**：受保护分支/tag + 固定 JDK/AGP/Gradle/SDK/build-tools 版本离线构建未签名 APK；记录 commit、tag、构建环境、未签名 APK SHA-256。
2. **签名前检查**：对所有 `.so` 检查 ELF `PT_LOAD` `p_align` 为 16KB（`p_align=0x4000`）；检查 ZIP 条目为 STORED 且 data offset `% 16384 == 0`；不通过即停止（不签名、不发布）。
3. **ZIP 对齐**：使用经验证的 `align_apk_16k.py`（`--in-apk <unsigned> --out-apk <aligned>`；005 已验证参数与行为）或经确认的官方 `zipalign -P 16`（本环境工具不可用），生成对齐后的未签名副本；校验对齐前后条目清单、payload 内容（DEX/资源/native lib）一致；输出对齐报告与哈希。
4. **签名**：由受控签名服务/HSM 对**对齐后的未签名 APK**执行 v2/v3 签名（v1 按兼容性决定；005 用 `apksigner sign` 临时测试时默认生成 META-INF v1 文件，verify 显示 v1=false/v2=true/v3=true，按实际输出记录）；严禁签名后重排 ZIP。
5. **签名验证**：`apksigner verify --print-certs` 必须 rc=0、v2/v3=true、证书指纹与 manifest `signer_cert_sha256` 一致；随后重新执行 16KB 检查，确认签名未破坏 ELF/ZIP 对齐；计算最终 APK SHA-256。
6. **发布授权与清单**：生成 release manifest + 发布授权签名（`authorize_release.py sign`，私钥在 HSM/KMS/离线受控机，不在注入器主机）；授权绑定最终 APK SHA-256、package/version/code/name、git commit/tag、signer cert SHA-256、授权人/用途；注入器仅接受验签通过且所有字段/哈希匹配的候选；`APPROVED` 单独无效。
7. **审计与分发**：注入器每次 serve 校验审计链、授权签名、APK 文件哈希（同一打开 fd）；审计记录/链头推送远程不可变/WORM 存储；发布物写入不可变制品库，按 `candidate_id` 显式引用，禁止自动选择最新 APK。

005 复测已按 1→2→3→4→5→6（SHA-256 在第 5 步后记录）验证：对齐后 `7c005c41...8911`、签名后 `a74b68d5...6875`，`apksigner verify` rc=0（v2/v3 true），签名后 16KB `ok=true`，21 个 payload 条目内容一致；但仅使用临时测试证书、未接自动流水线。

## 3. 正式签名治理方案要点（引用 004 F，待审批实施）

### 3.1 证书角色

- **RC1 测试证书**：仅用于 RC1 冻结基线验证/历史测试包；不升格为生产证书，不用于新发布；当前 `test-release.jks` 位于构建目录且权限 644（004 F 记录）需在审批后迁移/权限整改（本轮未动）。
- **正式生产发布证书**：独立身份，建议 RSA ≥3072 或 ECDSA P-256，Subject 含明确生产标识（需公司主体确认），严禁 `CN=probe`、`Review`、`RC Test` 等测试标识；证书 SHA-256 写入 manifest 与授权绑定。
- **应急/轮换证书**：仅预生成或按需，独立审批；v3.1 轮换仅在目标 Android 版本支持且实测通过后考虑。
- **测试证书**：CI 测试/临时构建，标注 NON_PRODUCTION，不得进入服务候选或授权。

### 3.2 私钥存储、权限与 CI/CD 调用

- 首选 HSM（FIPS 140-2/3 L3）或云 KMS，非导出私钥；离线备选为加密离线介质 + Shamir 分片（2-of-3 或 3-of-5）。
- 最小权限 + 双人审批；文件权限 700/600；资产台账记录指纹、保管人、位置、启用/退役；每次签名记录工单/发布单、commit、tag、APK SHA-256、操作者/服务身份、时间戳。
- CI 使用短生命周期 OIDC 身份，不保存长期私钥；签名前校验外部独立审查、测试等级、对齐报告、manifest/授权与未签名 APK 哈希；签名服务返回后用 `apksigner verify` + 16KB 复检 + SHA-256；产物写不可变/WORM 存储。
- 注入器主机**永不生成或保存签名私钥**；`authorize_release.py` 的路径防护只覆盖仓库布局，不能替代 HSM/KMS 与主机隔离（Windows 验证已确认此限制）。

### 3.3 密钥丢失/泄漏应急

- 疑似泄漏：立即冻结发布，将候选置 `QUARANTINED`，停止分发，保留日志，禁用/撤销 HSM/KMS 密钥，事件响应与安全公告；评估恶意签名包。
- 丢失：冻结，尝试离线备份双人恢复并核对指纹；无法恢复按“新签名身份 + 卸载/重装/受支持轮换”迁移。
- 误用测试证书：立即隔离、停止分发、记录事故、发布新生产签名包并整改门禁。

### 3.4 升级兼容与合法迁移

- Android 默认要求升级包签名证书与已安装版本一致；RC1 测试签名包不能直接被生产证书覆盖升级，需卸载重装/数据迁移，或在确认 Android 13+ / 8155P 安装器支持后经批准的 v3.1 lineage 轮换。
- 禁止将 RC1 测试证书升格为生产证书，禁止重签 RC1 APK；任何轮换先提交独立方案与审批，本轮不执行。

## 4. 结论

- 005 已把“发布授权签名 + 绑定 APK/commit/证书 + 每次服务前哈希/审计 + 16KB 正确顺序复测”做成可验证的工程实现与方案；
- 但**生产信任锚/HSM/CI 流水线尚未建立、现场未部署治理版、外审未签署、ARM64 条件 6–8 未满足**，因此验收项 10 为“方案与流程验证已具备，生产实施未完成”，不能标 PASS。
- 原始证据见 A、B、C、D、I、K、J、`16KB_APK_Alignment_Verification_005.md` 及 004 F。