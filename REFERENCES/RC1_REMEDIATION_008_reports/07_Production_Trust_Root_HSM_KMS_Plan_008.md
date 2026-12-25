# G. HSM/KMS 生产信任根治理方案

- 状态：**DESIGN_ONLY**；真实 HSM/KMS、生产签名密钥、生产信任根证书均 **NOT_CONFIGURED**。
- 适用范围：MG4X AI Copilot 发布授权链（release authorization）、生产签发密钥托管与验证；不含车机端安装执行。
- 008 仅完成架构与准入设计，未申请/创建任何生产密钥，未接触现场私钥，未执行轮换，未把测试密钥冒充生产信任根。

---

## 1. 目标与原则

**目标**：让任何可发布/可投递的 APK 或规则变更都必须同时满足：① 经授权的发布主体签发、② 在有效期内、③ 符合 DEV/PROD 公钥隔离、④ 审计链完整且锚定远程不可改写锚点、⑤ 任一依赖缺失时程序在启动/发布/投递前 fail-closed。

**强制原则**：

1. **No production trust root, no release**：生产环境不得回落到测试密钥、自签证书或 legacy `proxy_server.py`。
2. **私钥不出 HSM/KMS**：生产签名在 HSM/KMS 内完成，应用/CI 只拿签名结果与公钥/证书；本地明文证书仅在受控运行环境使用并最小权限。
3. **签发与投递职责分离**：发布授权签名人（Release Authority）、HSM/KMS 管理员、CI/CD 管理员、现场操作者角色分离，双人复核敏感操作。
4. **可验证、可撤销、可追溯**：每次签名请求有身份、权限、理由、授权 ID、哈希与审计记录；撤销可即时生效。
5. **默认拒绝**：缺少 trust policy、remote anchor、有效期、撤销状态、审计写入能力时拒绝启动/发布（007/006 已实现部分代码，保持）。
6. **不把测试当生产**：隔离测试密钥与 mock 服务仅用于测试环境，不作为生产准入证据。

---

## 2. 角色与责任主体（RACI 草案）

> 具体人员/部门名称待委托方在授权书中指定；未指定前相关责任主体为 `NOT_ASSIGNED` / `UNKNOWN`。

| 活动 | Release Authority（发布授权人） | HSM/KMS 管理员 | 安全/密钥管理员 | CI/CD 管理员 | 现场运维 | 独立审查方 |
|---|---|---|---|---|---|---|
| 定义发布策略与有效期 | A/R | C | C | I | I | C |
| 生成/导入生产信任根与签发密钥 | C | R | A（双人复核） | I | I | I |
| 配置生产 trust policy / public keys | A | C | R | C | I | I |
| 每次发行签发 release authorization | R | I | C | I | I | I |
| HSM/KMS 访问与密钥生命周期审计 | I | R | A | C | I | C |
| 撤销/过期/应急冻结 | A | R | R | C | I | I |
| 将授权产物部署到现场 | A | I | C | C | R | I |
| 外部独立审查签署 | I | I | C | I | I | A/R |

- **单点责任**：生产 HSM/KMS 的密钥管理员必须为具名责任人（主/备）；不能与 Release Authority 为同一人兼任全部角色（至少双人控制）。
- **当前缺口**：上述责任主体在 008 尚未被正式指定 → `NOT_ASSIGNED`，因此生产信任根不能进入配置阶段。

---

## 3. 生产信任根架构

### 3.1 组件

