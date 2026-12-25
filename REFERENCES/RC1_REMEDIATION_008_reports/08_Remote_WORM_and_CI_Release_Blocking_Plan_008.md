# H. 远程 WORM 与 CI 发布阻断方案

- 状态：**DESIGN_ONLY**；真实远程 WORM 服务、生产审计凭证、生产签名密钥与生产 CI 发布通道均 **NOT_CONFIGURED**。
- 适用范围：发布授权/审计的远程不可改写锚点（remote audit anchor）与 CI/CD 发布阻断链；与 G 报告（HSM/KMS 信任根）配套。
- 008 不部署、不配置、不发布 APK；007 的 CI 生产模式仍因 `production_trust_policy` / `remote_audit_anchor` 未配置而退出 3，这一 fail-closed 行为保留。

---

## 1. 远程审计锚（WORM）设计

### 1.1 目标

将本地哈希链式审计日志的 head 状态（seq、record_sha256、chain_id、时间戳）定期写入**远程不可改写/仅追加（WORM）**存储，形成独立于受测主机的可信锚点；用于检测本地审计日志被整体删除、截断、回滚、分叉或重写。

### 1.2 接口（抽象）

| 操作 | 输入 | 输出/约束 | 失败语义 |
|---|---|---|---|
| `GET /v1/anchor/head?chain_id=` | chain_id | 返回最新 `{seq, record_sha256, written_at_utc, anchor_id, signature}`；无记录返回 `seq=0` 初始化指针 | 服务不可用/超时/签名无效 → **FAIL-CLOSED（拒绝发布/启动）** |
| `POST /v1/anchor/append` | `{chain_id, seq, prev_record_sha256, record_sha256, event_type, decision, authorization_id(可空), timestamp_utc}` + 双向 TLS/服务凭据 | 仅当 `seq == current.seq + 1` 且 `prev_record_sha256 == current.record_sha256` 时追加成功；返回 `anchor_id`、`anchor_record_sha256`、WORM 留存时间；冲突返回 `409` 并告警 | 冲突/不可用 → **FAIL-CLOSED**，不得覆盖/回退本地 seq |
| `GET /v1/anchor/verify?chain_id=&seq=` | 查询指定 seq 已存锚 | 用于本地回放校验；不存在 → 失败 | 不可用 → FAIL-CLOSED |
| 审计字段 | chain_id、seq、prev_hash、record_hash、event（startup/rule_change/restart/authorize/deny）、actor、authorization_id、candidate/apk SHA-256、原因、时间 | 不含私钥、凭据或个人敏感信息明文 | — |

- **协议/安全**：HTTPS + TLS 1.2+（优先 1.3）、证书钉扎或受控 CA、OIDC/短期令牌或 mTLS；时间源以服务端 UTC 为准；请求/响应带签名或完整性校验；超时与重试有限，重试不得跳过/回退 seq。
- **内容不可改写机制**：服务端启用对象锁定（S3 Object Lock Compliance Mode 或等效 WORM 存储）、仅追加 API、禁止 DELETE/PUT 覆盖、版本化 + 留存期下限（建议至少覆盖发布审计法定期/项目要求；初版建议 ≥ 1 年，由授权方确认）；写入后返回可验证的 anchor receipt。
- **权限分离**：CI/发布服务账号仅 `append + query own chain`；审计/安全只读；任何账号不得修改/删除既有锚。管理员权限单独审批并审计。
- **留存策略**：明确 `retention_days`、`legal_hold`、密钥/证书轮换后的历史验签能力；日志与锚点不得自动过期到短于授权/发布追溯所需期限。
- **高可用/容灾**：服务不可用时不是降级为“本地继续”，而是阻断发布；恢复后补传必须按原 seq 严格续接，不可重写历史。

### 1.3 本地日志整体回放/回滚检测

每次验证/启动/发布/追加前：

1. 读取本地审计记录，重算整条哈希链：连续 seq、每条 `prev_record_sha256`、`record_sha256` 自洽。
2. 读取本地保存的最近 anchor receipt（`anchor_head`）与远程 `GET /v1/anchor/head`：
   - 远程 head 必须存在且 `seq >= 本地已确认 anchor.seq`；
   - 若远程 head 与本地链在该 seq 上的 `record_sha256` 不一致 → 分叉/重写告警并拒绝；
   - 若远程 head 回退/清空（低于本地已确认值或 seq=0 而本地有历史）→ 回滚检测 → 拒绝；
   - 本地 seq 大于远程 head 时，如未配置暂存补传策略则拒绝；若允许网络恢复补传，则必须仅 append 已存在记录的哈希且不改变既有记录。
