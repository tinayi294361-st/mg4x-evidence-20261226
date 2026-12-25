# MG4X AI Copilot — REMEDIATION 008 总报告
## 现场变更归因、密钥资产治理与发布信任链准备

- 生成时间：2026-12-26（UTC+8）
- 阶段性质：**只读调查 + 独立目录隔离验证 + 治理设计**；未执行现场修改、密钥操作、APK 发布、ARM64 测试或车辆测试。
- 唯一冻结基线：RC1 `v2.0.0-rc1` @ `c591455aeb0f6362a4360c93101017e9e83bb735`
  - RC1 APK SHA-256：`bf2c7fe9db3b6d8e4a67f8967f8c59612029534a8b51b3f9b625b1692dd4f1e6`（APK 未变）
- 005 基线：`d2d496c62e7e53bcc60aa769e40d3b454fa8e366`（未改）
- 006 基线：`d834abc3911d11b6b1ef07b07285720f7cc302ba`（未改）
- 007 基线：`86073c09401e4bbe814446228aab24a7a438d6fa`（未改；007 证据包 `4071e38079c12ebc1d8a91418c6c0ddec073be3a897f16661643eb98b339c260` 未变）
- 008 分支：`feature/rc1-remediation-008`；唯一新增提交 `2912dd9859d7df395e2cdb593101e3c922fc46c5`（仅隔离验证工具 `release-pipeline/tests/change_control_validation_008.py`，未改生产代码；工作树 clean；未合并）
- **最终总评：C（维持 007，未提升；P0/P1 仍开放，不得申请 RC4、ARM64 或 8155P 实车测试）**

---

## 一、七类最终评级（依据 008 实际证据）

| 类别 | 008 评级/状态 | 依据摘要 |
|---|---|---|
| 工程代码 | **B** | 008 未改生产代码；007 基线回归治理测试 43/43 PASS；新增隔离变更控制工具 11 PASS / 0 FAIL / 1 UNKNOWN；前序 P2/P3 残余保留，无新增应用功能 |
| Windows 现场治理 | **C（未达准入，P0 未关闭）** | 现场旧 `proxy_server.py` 仍在运行（`4c73b0a0...89d3`）；调查窗口内仍发生外部 SSH 驱动的 v403→v407 规则/APK 更新与重启；宽 ACL 与无授权脚本仍在；历史 RC2 投递链只读复核完成但未获授权修复 |
| 密钥资产治理 | **C（清单/审计完成，处置未执行）** | 已完成 8 个 `.key.pem`、`_secrets.json`、`_recovery.json` 及新发现 `pki\leaf.key.pem` 的元数据/ACL/依赖清单；明文密钥 + 继承宽 Modify ACL 未处置（按要求未读内容、未轮换、未删除） |
| 生产信任链 | **C（代码 fail-closed 与设计 PASS，真实资源 NOT_CONFIGURED）** | 007 强制 trust policy/remote anchor 与 24h 上限保留；008 完成 HSM/KMS、WORM、CI 阻断治理设计；真实 HSM/KMS、生产证书、生产 Ed25519 信任根、远程 WORM 均 `NOT_CONFIGURED`，CI production 仍拒绝运行 |
| 外部独立审查 | **BLOCKED / NOT_SIGNED** | 008 已整理 DSH/第三方审查材料包与签署模板；无真实审查主体、范围、时间、结论与签署，不得伪造 |
| ARM64 准入 | **BLOCKED** | 条件 1（外部审查）、5（正式签名治理）、6（真实 ARM64 设备）、7（真实 Sherpa native）、8（真实语音闭环）仍未满足；条件 6–8 保持 `NOT_TESTED` |
| 真实设备运行 | **NOT_TESTED** | 008 未进行 MG4X 8155P 实车测试、未安装车机、未做车辆控制 |

**总评 C 的结论**：008 把“谁在持续改动现场”从 `UNKNOWN` 推进到可审计证据链（Tailscale peer `muse` / `100.101.178.3` 的 SSH 公钥会话及时间窗内的规则改写/重启），并完成密钥资产基础盘点、隔离变更控制验证与信任链/WORM/CI 设计；但 008 按要求未动现场、未处置明文密钥、未建立真实生产信任根/WORM、无外部审查签署，P0/P1 仍未关闭，因此不提升评级，不进入发布或测试。

---

## 二、008 关键发现（证据摘要）

### 1. 现场持续变更来源：已定位到 SSH 入口，不再是“匿名自动更新”（P0 归因进展）

