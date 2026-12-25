# MG4X-RC1-REMEDIATION-010 总报告

- 阶段定位：**现场风险治理授权准备与独立审查（授权准备，不实施现场修复）**
- 生成日期：2026-12-26（UTC+8）
- 基准基线：RC1 `v2.0.0-rc1` @ `c591455aeb0f6362a4360c93101017e9e83bb735`
- 009 基线：`feature/rc1-remediation-009` @ `8bf1158940279ab49d2ab1c9afd22c3c95bbeeae`
- 010 治理分支：`feature/rc1-remediation-010`（从 009 HEAD 建立，未修改生产代码、未提交）
- 010 代码残余分支：`feature/rc1-remediation-010-code-residuals` @ `bb222b80bbc76429efd1296d6597e374cfde423f`（含 `53997a0`、`bb222b8`；独立分支，未合并）
- 代码对照包：`MG4X_RC1_vs_009_code/`（RC1 原代码 + 009 修复代码 + Git history bundle）
- 当前状态：**AUTH-PREP COMPLETE / STOPPED — 等待下一阶段明确授权**

## 1. 结论先行

010 已完成“现场风险治理授权准备与独立审查材料准备”，并且只在独立分支修复了 009 留下的三项 P1 代码残余问题（未合并、未部署）。本阶段**没有修改 Windows 现场、没有操作任何现场/测试私钥、没有发布 APK、没有启动 RC4、没有做 ARM64 或 8155P 实车测试**。

**仍不能批准 RC4、ARM64 测试或 MG4X 8155P 实车测试。** 010 的成果是“把现场变更申请与责任边界准备到可审查、可授权、可回退的状态”，不是现场安全已经达标。

## 2. 010 工作结果与状态

| 工作项 | 010 结果 | 状态 |
|---|---|---|
| RC1 原代码与 009 修复代码独立对照导入 | `MG4X_RC1_vs_009_code/` 已生成：两棵 `git archive` 代码树、diff、005–009 Git bundle、SHA-256 清单 | PASS |
| 009 基线保护与 010 工作树隔离 | RC1/005–009/010 分支与 RC1 APK 哈希复核一致；009 工作树 clean；RC1 未改 | PASS |
| SSH 暴露风险处置方案 | 已编写管理入口、合法管理员、依赖、回退、授权申请与验收门槛；**未连接 muse、未修改 SSH/Tailscale** | PASS（方案）/ NOT_TESTED（现场） |
| Windows 权限治理方案 | 已编写未知 SID、继承 ACL、服务控制、旧注入器运行关系的目标权限与回退方案；**未修改现场** | PASS（方案）/ NOT_TESTED（现场） |
| P1 代码残余问题 1：运行时接受 DEV policy | 独立分支 `53997a0` + `bb222b8`：`Rules`、`startup_audit`、`apply_rule_switch`、`governance_cli` 默认拒绝 DEV/PRODUCTION_SIMULATED 策略；仅显式测试 opt-in 供单元测试使用，无环境变量绕过 | SIMULATED PASS（单元测试）/ UNMERGED |
| P1 代码残余问题 2：rules/patch 未签名绑定 | 独立分支 `53997a0`：授权 payload 新增 `rules_sha256`、`patch_sha256` 并强制校验；旧授权/篡改 patch 被拒 | SIMULATED PASS（单元测试）/ UNMERGED |
| P1 代码残余问题 3：远程锚发布失败不回滚 | 独立分支 `53997a0`：`apply_rule_switch` 事务化回滚 rules、本地 audit log、head；远端发布失败后状态一致 | SIMULATED PASS（单元测试）/ UNMERGED |
| 既有治理测试 43 项 | `test_governance.py` + `test_governance_006.py`：**43/43 OK**（代码残余分支） | PASS（代码回归） |
| 新增 010 回归测试 8 项 | `test_governance_010.py`：**8/8 OK**；合计 **51/51 OK**（最终代码 `bb222b8` 上运行） | SIMULATED PASS |
| 独立审查材料与签署模板 | 005–010 基线、commit、diff、证据索引、签署模板已生成到 `evidence/independent_review/`；无真实审查人 | **BLOCKED / NOT_SIGNED** |
| HSM/KMS、生产签名、远程 WORM | 仍无真实资源/权限；生产策略 `NOT_CONFIGURED`，远程锚 `NOT_CONFIGURED` | NOT_CONFIGURED / DESIGN_ONLY |
| Windows 现场变更 / SSH / ACL / 服务 / 任务 | 未授权；本阶段未执行任何现场写操作 | NOT_TESTED |