3. 本地审计日志整体删除/截断/替换后，与远程 latest anchor 不匹配 → 拒绝启动/发布，需人工事件响应。
4. 校验失败写入安全告警（若日志本身被破坏，则写独立系统日志/告警通道；不得“无日志即放行”）。

### 1.4 故障矩阵

| 故障 | 行为 | 状态/证据 |
|---|---|---|
| 远程锚服务不可达/超时 | 拒绝发布；已运行的现场注入器拒绝启动/拒绝新规则投递（007 代码要求 remote anchor 必填，禁止回落） | 代码级 fail-closed 已有；真实网络故障演练 `NOT_TESTED`，真实服务 `NOT_CONFIGURED` |
| 远程返回 409 分叉/seq 不连续 | 拒绝并告警，保留本地证据，不自动覆盖 | 设计；隔离环境未接真实 WORM |
| 本地日志被清空 | 远程 head > 本地 0 → 拒绝 | 设计；单测为 006/007 既有 fail-closed 回归的一部分，真实 WORM 联调 `NOT_CONFIGURED` |
| 本地日志被截断后重算 | 远程 anchor record hash 不匹配 → 拒绝 | 设计 |
| 远程锚服务被入侵/伪造响应 | mTLS/签名/证书校验 + 服务端 WORM 审计 + 监控告警；不信任单次响应签名时拒绝 | 设计；密钥与证书未配置 |
| 审计写入失败（磁盘满/权限错） | 发布/启动拒绝，不产生可发布产物 | 代码路径设计；真实环境 `NOT_TESTED` |

### 1.5 远程审计权限与留存策略（设计基线）

| 角色 | append | query | 修改/删除 | 管理 WORM/留存 |
|---|---|---|---|---|
| CI 发布服务账号 | 允许（仅本人 chain） | 允许（本人 chain） | 禁止 | 禁止 |
| 现场治理版注入器服务身份 | 允许（追加 startup/rule/restart/deny） | 允许（head/verify） | 禁止 | 禁止 |
| 安全审计只读 | 禁止 | 全部允许 | 禁止 | 禁止 |
| WORM 管理员 | 禁止业务伪造 | 允许 | 允许仅按法律保留/合规流程，不暴露给 CI | 允许，须双人/审计 |
| 外部审查方 | 禁止 | 临时只读凭据 | 禁止 | 禁止 |

---

## 2. CI 发布阻断链设计

### 2.1 阶段流水线（任一阶段失败即中止、不产出可发布物）

| 阶段 | 输入/动作 | 强制检查 | 失败后果 |
|---|---|---|---|
| 1. 触发与审批 | 绑定的源码 commit/tag、变更单、Release Authority 审批 | 仅受保护分支/标签；审批人具备权限；无未关闭 P0/P1 豁免 | 拒绝构建 |
| 2. 构建 | 干净容器/受控构建机；记录构建器身份、依赖锁定、构建参数 | 构建环境指纹；禁止未受控本地构建产物进入发布 | 失败/阻断 |
| 3. 自动化测试 | 单元、治理、注入器、安全回归（当前 007 基线 43/43 治理测试 + Android/JVM 测试基线） | 全部通过；测试报告与 commit 绑定 | 阻断 |
| 4. 16KB 对齐预检 | zip 解包检查所有 native `.so` 的 `p_align`/段对齐（现行 Android 16KB 页面要求）；APK zip 对齐检查 | 任一 `.so` 未 16KB 对齐/无 ELF 段信息即失败；不得跳过 | 阻断（已有 006/007 16KB 测试工具作为基线） |
| 5. 版本/候选包封存 | 计算未签名/已签名中间产物 SHA-256、大小、versionCode/Name、candidate_id | 产物与构建 commit 对应；候选包哈希进入审批单 | 阻断 |
| 6. 正式签名 | 调用 HSM/KMS 或受控签名服务（生产密钥，非测试密钥）；生成 APK Signature Scheme v2/v3+（与 007 治理策略一致） | 禁止回退测试签名证书；密钥指纹匹配生产策略；签名调用审计 | 阻断、告警 |
| 7. `apksigner verify` | 对最终 APK 运行 `apksigner verify --verbose --print-certs`（或等效受控验证） | 退出码 0；签名者证书指纹与生产策略/白名单匹配；关键校验通过 | 阻断；不得发布未验证 APK |
| 8. 16KB 复核 | 验证最终签名 APK 仍满足 16KB 对齐且 `zipalign -c -P 16 4`（或等效工具验证）通过 | 对齐未被签名/压缩破坏 | 阻断 |
| 9. 最终 SHA-256 | 计算最终 APK SHA-256，写入 manifest 并二次独立复算 | 两个独立计算一致；产物不可改（只读/封存） | 阻断 |
| 10. 发布授权验证 | 读取 `release_authorization.json`，验证 Ed25519 签名、生产公钥指纹、`expires_at≤24h` 且未过期、未撤销、`apk_sha256` 与最终 APK 一致、`candidate_id` 一致 | 使用生产 trust policy；禁止 DEV 密钥/回落；任一不符即拒 | 阻断，记录拒绝审计 |
| 11. 审计记录 + 远程 WORM 锚 | 追加 CI/发布审计记录并写入远程 WORM head；读取 verify | 远程锚写入/验证成功才允许产出可发布 manifest；失败即阻断 | 阻断 |
| 12. 产物交付 | 生成带签名/授权/哈希/证据指针的发布包与 manifest | 只交付通过 1–11 的产物；记录 Git commit/证据包 SHA-256 | 不满足即无产物 |

