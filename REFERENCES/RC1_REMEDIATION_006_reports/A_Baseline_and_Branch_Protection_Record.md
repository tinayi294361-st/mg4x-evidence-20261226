# A. 基线与分支保护记录（MG4X-RC1-REMEDIATION-006）

**状态：PASS**（基线保护与独立分支均符合任务约束；不代表发布准入通过）

## A-1 保留基线

| 对象 | Commit / 文件 | SHA-256 / 判定 |
|---|---|---|
| RC1 冻结 tag | `v2.0.0-rc1` → `c591455aeb0f6362a4360c93101017e9e83bb735` | 未被移动或修改（`logs/02_final_git_protection.log`） |
| 主仓分支 | `feature/ai-copilot-2.0-rc` @ `c591455aeb0f6362a4360c93101017e9e83bb735` | 工作树 clean |
| RC1 APK | `COPILOT_RC_DELIVERY/APK/MG4X-AI-Copilot-2.0.0-rc1.apk` | `bf2c7fe9db3b6d8e4a67f8967f8c59612029534a8b51b3f9b625b1692dd4f1e6`（未变） |
| RC1 `SHA256SUMS` | `COPILOT_RC_DELIVERY/SHA256SUMS` | `cd1ff6e253323e7bdb140389262f89f7b16fd05fa81920fb784cf03b2e9c79a6`（未变） |
| 005 修复分支 | `feature/rc1-remediation-005` @ `d2d496c62e7e53bcc60aa769e40d3b454fa8e366` | 工作树 clean，仍为 006 基点 |
| 005 证据包 | `RC1_REMEDIATION_005/RC1_REMEDIATION_005_Evidence.zip` | `4392dacdf426c1c36ad32a50947f1782985e93815907aebfdb023b028a46631a`（未变） |

## A-2 受保护分支头复核

`logs/01_baseline.log` 与 `logs/02_final_git_protection.log` 记录一致：

- `feature/doubao-navigation-ai` = `c253c2ed76fc4c21507f5181c6d7c80bb221f0be`
- `feature/rc1-gateway-security` = `c1c6bcad9e069d3f5ff12baa1f16cea34d238efc`
- `feature/rc1-remediation-003-integration` = `a2c9d116bcb1db82dac34e384aa36ee001726758`
- `feature/rc1-remediation-005` = `d2d496c62e7e53bcc60aa769e40d3b454fa8e366`
- `feature/rc1-review-004` = `87db5f9af27bd7f48b1caf6e7c0f107dff9128a7`
- `feature/rc1-sherpa-lifecycle-hardening` = `e2a48739e88d44ca95960272188e8109cd4c2898`
- `feature/release-pipeline-integrity` = `b4e560bebbd57425715c75fcb546611f9d530089`

上述分支均未修改。Launcher 5.2 / Control 1.36 未触碰。

## A-3 006 独立分支与提交

- 工作树：`/home/user/Doubao/chats/38461947471314178/MG4X-NavVoice-Lab-wt/remediation006`
- 分支：`feature/rc1-remediation-006`
- 基点：`d2d496c62e7e53bcc60aa769e40d3b454fa8e366`（005）
- 当前 HEAD：`d834abc3911d11b6b1ef07b07285720f7cc302ba`
- 提交链（3 个提交）：
  1. `d6ca691777ab4d3473bfdbdf3ba72290a808de6f` — release governance closure: authorization expiry, trust policy, remote audit anchor, 16KB/signing CI, AiResponse verified-real factory
  2. `54361e4` — record 223 JVM test results including verified-real gateway tests
  3. `d834abc3911d11b6b1ef07b07285720f7cc302ba` — fix(ci-006): correct so entry key and clean ephemeral signing dir before test signing
- 工作树状态：clean（`git status --porcelain` 为空）
- 变更规模：22 files changed, 2139 insertions(+), 131 deletions(-)（`patches/006_diffstat.txt`）
- 完整 diff：`patches/006_remediation_full.patch`，SHA-256 `86bf625ea403769ddb9f617e2b1c44fe7e9f72d81ab57fa08944b418eb311dd9`
- 005 完整 diff（外部审查材料）：`patches/005_remediation_full_for_external_review.patch`，SHA-256 `56d0a81ec6762d178e2fc9c2fa96eebb9caf280fe18ed91c1525f0b086c555aa`（与 005 原始 patch 一致）

## A-4 禁止事项遵守情况

- 未修改 RC1 冻结 APK / `SHA256SUMS` / 冻结 tag；未修改稳定分支、Launcher 5.2、Control 1.36；未修改旧修复提交。
- 未生成 RC4，未发布 APK，未执行生产密钥轮换，未执行车辆控制，未进入 8155P 实车测试。
- Windows 现场未写入任何文件；现场变化来自外部会话/本机流程（详见 B、G 报告）。
- RC2/RC3 未恢复、未测试、未发布；仅只读核验现场历史日志与文件哈希。

## A-5 原始证据

`logs/01_baseline.log`、`logs/02_final_git_protection.log`、`evidence/006_git_commit_metadata.txt`、`patches/006_diffstat.txt`、`patches/006_changed_files.txt`、`patches/006_remediation_full.patch`。