- 2026-12-26 00:27:07（+08:00）只读快照：现场 `store_rules.json` 指向 `MG4X-AmapCar-0.6.1-v407-cluster.apk`，`proxy_server.py` 仍是旧版（`4c73b0a0...89d3`），当前 `python.exe` PID `9916`，创建时间 `00:26:52.217`，父进程 `1556 svchost.exe(Schedule)`（Task Scheduler 服务）。
- 调查窗口内记录到现场从 v403→v404→v405→v406→v407 的 APK/规则/备份时间线；例如 v406 APK ctime `00:15:51` / mtime `00:17:14`，v407 APK ctime `00:24:59` / mtime `00:26:08`。
- **已证实（PASS）**：Windows PowerShell 经典日志在 `00:17:34.723` 记录一条 PowerShell 命令，直接在现场目录执行 `Copy-Item ...bak-before-amapcar-v406...` 与 `Set-Content store_rules.json`，将规则从 v405 改为 v406；同一时间窗 OpenSSH 日志有来自 `100.101.178.3` 的 SSH 会话（`00:17:33.489–00:17:35.229`，publickey 用户 `29436`，ED25519 `SHA256:Hv0wW...M6Fo`）。
- **时间关联（日志推断）**：`store_rules.json` mtime `00:26:31.480`（v407）落在 SSH 会话 `00:26:28.300–00:26:32.572` 内；新 PID `9916` 的创建时间 `00:26:52.217` 落在 SSH 会话 `00:26:51.036–00:26:52.576` 内；Task `MG4APKProxy` LastRun 同为 `00:26:52`，LastTaskResult `267009`（运行中）。
- **SSH 统计**：OpenSSH/Operational 近 6 小时 982 条事件，324 次 Accepted publickey 全部来自 `100.101.178.3`（00:15–00:30 有 88 次）；Tailscale 状态显示 peer `muse`（`muse.tail47fee9.ts.net`，IP `100.101.178.3`，在线）。Tailscale 本机为 `yi`（`100.69.50.55`）。
- **机制澄清**：`MG4APKProxy` 计划任务触发器是一次性未来时间 `2027-12-25T23:14:51+08:00`，不会自动触发；未发现引用现场目录的 Windows 服务、启动项、Run 键或自定义 WMI 订阅。持续变更是外部 SSH 会话显式执行规则改写与任务启动，而不是已发现的常驻更新器/计划任务触发器。
- **仍为 UNKNOWN**：`100.101.178.3`（Tailscale 节点 `muse`）背后的具体操作者/程序身份；Task Scheduler Operational 日志未启用（RecordCount 0），Security 4688 无事件，PowerShell Operational 4103/4104 无匹配，因此 v407 命令正文、各次改写的完整父进程无法由本机现有日志独立还原；不得把文件所有者、进程名或 `muse` 节点名直接等同于责任个人。

详细证据：`02_Windows_Process_Origin_and_Attribution_008.md`、`03_Windows_File_Changes_ACL_Automation_008.md`；原始快照见 `evidence/windows_readonly/snapshot_20261226_002707/`。

### 2. 历史 RC2 两次投递链：只读复核完成，确认无授权验证/无主体审计（FAIL）

- 只读抓取 `proxy.log`（快照 `27_proxy_log_snapshot_0029.log`，3,314 行）显示：
  - RC2 代理由 `19:56:09` 启动，APK 指向 `C:\Users\29436\MG4-APK-Injector\apk\mg4x-copilot-2.0.0-rc2.apk`（实际 APK 哈希 `1350531220597183...9565`，59,257,992 bytes，ctime `2026-12-25 19:55:19`）。
  - `19:56:41` 对同一远端 APK URL 有 **2 次 serve 规则命中**：一次 Range `0-0` 的 1 byte 探测（HTTP 206），一次 Range `0-59257991` 的完整 59,257,992 bytes 投递（206，`19:56:43` 完成）。若“两次投递”指日志中的两次 serve 命中，则两次均证实；若指两次完整 APK 下载，则保留日志只证实 **1 次完整下载 + 1 次 1 字节探测**，未发现第二次完整下载。
  - 请求 UA 分别为 `okhttp/3.14.9` 与 `OkDownload/1.0.7`；`proxy.log` 不记录客户端 IP，无法确定下载端设备/操作者。
  - 当时现场 `proxy_server.py` 无 release authorization/trust policy/audit 校验；`store_rules.json` 无 `candidate_id/apk_sha256/authorization_path`；只存在纯文本 `proxy.log`，无授权决策、无主体、无防篡改链。
- 分类：已证实事件（serve 字节与哈希、APK 元数据、旧版代码状态、RC2 `QUARANTINED`）；日志推断事件（RC2 APK 与规则切换；SSH 会话 `19:56:03–19:56:14` 时间相邻）；无法确认事件（下载端设备/操作者、19:56:09 精确 PID、日志创建前是否还有其他 RC2 投递）。
- 008 未再次投递/运行/复制 RC2 或 RC3 到现场；仅读取 `proxy.log` 与 APK 元数据/哈希用于复核。

详细证据：`04_RC2_Delivery_Chain_Review_008.md`。