## 3. 010 的关键判断

### 3.1 为什么不能直接让 Muse 修改 Windows 现场

009 证据已证明：`sshd` 监听全部接口、`sshd_config` 对 `Authenticated Users` 可 Modify、现场存在 `CodexSandboxUsers` 与未知 SID 的 inherited Modify、旧 `proxy_server.py` 无发布授权且仍运行、SSH 仍有高频成功登录。先修改 SSH/ACL/服务，可能导致：

1. **远程失联**：收窄 SSH/监听地址或改 ACL 后，当前唯一可证来源 `muse`（`100.101.178.3` → `29436` → `Hv0w...`）可能失去访问，且回退通道未验证。
2. **权限误删**：未知 SID 身份 UNKNOWN，`administrators_authorized_keys` 内容/ACL 读取 BLOCKED；直接删除 ACE 或禁用账户可能破坏未知但合法的依赖。
3. **证据破坏**：现场无 OS 4663/4624 对象审计、无 Task Scheduler Operational 日志、无文件句柄归因；贸然重启/替换会覆盖或中断现有审计线索。
4. **旧注入器仍可被 SSH/本地高权限主体改写**：在产品新信任链未落地前，单独替换 `proxy_server.py` 不能解决凭据、ACL、调度任务和远程锚缺失问题。

因此 010 的 SSH 与 Windows 权限方案全部按“**授权申请包 + 模拟验证 + 回退方案**”交付，不执行现场写操作。

### 3.2 三项 P1 代码残余的修复结论（仅独立分支）

分支：`feature/rc1-remediation-010-code-residuals`，提交 `53997a03110b49750552289ce502899e8e980ac2` 与 `bb222b80bbc76429efd1296d6597e374cfde423f`（补丁 `patches/010_code_residuals.patch`）。未合并到任何 005–009/010 基线，未部署到现场。

| 缺陷 | 修复要点 | 回归证据 |
|---|---|---|
| 运行时接受 DEV policy | `trust_policy.validate_anchor(require_production=True)`；`proxy_server.Rules` 默认 `allow_dev_runtime=False`，启动、serve、CLI、`apply_rule_switch`、`startup_audit` 均默认强制 production；无环境变量开关 | 默认启动/CLI/rule-switch 拒绝 DEV policy（消息含 `production_configured=false` 或 DEV 拒绝）；仅显式测试 opt-in 接受；`Rules` 的 serve 重验同样带 `require_production` |
| rules/patch 未纳入签名绑定 | `release_authorization.rules_binding()` 计算 canonical `rules_sha256`/`patch_sha256`；签名 payload 必填；`governance.validate_rules_authorized` 每次校验；`authorize_release.py sign --rules` 必填 | 篡改 patch/删除绑定字段被拒；10 项既有测试夹具改用绑定字段；CLI 签名/验签双测 |
| 远程锚发布失败不回滚 | `apply_rule_switch` 在 audit 锁内快照目标 rules/audit/head，写 rules + audit 后调用 `publish_head_value`；失败即恢复三者和删除临时备份；成功才返回 | 模拟 publish 断网：rules/audit/head 与远端 head 字节/记录完全不变，`verify_chain` 与 remote verify 均通过；恢复后重试成功并推进 head |

**证据等级说明**：三项修复的验证均为 Linux VM 单元测试（SIMULATED / CODE REGRESSION），不代表 Windows 现场验证，不代表生产信任链已配置。既有 43 项测试中，涉及 DEV policy 的测试夹具改为显式测试 opt-in（`allow_dev_runtime=True`、`require_production=False`、CLI `--allow-dev-runtime`），`test_dev_mode_policy_accepts_explicit_dev_anchor` 改为断言默认拒绝、显式 opt-in 才接受；008/009 Windows 验证 harness 本阶段未运行，复用前需补显式 opt-in。该改动已在报告 04 明示。

### 3.3 独立审查现状