1. **生产根密钥（Root CA / Trust Root）**：位于 HSM（FIPS 140-2 Level 3 或等效）或云 KMS 受控密钥（仅签名、不可导出）；用于签发/认证“Release Authorization Signing Key”。长期离线根更优，定期只允许签发下级证书/密钥。
2. **发布授权签名密钥（Release Authorization Key，Ed25519）**：现行代码以 Ed25519 验证 `release_authorization.json`；生产环境由 KMS/HSM 托管（或硬件令牌），公钥固定在 `production_trust_policy.json`（或经 HSM-backed 根签名的信任清单）。
3. **Android APK 正式签名密钥**：与 release authorization 密钥分离；在 HSM/KMS/受控硬件密钥库中托管（007/006 已有 APK 签名治理基线，生产证书仍 `NOT_CONFIGURED`）；16KB 对齐和 `apksigner verify` 是发布前置门。
4. **生产 trust policy**：静态声明 `environment=PRODUCTION`、允许的根/授权公钥指纹、算法（Ed25519）、有效期上限（24h）、撤销/CRL 位置、远程锚必需性；禁止出现 test/dev 公钥。
5. **撤销与审计组件**：被撤销授权 ID/密钥指纹列表（签名发布），审计日志 + 远程 WORM 锚（见 H）。
6. **风控/审批系统**：记录 release request、审批人、变更理由、候选 APK SHA-256、版本号、目标设备范围。

### 3.2 信任链

```
HSM Root (离线/受控)
  └─ 签发/认证 → Production Release Authorization Key (KMS/HSM, Ed25519)
                     └─ 签署 release_authorization.json（含 candidate_id、APK SHA-256、artifact hashes、expires_at≤24h、authorization_id、nonce/audit anchor）
                            └─ CI/发布门验证：签名 + 有效期 + 撤销状态 + 生产 trust policy + 远程 WORM 锚
                                   └─ 现场治理版 proxy_server 启动/投递前二次校验（trust policy + remote anchor 强制，缺失即拒绝）
```

### 3.3 当前真实状态

| 项 | 现状 | 状态 |
|---|---|---|
| HSM/KMS 实例/租户/区域 | 未申请/未配置；无真实密钥 | `NOT_CONFIGURED` |
| 生产 Release Authorization 公钥/信任根 | 仓库仍使用 TEST/DEV 信任策略或未配置生产值（007 记录 `production_trust_policy.json` `mode=PRODUCTION`, `trust_root_status=NOT_CONFIGURED`） | `NOT_CONFIGURED` |
| 生产 APK 签名证书 | 未配置生产签名身份（仅测试/前序研究签名） | `NOT_CONFIGURED` |
| 生产 trust policy 正式批准 | 未审批/未指定责任人 | `NOT_CONFIGURED` |
| 撤销/审计系统对接 | 仅设计；无生产服务 | `NOT_CONFIGURED` |
| 责任主体指定 | 未指定具名主/备管理员与 Release Authority | `NOT_ASSIGNED` |

---

## 4. 密钥生命周期

| 阶段 | 生产要求 | 验收证据 | 008 状态 |
|---|---|---|---|
| 规划/算法 | Ed25519（授权签名）与 Android 签名算法按官方要求；密钥用途/环境/有效期申请单 | 密钥申请单 + 审批记录 | `DESIGN_ONLY` |
| 生成 | 在 HSM/KMS 内生成；禁止明文导入/导出；主密钥双人控制 | HSM/KMS 审计日志、key ID、公钥指纹 | `NOT_CONFIGURED` |
| 分发/绑定 | 公钥/指纹进入 `production_trust_policy.json`，经代码审查与双人批准；DEV 公钥只能进测试策略 | Git 提交、审查记录、指纹比对 | `NOT_CONFIGURED` |
| 使用 | 签名只在 HSM/KMS 内；每次 release authorization 绑定候选包哈希/ID/24h 以内有效期；最小权限 IAM | 每次签名调用日志、授权 ID、操作人 | `NOT_CONFIGURED` |
| 轮换 | 定期轮换 Release Authorization Key；重叠期内新旧公钥均受控；根密钥轮换需独立变更审批 | 轮换工单、公钥切换提交、历史验签回归 | `NOT_TESTED`（禁止在 008 执行） |
| 撤销/过期 | 24h 上限代码已强制；密钥/授权可通过签名撤销清单立即冻结；过期/撤销授权必须拒绝 | 负例测试 + 实际撤销演练记录 | 设计 `DESIGN_ONLY`；真实撤销服务 `NOT_CONFIGURED` |
| 备份/恢复 | HSM/KMS 由托管服务或离线备份；禁止明文备份到磁盘；恢复演练 | HSM 备份策略、恢复演练报告 | `NOT_CONFIGURED` |
| 销毁/归档 | 双人批准；HSM/KMS 密钥销毁；归档公钥与审计以长期验签 | 销毁审计、归档清单 | `NOT_CONFIGURED` |

