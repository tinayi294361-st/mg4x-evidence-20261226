# 010 问题清单、优先级与授权边界

- 报告时间：2026-12-26（UTC+8）
- 状态口径：PASS / FAIL / BLOCKED / NOT_TESTED / SIMULATED / UNKNOWN；资源状态 NOT_CONFIGURED / DESIGN_ONLY
- 总原则：**本阶段未修改 Windows 现场、未操作私钥、未发布 APK；下一步只做授权准备，不直接实施现场修复**

## 1. P0 问题（现场/发布阻断）

| ID | 问题 | 010 状态 | 现有证据 | 下一步所需授权/动作 | 责任主体 |
|---|---|---|---|---|---|
| P0-01 | SSH 暴露：sshd 监听所有接口，`sshd_config` 允许 `Authenticated Users` Modify，快照后仍有成功登录 | **FAIL / 未治理** | 009 只读快照、配置 ACL、411 Accepted 与快照后 8 Accepted | 先批准 SSH-010-A 只读补证；再按授权单批准 SSH-010-B 最小权限/认证收紧与回退 | UNKNOWN（合法管理员待确认） |
| P0-02 | 现场旧注入器仍运行（`proxy_server.py` SHA `4c73b0a0...`、v409、PID 43988），无发布授权/远程锚/生产策略 | **FAIL / 未治理** | 009 现场快照；010 报告 03 | 不直接替换；先完成 ACL/服务关系与旧进程归属查清，再批准迁移演练与变更 | UNKNOWN |
| P0-03 | Windows 关键目录/文件存在 `CodexSandboxUsers` 与未知 SID 的继承 Modify，TLS 私钥/配置/脚本均可改 | **FAIL / 未治理** | 009 ACL 矩阵；未知 SID `S-1-5-21-...-1957477849` | 先批准 WIN-010-A 只读补证（含未知 SID/服务/任务关系），再批准 WIN-010-B ACL 修复与回退 | UNKNOWN |
| P0-04 | 外部独立审查未完成；模板不等于审查通过 | **BLOCKED / NOT_SIGNED** | 010 `evidence/independent_review/`；无真实签署 | 由真实 DSH/第三方按 `SIGNATURE_TEMPLATE_010.md` 复核 005–010 代码、证据与发布链 | 独立审查人 UNKNOWN |
| P0-05 | 生产信任链未建立：HSM/KMS、生产签名、远程 WORM 均未配置 | **NOT_CONFIGURED** | 010 报告 05；`production_trust_policy.json`、`remote_audit_anchor.json` | 由授权方提供真实资源/责任人/部署证据后再评审；不得以设计文档代替 | UNKNOWN |

## 2. P1 问题

| ID | 问题 | 010 状态 | 证据 | 后续 |
|---|---|---|---|---|
| P1-01 | 运行时接受 DEV policy | **SIMULATED PASS（独立分支，未合并）** | `53997a0`、`bb222b8`；`Rules`/`validate_anchor`/CLI/rule switch 默认拒绝 DEV；测试 51/51 OK | 独立复核后再讨论合并；不得部署现场 |
| P1-02 | rules/patch 未纳入授权签名绑定 | **SIMULATED PASS（独立分支，未合并）** | `release_authorization.py`、`authorize_release.py`、`test_governance_010.py` | 同上；生产签名仍需真实 HSM/KMS |
| P1-03 | 远程锚发布失败时 `apply_rule_switch` 不自动回滚 | **SIMULATED PASS（独立分支，未合并）** | `governance.py` 事务回滚 + 测试；报告 04 | 独立复核；真实 WORM 仍需配置 |
| P1-04 | SSH 身份归因不完整：自然人/自动化控制者 UNKNOWN；`administrators_authorized_keys` 读取 BLOCKED | **UNKNOWN / BLOCKED** | 009 报告 02–03；010 报告 02 | 授权 SSH-010-A 只读提升采集；不得改写/撤销唯一已知公钥 |
| P1-05 | 密钥资产宽 ACL、现场 `_secrets.json`/`_recovery.json` 风险未处置 | **FAIL / 未治理** | 009 报告 06；010 报告 03 | 先只读补证与责任确认；禁止读取/复制/哈希私钥内容 |
| P1-06 | 008/009 Windows 验证 harness 仍按旧 DEV 接口构造策略 | **NOT_TESTED（本阶段未运行）** | 报告 04 第 4 节 | 如复用需先补显式测试 opt-in；不得当作已通过 |

## 3. P2/P3 与说明项

| ID | 问题 | 状态 | 说明 |
|---|---|---|---|
| P2-01 | 独立审查模板/README 由项目方生成，存在自证风险 | **BLOCKED / NOT_SIGNED** | 必须由真实审查人独立填写并签署；未签署前不得引用为通过 |
| P2-02 | 009 既有 README/报告中部分历史表述需以最新基线复核 | **OPEN** | 本阶段已修正 010 报告 01 的文件计数（249/289/540）及 00 的 CLI 表述 |
| P2-03 | 远程锚/HSM/WORM 故障注入仅在本地模拟 | **SIMULATED** | 真实超时、证书、权限、删除保护均未测试 |
| P3-01 | 010 报告与代码跨目录引用较多 | **OPEN** | 证据包内以相对路径索引；以 `SHA256SUMS_010.txt` 为准 |

## 4. 下一阶段四条线责任边界（供授权决定）

| 优先级 | 工作线 | 本阶段已准备 | 未授权/禁止 |
|---|---|---|---|
| P0 | SSH 暴露风险处置 | 现状、7 项变更前提、SSH-010-A/B/C 分步申请单、回退与验收 | 不修改 `sshd_config`/ACL/监听地址/认证；不撤销唯一已知公钥；不断开 muse |
| P0 | Windows 权限治理 | ACL 矩阵、未知 SID/旧注入器关系、WIN-010-A/B/C/D 分步申请单、目标权限与回退 | 不删 ACE、不改 ACL、不禁用账户、不重启/替换旧注入器/任务 |
| P0 | 独立审查 | 005–010 基线、提交、diff、报告索引与签署模板 | 不代签、不伪造审查人；未签署不视为通过 |
| P1 | 三项代码残余 | 独立分支 `53997a0` + `bb222b8`，51/51 测试通过，补丁 `010_code_residuals.patch` | 不合并到 005–009/010 基线、不部署现场、不发布 APK |
| P1 | 生产信任链 | 准入清单、责任主体空白表、NOT_CONFIGURED 事实记录 | 不接入/生成生产密钥，不写生产 WORM，不发布 APK/RC4 |

## 5. 当前基线决定

| 对象 | 决定 |
|---|---|
| RC1 `c591455a...` | 保留唯一冻结基线 |
| RC2 / RC3 | 继续隔离 |
| 005–009 | 保留独立分支，不自动合并 |
| 010 治理分支 | 仅治理记录，无生产代码修改 |
| 010 代码残余分支 | 保留独立分支，不合并、不部署 |
| RC4 | 不批准 |
| ARM64 | 不批准 |
| MG4X 8155P | 不进行实车测试 |
| 生产密钥操作 | 未授权 |
| Windows 现场变更 | 未授权 |

## 6. 停止点

010 已完成授权准备材料与独立分支代码回归；**立即停止，等待用户逐项授权**。在用户明确授权前，不执行 SSH-010-A/B、WIN-010-A/B/C/D 或任何现场写操作。