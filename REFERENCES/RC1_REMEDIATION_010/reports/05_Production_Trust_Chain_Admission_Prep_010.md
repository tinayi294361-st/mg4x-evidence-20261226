# 010 生产信任链准入准备报告

- 报告时间：2026-12-26（UTC+8）
- 范围：HSM/KMS、生产签名、远程 WORM、生产 CI 准入的现状复核与准入前置条件
- 本阶段动作：**只读复核与清单化；未接入任何生产 HSM/KMS/WORM/签名服务，未调用生产密钥，未发布 APK**
- 结论：**生产信任链仍为 NOT_CONFIGURED / BLOCKED；评级 C（与 009 持平）**

## 1. 当前事实

| 信任链组件 | 当前状态 | 证据/说明 |
|---|---|---|
| 生产信任根策略 `release-pipeline/trust/production_trust_policy.json` | **NOT_CONFIGURED** | `mode=PRODUCTION`、`trust_root_status=NOT_CONFIGURED`、`anchor_public_key_path`/`anchor_key_fingerprint_sha256`/`anchor_pem_sha256` 为空、`custody.provider=NOT_CONFIGURED`、`key_id`/`attestation` 为空 |
| HSM/KMS 签名服务 | **NOT_CONFIGURED** | 无真实服务连接器、凭证、责任主体、双人管理、撤销、备份恢复记录 |
| 生产签名证书/私钥 | **NOT_CONFIGURED** | 仓库无生产证书/私钥；未读取/导出/哈希任何现场或测试私钥 |
| 远程 WORM/审计锚 `trust/remote_audit_anchor.json` | **NOT_CONFIGURED** | `enabled=false`、`status=NOT_CONFIGURED`、`url=""`；仅本地 HTTPS mock/内存锚测试 |
| 生产 CI `release-pipeline/ci/release_006_pipeline.py --mode production` | **NOT_CONFIGURED（正确失败关闭）** | 缺 HSM/KMS 连接器时 `production_sign=NOT_CONFIGURED`、`report.status=NOT_CONFIGURED`、返回码 3，不回退测试证书 |
| 生产 manifest | **无 APPROVED 条目** | RC1 FROZEN、RC2/RC3 QUARANTINED、RC4 未生成 |
| 现场注入器 | **FAIL（未治理）** | 旧 `proxy_server.py`（SHA `4c73b0a0...`）不使用生产信任策略/远程锚/授权流程 |
| 独立审查 | **BLOCKED / NOT_SIGNED** | 010 审查材料更新，无真实审查人签署 |

## 2. 010 在代码侧推进的内容（仅独立分支）

以下修复已提交到 `feature/rc1-remediation-010-code-residuals` @ `bb222b80bbc76429efd1296d6597e374cfde423f`，仅为代码层前置条件，**未合并、未部署，也不等于生产资源已配置**：

- 运行时/治理边界默认拒绝 DEV 与 `PRODUCTION_SIMULATED` 策略（`Rules`、`startup_audit`、`apply_rule_switch`、`governance_cli`）。
- 发布授权签名绑定 rules 与 patch 哈希，防止授权后替换规则或补丁。
- `apply_rule_switch` 在远程锚发布失败时回滚 rules/audit/head，避免本地与远端锚分叉。
- 51/51 治理测试在 Linux VM 通过（SIMULATED PASS）。

未完成项：真实 HSM/KMS、真实远程 WORM、生产签名、生产 CI 端到端、生产 manifest APPROVED、现场治理替换旧注入器；因此上述代码修复不能提升生产信任链评级。

## 3. 准入最低条件（全部满足前不批准发布）

| # | 准入条件 | 当前状态 |
|---:|---|---|
| 1 | 生产 HSM/KMS 服务真实存在，责任主体/双人管理/最小权限/密钥非导出/签名审计/撤销/备份恢复演练均有记录，并填写 `production_trust_policy.json` 为 CONFIGURED | **NOT_CONFIGURED** |
| 2 | 运行时生产策略强制：DEV/SIMULATED 策略无法进入生产路径 | **SIMULATED PASS（独立分支）**；未部署/未独立复核 |
| 3 | 真实远程 WORM/审计锚：HTTPS 证书校验、角色分离、保留期、删除保护、管理员不可静默改写；不可用时发布/启动/规则切换 fail-closed | **NOT_CONFIGURED**；代码侧回滚已补测试（SIMULATED） |
| 4 | 生产 CI 用真实 HSM/KMS 完成构建→16KB pre-align→realign→内容一致→正式签名→`apksigner verify`→post-sign 16KB→SHA-256→生产 Ed25519 授权→远程 WORM/审计 | **NOT_CONFIGURED**（production 正确返回 3） |
| 5 | 发布 manifest 目标条目为 APPROVED 且字段完整；RC1 保持冻结、RC2/RC3 隔离、RC4 未生成 | **未满足（无 APPROVED）** |
| 6 | Windows 现场完成 SSH/ACL/旧注入器治理并迁移治理版注入器 | **NOT_TESTED（未授权现场变更）** |
| 7 | DSH/第三方独立审查实际签署 | **BLOCKED / NOT_SIGNED** |
| 8 | ARM64/真实设备测试另行授权；车辆控制保持禁止 | **BLOCKED / NOT_TESTED** |

## 4. 责任主体清单

| 职责 | 当前指定情况 |
|---|---|
| 生产 HSM/KMS 所有者、管理员、审批人 | **UNKNOWN / NOT_CONFIGURED** |
| 生产签名审批与发布负责人 | **UNKNOWN / NOT_CONFIGURED** |
| 远程 WORM 服务所有者、审计保管人 | **UNKNOWN / NOT_CONFIGURED** |
| Windows 现场治理负责人（SSH/ACL/服务/任务） | **UNKNOWN / 未指定** |
| 密钥资产责任人 | **UNKNOWN**（009 清单保留） |
| 独立审查机构/审查人 | **UNKNOWN / BLOCKED / NOT_SIGNED** |

## 5. 结论

**生产信任链：C / BLOCKED / NOT_CONFIGURED。** 010 仅把代码侧残余风险降低到“独立分支可审查”的状态，并明确了生产准入的硬门槛；在真实 HSM/KMS、生产签名、远程 WORM、生产 CI 与现场治理全部有真实证据且独立审查签署前，不批准 RC4、不发布 APK、不进行 ARM64 或 8155P 实车测试。