### 2.2 关键阻断规则

- **默认拒绝**：任何阶段工具缺失（如无 `apksigner`、无 HSM 适配器、无 WORM 凭据）都视为失败，不允许“跳过该步骤继续发布”。
- **测试/生产隔离**：CI 测试模式可生成模拟证据（`SIMULATED`），但输出必须带环境标记；生产发布器拒绝 `mode != PRODUCTION` 或含 DEV 公钥的授权/策略。**测试成功不得作为生产配置完成证据。**
- **不可变输入**：发布构建由 commit + 锁文件触发；发布授权与实际最终 APK SHA-256 绑定；签名后重新计算哈希；签名/授权后拒绝任何产物改动（只读存储/重复哈希校验）。
- **审计不可绕过**：CI 每步记录到本地/CI 审计（命令、退出码、工具版本、哈希、操作者/服务身份）并同步关键决策到远程 WORM；审计写入失败按阶段失败处理。
- **授权有效期**：release authorization 仅在签发至最终发布阶段有效（≤24h）；发布前过期必须重签；禁止修改系统时间绕过。
- **职责分离**：构建、签名、授权验证、发布审批使用不同账号/角色；CI 服务账号不能同时是 Release Authority。

### 2.3 与现有 007 基线的关系（不夸大）

| 项 | 007/008 现状 | 状态 |
|---|---|---|
| 16KB 对齐检查工具与测试 | 007 已有对齐验证与 CI 脚本；008 未改代码，引用 007 证据 | 工程测试基线 **PASS（TEST/SIMULATED）**；真实生产 APK 未构建 |
| 正式签名治理/签名流程 | 007 已交付签名策略与测试流程；生产签名密钥未配置 | 工程测试 **PASS（TEST）**；生产签名 **NOT_CONFIGURED** |
| `apksigner verify` 工具与测试 | 007 CI 测试模式覆盖；工具存在 | 测试 **PASS**；生产流水线未接入 HSM/WORM |
| 发布授权验证 | 007 代码强制 fail-closed，治理回归 43/43 PASS；008 隔离验证检查 5 拒绝错误签名 | 代码 **PASS**；未经生产信任根演练 |
| 远程审计锚 | 007 代码要求 remote anchor 必填；008 隔离 mock 锚 head 验证 PASS（seq=4） | 代码/MOCK **PASS**；真实 WORM **NOT_CONFIGURED** |
| 完整生产 CI 阻断 | 007 生产模式因 trust policy / remote anchor 未配置而退出 3 | 阻断本身 **PASS（fail-closed）**；端到端生产发布 **NOT_TESTED / NOT_CONFIGURED** |

### 2.4 CI 生产阻断验收清单

- [ ] 生产 CI runner 为受控/隔离环境；构建、签名、发布权限分离；审批人具名。
- [ ] HSM/KMS 生产签名适配器通过集成测试（签发结果由公钥验证；私钥不可导出）。
- [ ] 16KB 对齐检查对至少一个真实候选 APK 与一个负例 APK 验证（负例必失败）。
- [ ] `apksigner verify` 使用生产证书指纹白名单，错误签名/未签名/降级签名方案全部失败。
- [ ] 最终 SHA-256 与 release authorization 绑定，篡改任意字节必导致发布门拒绝。
- [ ] 远程 WORM 真服务联调：append/verify/冲突 409/服务中断/本地日志回滚/截断 全部按 fail-closed 阻断。
- [ ] 一次完整演练从 commit 到可发布 manifest 产生完整审计链；所有负例被阻断且可追溯。
- [ ] 独立审查对 CI 证据与日志给出书面意见（I 报告）。

**H 项结论：远程 WORM 与 CI 阻断方案设计 **PASS（DESIGN_ONLY）**；真实远程 WORM/生产签名/生产 CI 串联 **NOT_CONFIGURED**；现有 fail-closed 代码与隔离/mock 证据 **PASS（TEST/SIMULATED）**；不得将设计或模拟成功表述为生产接入完成或 APK 已可发布。**