---

## 5. DEV / PRODUCTION 公钥隔离

| 规则 | 设计要求 | 现有能力与缺口 |
|---|---|---|
| 策略文件分离 | `production_trust_policy.json` 仅允许生产公钥指纹，标记 `environment=PRODUCTION`；测试/开发策略独立文件、独立路径 | 007 已有分离基础（`mode=PRODUCTION`、`trust_root_status=NOT_CONFIGURED`）；无真实生产公钥 |
| 公钥指纹白名单 | 授权验证必须按指纹精确匹配生产策略；未知指纹/DEV 指纹在 PRODUCTION 直接拒绝 | 代码已有 fail-closed 框架；生产配置未建立，运行前仍受 `NOT_CONFIGURED` 阻断 |
| 默认拒绝测试工具 | 测试脚本/私钥（`authorization.private.pem` 等）绝不进入生产证据包/生产环境；CI 检测测试指纹/开发主机名 | 008 隔离测试私钥已排除证据 zip；CI 生产 guard 仍需要真实生产配置才能通过 |
| 配置错误防护 | 发布门与现场注入器启动均要求 trust policy 存在且 `mode=PRODUCTION`、`trust_root_status=CONFIGURED`；否则退出/拒绝，不允许“可选参数回落” | 007 代码已强制 fail-closed；真实配置未完成 |
| 双人审查 | 任何生产公钥/策略变更需 Release Authority + 安全管理员双人批准并留存 diff | 流程为 `DESIGN_ONLY`，无实际批准记录 |

---

## 6. 授权签名与验证流程

### 6.1 签发（生产目标流程）

1. 构建候选 APK，记录 `candidate_id`、版本、源码 commit、构建环境、APK SHA-256、16KB 对齐/签名验证结果。
2. Release Authority 在风控/审批系统批准；生成 `release_authorization.json`，必须含：`authorization_id`、`candidate_id`、`apk_sha256`、`issued_at`、`expires_at`（≤24h）、`issuer`/公钥指纹、nonce/序列、审批引用。
3. 将待签名摘要发送 HSM/KMS（不接触私钥）；返回 Ed25519 签名与 key ID。
4. 发布门将授权信封 + 公钥指纹 + 签名写入发布包，并立即写入远程 WORM 锚（见 H）；若失败则不生成可发布产物。

### 6.2 验证（现场/CI 双端）

强制检查顺序（任一失败 fail-closed）：

1. 读取 trust policy：存在性、`environment=PRODUCTION`、`trust_root_status=CONFIGURED`、允许公钥指纹集合；禁止缺失/回落。
2. 解析 authorization：字段完整性、签名算法白名单（Ed25519）、公钥指纹精确匹配、签名验证。
3. 时间窗口：当前时间 ≤ `expires_at` 且 `expires_at - issued_at ≤ 24h`；无未来时间/时钟回退滥用（车机时间不可信时由注入器时钟为准，记录偏差）。
4. 撤销检查：authorization ID/公钥指纹未在撤销清单；信任根未撤销。
5. 绑定校验：`apk_sha256` 与候选 APK 完全一致；`candidate_id` 与规则/发布单一致；禁止未授权版本覆盖。
6. 远程锚检查：remote anchor 可用、head 与本地审计链一致、无回滚/分叉；缺失即拒绝（不缓存降级）。
7. 审计写入：成功/失败均追加不可变链式审计；写入失败则拒绝发布/启动。

### 6.3 过期与撤销机制

