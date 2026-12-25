# 010 代码残余修复与回归报告

- 报告时间：2026-12-26（UTC+8）
- 工作分支：`feature/rc1-remediation-010-code-residuals`
- 分支起点：009 `8bf1158940279ab49d2ab1c9afd22c3c95bbeeae`
- 分支 tip：`bb222b80bbc76429efd1296d6597e374cfde423f`
- 提交：
  - `53997a03110b49750552289ce502899e8e980ac2` — 运行时生产策略、rules/patch 授权绑定、远程锚失败回滚
  - `bb222b80bbc76429efd1296d6597e374cfde423f` — 治理 CLI 与 rule-switch/startup 边界默认强制 production
- 补丁：`RC1_REMEDIATION_010/patches/010_code_residuals.patch`（71,594B，SHA-256 `e2846d853a9b672b011b39b092311da05d069a4027b986e4e73a2ea9ed102c85`）
- 合并状态：**未合并、未部署**
- 证据等级：**SIMULATED PASS（Linux VM 单元/回归测试）/ UNMERGED / NOT_TESTED（Windows 现场与生产信任链）**

## 1. 修复范围

仅修改 `release-pipeline/` 下的注入器治理代码、发布授权工具、manifest 声明与治理测试；未修改 Android/voice-core 代码，未重建 APK，未修改 RC1。共 11 个文件，+689/-124。

| 文件 | 作用 |
|---|---|
| `release-pipeline/injector/trust_policy.py` | `validate_anchor(require_production=True)` 拒绝 DEV 与 PRODUCTION_SIMULATED 信任策略 |
| `release-pipeline/injector/proxy_server.py` | `Rules` 默认 `allow_dev_runtime=False`；启动、serve、open 路径强制 production 校验；启动审计记录策略模式 |
| `release-pipeline/injector/release_authorization.py` | 授权 payload 必填 `rules_sha256`、`patch_sha256`；新增 `rules_binding()` / `verify_rules_binding()` |
| `release-pipeline/tools/authorize_release.py` | `sign` 必填 `--rules` 并写入绑定哈希；`verify` 可选 `--rules` 校验绑定 |
| `release-pipeline/injector/governance.py` | 每次授权校验规则绑定；`startup_audit` / `apply_rule_switch` 默认 `require_production=True`；规则切换失败全量回滚 rules/audit/head |
| `release-pipeline/injector/governance_cli.py` | `verify` / `apply-rules` 默认强制 production；仅显式测试参数 `--allow-dev-runtime` 可接受 DEV 策略 |
| `release-pipeline/injector/remote_audit_anchor.py` | 抽出 `publish_head_value()` 供规则切换复用 |
| `release-pipeline/manifest/release_manifest.json` | `authorization_payload_binds` 增加 `rules_sha256`、`patch_sha256` |
| `release-pipeline/tests/test_governance.py`、`test_governance_006.py` | 既有 DEV 夹具显式传递测试 opt-in；CLI 用例传递 `--allow-dev-runtime` |
| `release-pipeline/tests/test_governance_010.py` | 新增 8 项 010 回归测试 |

## 2. 三项残余问题修复明细

### 2.1 运行时接受 DEV policy

- `trust_policy.validate_anchor(..., require_production=False)` 在 `require_production=True` 时拒绝 `DEV` 与 `PRODUCTION_SIMULATED`，抛出 `ProductionTrustRootNotConfigured`，DEV 错误消息包含 `production_configured=false`。
- `proxy_server.Rules` 新增 `allow_dev_runtime=False` 默认值，保存 `require_production_policy` 与 `trust_policy_classification`；启动审计增加 `trust_policy_mode`、`production_configured`、`runtime_dev_policy_allowed`、`rules_binding_enforced`；startup/serve/open 路径均传入 `require_production`。
- `governance.validate_rules_authorized` / `validate_rules_for_candidate` / `open_verified_apk` / `verify_apk_for_serve` 以及 `governance_cli`、`startup_audit`、`apply_rule_switch` 均传递 production 约束；生产路径不接受 DEV 策略，不存在环境变量绕过；`--allow-dev-runtime` 与 `allow_dev_runtime=True` 仅为显式测试 opt-in。

### 2.2 rules/patch 未纳入授权签名绑定