### 3. 密钥资产治理：资产清单/权限审计完成，明文密钥风险仍开放（P1）

- `C:\Users\29436\MG4-APK-Injector\certs\keys`：8 个 306-byte `.key.pem`（`EM_DV/EV/OV_*__aaa.key.pem`）、`_secrets.json`（1,307 B）、`_recovery.json`（5,682 B）；mtime 均 `2026-11-10 08:05:20`，ctime `2026-12-21 20:55:22`。**未读内容、未计算哈希、未导出/复制/删除/替换/轮换。**
- 新发现：`C:\Users\29436\MG4-APK-Injector\pki\leaf.key.pem`（1,708 B，活跃 TLS 叶子私钥；`proxy_server.py` 的 `KEY_PATH` 直接引用）与 `pki\chain.pem`（5,143 B，证书链）。`pki` 同样继承宽 Modify ACL。
- ACL：现场目录、脚本、规则、`certs`、`certs\keys`、`pki` 均继承 `YI\CodexSandboxUsers:(M)`（本地组，成员 `CodexSandboxOffline`、`CodexSandboxOnline`）与未解析 SID `S-1-5-21-1747393165-3851474344-2974873486-1957477849:(M)`；`Administrators`/`SYSTEM`/`YI\29436` 为 FullControl。Owner 为 `BUILTIN\Administrators`，继承未禁用。
- 用途证据仅来自脚本源码注释与常量：`certs\recover_keys.py` 说明其用于还原 eMudhra 2025-04-30 KGC 缺陷的 8 张弱密钥中间证书私钥，`sign_leaf.py` 用其签发叶子证书并写入 `pki\leaf.key.pem`/`chain.pem`；`_recovery.json` 在脚本注释中描述为每个 SPKI 的 d 值与命中证书名。**未读取密钥内容，不验证密钥有效性/证书链状态；用途确认需授权密钥管理员受控核对。**
- 在 `MG4-APK-Injector`、`Documents`、`Desktop`、`Downloads` 按文件名检索未发现额外副本；其他位置/离线备份/云端副本 `UNKNOWN`。
- 风险：明文高敏感私钥/恢复材料 + 继承宽 Modify ACL + 活跃外部 SSH 写路径；可被未授权读取、替换或删除，影响 TLS 服务身份；建议仅登记为待治理，不在 008 处置。

详细证据：`05_Key_Asset_Inventory_and_Permission_Risk_008.md`。

### 4. 独立目录变更控制验证：控制模型 11 PASS / 0 FAIL / 1 UNKNOWN（SIMULATED）

- 在独立目录 `RC1_REMEDIATION_008/isolated_change_control_20261226` 执行，新工具提交于 `2912dd9859d7df395e2cdb593101e3c922fc46c5`，使用 Linux VM 低权限用户 `nobody` (uid 65534) 做真实权限/信号拒绝测试；未靠近或写入 Windows 现场目录。
- 验证结果：
  - 受控隔离实例：`nobody` 修改 `proxy_server.py`、覆盖 `store_rules.json`、向 mock 服务发 `SIGTERM` 均被 `PermissionError` 拒绝；无授权重启脚本 rc=3 并写入 `restart_refused` 审计；文件哈希变化可检测；真实治理代码拒绝错误签名者的规则更新（`release authorization rejected: authorization signature verification failed`，规则哈希与审计计数不变）；合法签名更新记录 `actor=release-admin`、完整 `rule_change` 字段、备份、链校验与 mock 远端锚 head seq=4；服务重启记录 `old_pid=1635 → new_pid=1647`。
  - **对照宽 ACL 副本**（模拟现场继承 Modify ACL）：`nobody` 可成功改写 `proxy_server.py` 与 `store_rules.json`，检测器报告 2 个文件哈希变化并让 mock 发布门 fail-closed `DENY`——证明当前现场宽 ACL 的真实绕过风险，也说明仅有应用层哈希检测并不足够。
  - **UNKNOWN 项 6b**：未授权直接文件改写被哈希检测发现，但应用层审计/文件系统不能记录 OS 写入者 UID；没有 OS audit/EDR 时，未授权改写的“变更主体”仍不可归因（需部署 OS 审计/EDR/受控 ACL）。
- 边界：全部为 `SIMULATED`（Linux 隔离目录），**不是 Windows 现场验证**；现场仍是旧版、宽 ACL、外部 SSH 可写；不得把隔离 PASS 写成现场 PASS。

详细证据：`06_Isolated_Change_Control_Validation_008.md`；原始 JSON：`evidence/isolated_change_control/validation_report_008.json`。

### 5. 生产信任根、远程 WORM 与 CI 阻断设计：设计 PASS，真实资源 NOT_CONFIGURED

