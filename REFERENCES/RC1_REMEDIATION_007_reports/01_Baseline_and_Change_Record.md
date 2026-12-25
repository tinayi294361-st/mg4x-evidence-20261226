# 01. 基线与 007 变更记录

## 1. 基线保护核验

| 对象 | 期望 / 基线 | 007 核验结果 |
|---|---|---|
| 主仓 HEAD | `c591455aeb0f6362a4360c93101017e9e83bb735` | 未变 |
| 冻结 tag `v2.0.0-rc1` | `c591455aeb0f6362a4360c93101017e9e83bb735` | 未变 |
| RC1 APK（交付副本） | `bf2c7fe9db3b6d8e4a67f8967f8c59612029534a8b51b3f9b625b1692dd4f1e6` | 两份副本哈希一致且未变 |
| 005 分支 | `d2d496c62e7e53bcc60aa769e40d3b454fa8e366` | 未改 |
| 006 分支 | `d834abc3911d11b6b1ef07b07285720f7cc302ba` | 未改 |
| 007 分支 | `feature/rc1-remediation-007` | 从 `d834abc` 创建，新增 1 个提交 `86073c09401e4bbe814446228aab24a7a438d6fa`，clean，未合并 |
| RC2 / RC3 | QUARANTINED，不得恢复投递 | 未改隔离状态；未生成 RC4；未发布 APK |
| Launcher 5.2 / Control 1.36 | 禁止修改 | 007 变更文件清单不包含相关路径，未修改 |
| Windows 现场 | 只读调查，不得部署/覆盖 | 007 仅只读 PowerShell 查询，未写入现场目录；隔离验证使用独立目录 `C:\Users\29436\MG4X-Injector-007-Validation` |

## 2. 007 提交与变更文件

- 提交：`86073c09401e4bbe814446228aab24a7a438d6fa`
- 父提交：`d834abc3911d11b6b1ef07b07285720f7cc302ba`
- 提交时间：`2026-12-25 23:51:23 +0800`
- 提交信息：`fix(rc1-remediation-007): enforce trust policy, remote anchor and 24h authorization`
- 变更统计：11 files changed, 1164 insertions(+), 137 deletions(-)

| 状态 | 文件 | 作用 |
|---|---|---|
| M | `release-pipeline/injector/release_authorization.py` | 24h 最大有效期强制（默认值、上限校验、API 透传） |
| M | `release-pipeline/injector/trust_policy.py` | 空/非字符串 policy 路径 fail-closed |
| M | `release-pipeline/injector/remote_audit_anchor.py` | 空配置路径 / `anchor=None` fail-closed |
| M | `release-pipeline/injector/governance.py` | manifest 策略上限、强制 trust policy、规则切换强制 remote anchor + 审计后发布 head、startup_audit 透传 policy |
| M | `release-pipeline/injector/proxy_server.py` | 运行时强制 trust policy + remote anchor，禁止 legacy 回落 |
| M | `release-pipeline/injector/governance_cli.py` | verify/apply-rules/status 必填 policy、anchor config、audit；决策审计并同步远端 head |
| M | `release-pipeline/ci/release_006_pipeline.py` | test 模式强制 policy+本地 HTTPS anchor 验证、24h 声明；production 仍 NOT_CONFIGURED |
| M | `release-pipeline/tests/test_governance.py` | 适配强制参数；新增强制检查测试（26 项） |
| M | `release-pipeline/tests/test_governance_006.py` | 强制 policy/anchor/24h 边界测试（17 项） |
| A | `release-pipeline/tests/local_https_anchor.py` | 测试/CI 专用本地 HTTPS WORM 替身 |
| A | `release-pipeline/tests/windows_instance_validation_007.py` | Windows 隔离实例 35 项验证脚本 |

补丁：`patches/007_code.patch`，SHA-256 `667029bf08138898ae05d24a2a0238b33727274474e4bf4c8814688ab9da4f3e`。

## 3. 未修改范围

- 未修改 `android-app/`、`voice-core/`、`copilot-core/`、`host-integration/` 等应用源码（Sherpa/Gateway/ABI 代码保持 006 状态）。
- 未修改 `release-pipeline/trust/*` 信任策略文件（仍为 `NOT_CONFIGURED`）。
- 未修改 RC1 APK、RC1 tag、RC2/RC3 隔离状态、005/006 分支提交。
- 未执行生产密钥生成/轮换、HSM/KMS 注册、远程 WORM 部署、现场注入器部署、APK 发布或车辆控制。

## 4. 任务边界

按 007 授权，只执行了：代码修复、测试、只读现场调查、Windows 隔离验证、生产信任根/HSM/KMS 设计文档。所有代码改动已提交到 `feature/rc1-remediation-007`，未合并到任何受保护/稳定分支。