- **有效期上限**：007 代码已强制最长 24h；生产策略可更短（如单次构建 1h），但不得放宽超过 24h。过期授权需要重新审批/重新签名，不能自动续期。
- **撤销**：维护签名撤销清单（authorization ID / key fingerprint / 生效时间），分布到 CI 发布门与现场注入器缓存；紧急冻结由安全管理员与 Release Authority 双人签发；离线车机场景需设置最大离线容忍窗口并记录风险（建议后续阶段单独评审）。
- **密钥撤销**：HSM/KMS 禁用/销毁及公钥移除流程；轮换后旧公钥仅用于验证未过期历史，不再签发。
- **当前状态**：代码级 24h 上限 **PASS（回归 43/43 覆盖）**；生产撤销清单/服务 **NOT_CONFIGURED**；实际撤销演练 `NOT_TESTED`。

---

## 7. 访问审计与故障 fail-closed

| 控制 | 设计要求 | 验收方式 | 状态 |
|---|---|---|---|
| HSM/KMS 访问控制 | 最小权限 IAM、MFA、私有网络端点、仅 CI 服务账号可调用签名；管理员操作单独审批 | IAM policy 审查 + 调用日志 | `NOT_CONFIGURED` |
| 签名审计 | 记录谁/何时/哪个 key ID/签名摘要/对应 authorization ID；日志防篡改（转 WORM） | 抽样对账、日志服务查询 | `NOT_CONFIGURED` |
| 配置漂移检测 | CI 检查仓库 trust policy 指纹/环境标识；发现 TEST 公钥进入 PRODUCTION 即阻断 | CI 检查日志 | 设计 `DESIGN_ONLY`；真实生产配置未就绪 |
| HSM/KMS 不可用 | 签名不可用→停止发布（无本地私钥回退）；验证端无法读取信任根→拒绝启动/投递 | 故障演练记录 | 代码 fail-closed 部分已具备；真实演练 `NOT_TESTED` |
| 远程锚不可用 | 停止发布/启动（007 已实现 remote anchor 必填）；不得使用本地缓存伪造成功 | 单测/集成故障注入 | 隔离测试 PASS；现场真实服务 `NOT_CONFIGURED` |
| 审计链断裂/回滚 | 验证链 head/seq/hash；不一致→拒绝并告警 | 负例测试（006/007） | 代码 PASS；生产监控未接入 |
| 时钟异常 | `expires_at` 校验使用可信时间源；车机/现场时钟偏差仅用于展示，不决定授权有效性；偏差超阈值拒绝 | 负例测试 + 现场时钟校准评估 | 部分设计；生产时钟源 `NOT_CONFIGURED` |

---

## 8. 准入清单（Production Trust Root Readiness）

必须全部满足才可把 `trust_root_status` 从 `NOT_CONFIGURED` 改为 `CONFIGURED`：

- [ ] 书面授权指定 Release Authority、HSM/KMS 管理员（主/备）、安全管理员、CI 管理员（具名）。
- [ ] 生产 HSM/KMS 实例与密钥已创建（key ID、公钥指纹、算法、创建审计日志）。
- [ ] 生产 Release Authorization 公钥写入 `production_trust_policy.json`，双人代码审查；验证 DEV 公钥不在生产策略。
- [ ] 撤销/有效期/24h 上限生产配置审查；撤销清单位置与访问路径验证。
- [ ] 生产签名/发布授权演练：有效授权通过、错误签名/过期/撤销/缺失 trust policy/缺失 remote anchor 全部拒绝（负例必须 FAIL-CLOSED）。
- [ ] 审计链写入与远程 WORM 锚联调（见 H）；失败注入演练证明自动阻断。
- [ ] 独立第三方审查对该配置与证据给出书面结论（见 I）。

**G 项结论：HSM/KMS 生产信任根治理设计 **PASS（DESIGN_ONLY）**；真实 HSM/KMS、生产信任根、生产签名密钥 **NOT_CONFIGURED**；责任主体 **NOT_ASSIGNED**；不得以模拟或 DEV 配置冒充生产接入。**