- 008 完成 G（HSM/KMS 责任主体、密钥生命周期、授权签名验证、DEV/PROD 公钥隔离、撤销/过期、访问审计、故障 fail-closed）与 H（远程 WORM 接口/不可改写/回放检测/中断停发/权限留存；CI 构建→16KB→正式签名→`apksigner verify`→SHA-256→授权验证→审计→失败阻断）方案。
- 现状仍为：`release-pipeline/trust/production_trust_policy.json` `mode=PRODUCTION`, `trust_root_status=NOT_CONFIGURED`；`remote_audit_anchor.json` `enabled=false`, `status=NOT_CONFIGURED`；无真实 HSM/KMS 凭据、无生产证书、无真实 WORM 服务；007 CI production 退出 3。008 没有使用测试替身冒充生产接入。
- 008 未修改 CI/生产代码；治理测试回归 43/43 PASS，隔离验证工具 11/12 PASS + 1 UNKNOWN。

详细证据：`07_Production_Trust_Root_HSM_KMS_Plan_008.md`、`08_Remote_WORM_and_CI_Release_Blocking_Plan_008.md`。

### 6. 外部独立审查：材料与模板已备，状态仍 BLOCKED / NOT_SIGNED

- 008 已整理 RC1 基线、005/006/007 提交与 diff、007 证据包、发布授权机制、B/C/D/E 现场与密钥报告、G/H 设计、16KB/签名 CI 证据及开放问题清单，并附独立审查签署模板（全部字段留空待填）。
- 无真实 DSH/第三方审查主体、审查人员身份、日期、范围、结论与签署；内部测试与 Windows 隔离验证不替代外部审查。状态保持 **BLOCKED / NOT_SIGNED**。

详细证据：`09_DSH_External_Review_Materials_and_Signature_Template_008.md`。

---

## 三、008 禁止项遵守声明

- 未修改 Windows 现场目录/脚本/规则/ACL/计划任务/服务，未终止或重启现场进程；现场 `proxy_server.py` 仍为 `4c73b0a0...89d3`、`store_rules.json` 仍为 v407（快照 `047e7737...0b50`）。
- 未读取/导出/复制/删除/替换任何私钥；未对 8 个 `.key.pem`、`_secrets.json`、`_recovery.json`、`pki\leaf.key.pem` 计算哈希或打开内容；仅记录路径、大小、时间戳、ACL、文件属性与脚本引用。
- 未执行密钥轮换、未配置生产签名密钥、未发布 APK、未生成 RC4、未运行/测试 RC2/RC3、未安装车机、未做 ARM64/8155P 测试、未执行车辆控制。
- 未修改/合并 005、006、007；008 仅在自有分支 `feature/rc1-remediation-008` 增加隔离验证工具提交 `2912dd9`。
- 008 到此停止，等待下一阶段明确授权；下一阶段若获授权，建议按 J 报告优先级先做现场访问隔离/SSH 变更源控制授权、密钥受控核对与 ACL 收敛，再进行生产信任根 provisioning 与真实外部审查。

---

## 四、A–K 交付索引

| 交付 | 文档 | 主要内容 |
|---|---|---|
| A | `00_FINAL_REPORT.md`、`01_Baseline_and_Protection_Record.md` | 总报告、基线与保护记录 |
| B | `02_Windows_Process_Origin_and_Attribution_008.md` | 现场进程、父子链、SSH/任务/服务来源归因 |
| C | `03_Windows_File_Changes_ACL_Automation_008.md` | 文件变更、备份时间线、ACL、自动化任务与脚本 |
| D | `04_RC2_Delivery_Chain_Review_008.md` | 历史 RC2 投递链复核与证据分类 |
| E | `05_Key_Asset_Inventory_and_Permission_Risk_008.md` | 密钥资产清单、ACL、依赖与暴露风险 |
| F | `06_Isolated_Change_Control_Validation_008.md` | 独立目录变更控制隔离验证（11 PASS/1 UNKNOWN） |
| G | `07_Production_Trust_Root_HSM_KMS_Plan_008.md` | HSM/KMS 生产信任根治理设计 |
| H | `08_Remote_WORM_and_CI_Release_Blocking_Plan_008.md` | 远程 WORM、回放检测与 CI 发布阻断设计 |
| I | `09_DSH_External_Review_Materials_and_Signature_Template_008.md` | DSH/第三方独立审查材料与签署模板（空） |
| J | `10_Issues_and_Priorities_008.md` | P0/P1/P2/P3 问题清单、责任归因与证据 |
| K | `11_Evidence_Package_SHA256_and_Git_State_008.md` | 证据包、SHA-256 清单、commit、工作树状态 |

**最终结论：008 完成 A–K 交付并停止。总评 C；不申请 RC4，不进入 ARM64/8155P 测试，不执行任何现场修改或密钥操作，等待下一阶段明确授权。**