- DSH/第三方独立审查材料已更新至 `RC1_REMEDIATION_010/evidence/independent_review/`（含 005–009 提交与 diff、009 证据包哈希、010 代码残余提交与 diff、010 报告索引）。
- 签署模板：`SIGNATURE_TEMPLATE_010.md`；**无真实审查人，未签署**。
- 状态：**BLOCKED / NOT_SIGNED**。模板、README、Agent 自评均不得视为独立审查通过。

## 4. 010 分项评级

| 评级项 | 010 评级 | 说明 |
|---|---|---|
| 1. 工程代码 | **B** | 009 三项残余在独立分支有最小修复与 8 项新回归测试（51/51 本地通过），但未合并、未独立复核、未部署；代码评级不因隔离测试上调到 A |
| 2. SSH 身份归因 | **C** | 010 未进行新现场采集；维持 009 结论：来源/账户/公钥可证，自然人/自动化 UNKNOWN，管理员公钥 BLOCKED |
| 3. Windows 现场治理 | **D** | 010 未修改现场；旧注入器仍运行、宽 ACL/未知 SID/SSH 暴露持续存在；授权方案本身不等于治理完成 |
| 4. 密钥资产治理 | **C** | 009 资产清单有效；010 未操作密钥、未轮换；宽 ACL 与 `_secrets.json`/`_recovery.json` 风险仍开放 |
| 5. 生产信任链 | **C** | HSM/KMS、生产签名、远程 WORM 仍 NOT_CONFIGURED；010 仅完成准入前置条件和 fail-closed 说明 |
| 6. 外部独立审查 | **BLOCKED / NOT_SIGNED** | 材料已准备，无真实审查人签署 |
| 7. ARM64 准入 | **BLOCKED** | 未授权、未测试；现场风险与生产信任链阻断 |
| 8. 真实设备运行 | **NOT_TESTED** | 未做 MG4X 8155P 实车、未做车辆控制、未安装车机 |
| **最终总评** | **D** | 与 009 持平；010 为授权准备阶段，不能提高现场/信任链评级 |

## 5. 当前基线决定（用户复核结论已采纳）

| 对象 | 010 决定 |
|---|---|
| RC1 `c591455a...` | 保留唯一冻结基线；未修改、未重签、未替换 |
| RC2 / RC3 | 继续隔离；未下载、未运行、未复制到运行目录 |
| 005–009 | 保留独立分支，不自动合并 |
| 010 治理分支 | 从 009 建立，无生产代码修改；仅作为治理授权准备记录 |
| 010 代码残余分支 | 保留独立分支，不合并、不部署；等待独立复核后再决定 |
| RC4 | 不批准、不生成 |
| ARM64 | 不批准、不测试 |
| MG4X 8155P | 不进行实车测试、不做车辆控制 |
| 生产密钥操作 | 未授权、未执行 |
| Windows 现场变更 | 未授权、未执行 |

## 6. 下一阶段申请授权的边界（供用户决定，不是自动执行）

若后续授权现场治理，建议按四条线分阶段、单点变更、每步有回退：

1. **P0 SSH 暴露风险处置**：先确认合法管理员、管理入口和回退链路，再申请修改 `sshd_config`/ACL/监听地址/认证方式；禁止直接撤销唯一已知 SSH 公钥。
2. **P0 Windows 权限治理**：先查清未知 SID 与 `administrators_authorized_keys`（需提升/专门授权），再申请移除 `CodexSandboxUsers`/未知 SID 的 Modify、收窄 `FIELD`/`pki`/`certs` ACL、处理旧注入器运行关系。
3. **P0 独立审查**：DSH/第三方审查 005–009 + 010 残余修复、证据包和发布链；无真实签署不进入发布/ARM64。
4. **P1 生产信任链**：真实 HSM/KMS、远程 WORM、生产 CI 准入、生产签名与 24h 授权、审计阻断；全部实装并验证前不得发布 APK。
5. **P1 代码残余**：对 010-code-residuals 分支做独立复核；通过后再讨论合并策略，绝不直接覆盖 RC1 或现场。

## 7. 停止声明

**MG4X-RC1-REMEDIATION-010 已完成授权准备与独立审查材料整理，立即停止。** 不自动进入现场修复、不申请/生成 RC4、不执行 ARM64 或 8155P 实车测试、不操作生产密钥、不发布 APK。所有现场变更须等待用户逐项明确授权。