- `release_authorization.REQUIRED_FIELDS` 增加 `rules_sha256`、`patch_sha256`，均校验 64 位十六进制。
- `rules_binding(rules)` 对完整 rules 的 canonical JSON 与 `rules["patch"]` 分别计算 SHA-256；`verify_rules_binding(rules, payload)` 汇总报告所有不匹配字段。
- `governance.validate_rules_authorized` 在授权解析后强制调用绑定校验，失败包装为 `release authorization rules binding rejected: ...`。
- `tools/authorize_release.py sign --rules` 为必填，先校验 rules candidate/apk 绑定，再把两个哈希写入授权 payload；`verify --rules` 校验绑定并输出 `rules_binding_verified`。
- 旧授权缺少绑定字段、篡改 patch、rule switch 提交未签名变更均被拒绝，且不会改写目标状态。

### 2.3 远程锚发布失败不回滚

- `remote_audit_anchor.publish_head_value(anchor, local_head)` 从 `publish_local_head` 抽出，供 `apply_rule_switch` 复用。
- `AuditLog._append_locked` 拆出，保留 `append` 锁。
- `governance.apply_rule_switch` 在 audit 锁内快照 target rules、audit、head；先用 `verify_local_against_remote(allow_empty_bootstrap=True)` 校验远端锚；写 rules 与 audit 后调用 `publish_head_value`；失败恢复三份本地状态并删除临时备份，异常消息包含 `rules and audit rolled back`；成功才返回记录。
- 回归测试模拟远端发布中断，验证 rules/audit/head 字节不变、`verify_chain` 与远端校验通过、恢复后重试成功。

## 3. 回归测试结果

执行命令：

```bash
cd /home/user/Doubao/chats/38461947471314178/MG4X-NavVoice-Lab-wt/remediation010-code-residuals/release-pipeline/tests
python3 -m unittest -v test_governance.py test_governance_006.py test_governance_010.py
```

| 测试集 | 结果 | 日志 |
|---|---|---|
| 既有 `test_governance.py` + `test_governance_006.py`（43 项） | **43/43 OK** | `logs/02_existing_tests_after_fix.log` |
| 新增 `test_governance_010.py`（8 项） | **8/8 OK** | `logs/03_all_tests_with_010.log` |
| 合计 | **Ran 51 tests OK** | `logs/03_all_tests_with_010.log`（最终代码上运行） |

新增 8 项测试覆盖：

1. `Rules` 运行时默认拒绝 DEV trust policy。
2. governance 边界 `require_production=True` 拒绝 DEV policy。
3. 旧授权缺少 rules/patch 绑定字段被拒。
4. 篡改 patch 被签名绑定校验拒绝。
5. `authorize_release.py sign/verify` 强制绑定与验签。
6. 远程锚 publish 失败时 rules/audit/head 全量回滚。
7. rule switch 拒绝未签名 patch 篡改且不改写状态。
8. governance CLI `verify` 与 `apply_rule_switch` 默认拒绝 DEV policy，显式测试 opt-in 才通过。

## 4. 测试夹具调整说明（透明披露）

- 既有测试中依赖 DEV 信任策略的夹具，改为生产默认拒绝、测试显式 opt-in（`Rules(allow_dev_runtime=True)`、`apply_rule_switch(..., require_production=False)`、CLI 参数 `--allow-dev-runtime`）。
- `test_dev_mode_policy_accepts_explicit_dev_anchor` 改为先断言默认拒绝 DEV、再断言显式 opt-in 接受，不静默削弱原有语义。
- 008/009 独立 Windows 验证 harness（`windows_instance_validation*.py`、`change_control_validation_*.py`）未运行，仍按旧接口构造 DEV 策略；如后续要复用，需要先补充显式测试 opt-in。该限制不影响本次 51 项 Python 回归结论，但不得把 harness 视为已通过。

## 5. 未验证与限制

- 测试仅在 Linux VM 执行，属于单元/回归级证据，**不代表 Windows 现场验证，不代表生产 HSM/KMS/WORM 已配置，不代表 APK 已发布或 RC4 获批**。
- 未进行 ARM64、8155P 实车、车辆控制或现场 SSH/ACL/旧注入器修改。
- 未合并到 005–010 任何基线分支，未部署到现场。
- 代码复核需由 DSH/第三方独立审查人按 `SIGNATURE_TEMPLATE_010.md` 签署；当前仍为 **BLOCKED / NOT_SIGNED**。