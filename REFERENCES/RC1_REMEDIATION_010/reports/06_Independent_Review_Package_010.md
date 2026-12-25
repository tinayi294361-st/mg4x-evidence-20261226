# 010 独立审查材料与签署模板说明

- 报告时间：2026-12-26（UTC+8）
- 材料目录：`RC1_REMEDIATION_010/evidence/independent_review/`
- 审查状态：**BLOCKED / NOT_SIGNED**
- 说明：010 更新了独立审查材料，但没有真实 DSH/第三方审查人，未签署；模板、README 与本报告均不得视为独立审查通过。

## 1. 材料清单

| 材料 | 说明 |
|---|---|
| `README_INDEX_010.md` | 审查索引、核心结论与核验命令 |
| `baseline_010.json` | RC1、005–010 分支/提交、009 证据包、代码对照包、010 代码补丁哈希；`review_status=BLOCKED / NOT_SIGNED` |
| `commits_005_010.json` | 005–010 共 9 个提交（含 010 两个提交）的 commit/parent/date/subject/stat/files |
| `diffs/` | 005–010 逐提交 patch、005 父提交到 010 代码 tip 的累计 diff、009→010 代码 diff、008→009 diff |
| `SIGNATURE_TEMPLATE_010.md` | 真实审查人填写模板（未签署） |
| `patches/010_code_residuals.patch` | 独立分支 `8bf1158..bb222b8` 代码补丁，71,594B，SHA-256 `e2846d853a9b672b011b39b092311da05d069a4027b986e4e73a2ea9ed102c85` |
| 009 证据与报告 | 保留在 `RC1_REMEDIATION_009/` 与 `RC1_REMEDIATION_009_Evidence.zip`（SHA-256 `cd93de0b...78e46`） |
| 010 证据包 | 封存后：`RC1_REMEDIATION_010_Evidence.zip` + `.sha256`，以 `.sha256` 文件为准 |

## 2. 审查基线

| 对象 | 值 |
|---|---|
| RC1 | `v2.0.0-rc1` @ `c591455aeb0f6362a4360c93101017e9e83bb735`；APK SHA-256 `bf2c7fe9...2dd4f1e6` |
| 005 | `d2d496c62e7e53bcc60aa769e40d3b454fa8e366` |
| 006 tip | `d834abc3911d11b6b1ef07b07285720f7cc302ba` |
| 007 | `86073c09401e4bbe814446228aab24a7a438d6fa` |
| 008 | `2912dd9859d7df395e2cdb593101e3c922fc46c5` |
| 009 | `8bf1158940279ab49d2ab1c9afd22c3c95bbeeae` |
| 010 治理分支 | `feature/rc1-remediation-010` @ `8bf1158940279ab49d2ab1c9afd22c3c95bbeeae`（无提交） |
| 010 代码残余分支 | `feature/rc1-remediation-010-code-residuals` @ `bb222b80bbc76429efd1296d6597e374cfde423f`（`53997a0` + `bb222b8`；未合并） |

## 3. 待独立审查的核心问题

1. 三项 P1 代码残余是否真正闭环：运行时/CLI/rule-switch 默认拒绝 DEV 与 PRODUCTION_SIMULATED 策略；rules/patch 授权签名绑定；远程锚发布失败回滚。
2. 测试夹具显式 opt-in 是否削弱原有安全语义；8 项新增测试是否覆盖失败路径；008/009 Windows harness 未运行的限制是否被如实披露。
3. 010 未改现场的声明与证据是否一致：仅只读检查、独立目录写入、Linux VM 测试与文档打包。
4. SSH/Windows 治理授权准备是否足以支持后续变更申请，是否仍缺少管理入口、合法管理员、回退路径、未知 SID 身份等关键事实。
5. 生产信任链准入清单是否完整，是否存在以代码修复/模板替代真实 HSM/KMS/WORM/签署的表述。
6. 对总评 D、工程代码 B、生产信任链 C、外部审查 BLOCKED / NOT_SIGNED 是否有异议。

## 4. 核验方法

```bash
BASE=/home/user/Doubao/chats/38461947471314178
cd "$BASE/RC1_REMEDIATION_010"
sha256sum -c SHA256SUMS_010.txt
cd "$BASE" && sha256sum -c RC1_REMEDIATION_010_Evidence.zip.sha256
cd "$BASE/MG4X-NavVoice-Lab-wt/remediation010-code-residuals"
git status --short --branch && git rev-parse HEAD
python3 -m unittest -v release-pipeline/tests/test_governance.py release-pipeline/tests/test_governance_006.py release-pipeline/tests/test_governance_010.py
cd "$BASE/MG4X_RC1_vs_009_code"
sha256sum -c SHA256SUMS_RC1_009.txt
```

## 5. 签署要求

- 仅真实独立审查人/机构可按 `SIGNATURE_TEMPLATE_010.md` 填写、签署并给出结论。
- 本 Agent、项目方或自动化流程不得代签、补签、伪造日期或审查意见。
- 未收到真实签署前，外部审查项维持 **BLOCKED / NOT_SIGNED**，不得作为发布/现场变更/ARM64/实车准入依据。