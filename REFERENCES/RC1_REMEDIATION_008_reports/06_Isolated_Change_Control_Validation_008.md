# F. 独立目录变更控制隔离测试报告

## 1. 测试范围与边界（先声明）

- **范围标记**：`SIMULATED_ISOLATED_LINUX_DIRECTORY_ONLY_NOT_WINDOWS_FIELD`
- **执行时间**：2026-12-25 16:37:26–16:37:27 UTC = 2026-12-26 00:37:26–00:37:27 UTC+8
- **执行主机**：Linux VM `vefaas-i5x0vxom-wpj7f5g7lo-dcn9cc813vv78tdmjr90-sandbox`（内核 6.6.95.bck.4-rc6-amd64 x86_64，Debian；调度 UID 1234）
- **独立测试目录**：`/home/user/Doubao/chats/38461947471314178/RC1_REMEDIATION_008/isolated_change_control_20261226`
- **代码基线**：`feature/rc1-remediation-008` @ `2912dd9859d7df395e2cdb593101e3c922fc46c5`；worktree：`/home/user/Doubao/chats/38461947471314178/MG4X-NavVoice-Lab-wt/remediation008`
- **新增工具**：`release-pipeline/tests/change_control_validation_008.py`（672 行，仅测试/隔离验证工具；未改生产代码，未合并）
- **未授权模拟主体**：Linux 本地用户 `nobody`（uid 65534），通过 `sudo -n -u nobody` 执行真实权限/信号拒绝测试；受控目录由调度用户 1234 持有，权限仅允许本人（以及 root）写。
- **与 Windows 现场的区别**：
  - Linux POSIX 权限 ≠ Windows NTFS ACL/服务/计划任务；`nobody` 是本地低权限用户，不等同于现场 `CodexSandboxOffline/Online`。
  - mock service 是隔离测试进程（`mode=ISOLATED_MOCK_SERVICE_NOT_REAL_PROXY`），不是真实注入器/Windows 服务；发布门为隔离 mock gate，未部署到现场。
  - **未触碰** Windows 现场目录、现场 ACL、现场计划任务/服务/进程；`field_touched=False`（校验报告字段），仅用 `SIMULATED` 模型验证治理逻辑。

## 2. 结果总览

- 报告文件：`RC1_REMEDIATION_008/isolated_change_control_20261226/validation_report_008.json`（SHA-256 `222719a42daa6b660f76d0904b2946950b586b556d802b0528899d9ae403c885`）
- 原始输出：`RC1_REMEDIATION_008/logs/30_change_control_008.log`（SHA-256 `6b89fb52a96ebef923edbeb6b535da81186dbbea11f61070c51f0d7193ab12a2`）
- 汇总：**total=12，PASS=11，FAIL=0，UNKNOWN=1**
- 复跑 007 治理回归：`release-pipeline/tests/test_governance_006.py` 17/17 + `test_governance.py` 26/26 = **43/43 PASS**（`logs/31_governance_007_regression.log`；原 007 生产代码未修改）。

| 检查 ID | 名称 | 结果 | 关键证据 |
|---|---|---|---|
| 1a | 未授权账户不能修改受控测试注入器 | **PASS** | `nobody` uid 65534 写 `field/injector/proxy_server.py` → `PermissionError`；hash 不变 |
| 1b | 宽 ACL 副本允许未授权修改（模拟现场风险） | **PASS** | 同一 `nobody` 写 `field_wide_acl/proxy_server.py` 成功；hash 变化（用于复现现场继承 Modify 风险，不是安全通过项，而是“模拟验证通过”） |
| 2a | 未授权脚本不能覆盖受控配置 | **PASS** | `nobody` 写 `field/store_rules.json` → `PermissionError`；配置 hash 不变 |
| 2b | 宽 ACL 副本可被未授权覆盖且哈希可检测 | **PASS** | `nobody` 覆盖成功；hash 检测到 `proxy_server.py`、`store_rules.json` 均变化 |
| 3a | 未授权进程不能停止测试服务 | **PASS** | `nobody` 向 mock service PID 1635 发 `SIGTERM` → `PermissionError(errno=1)`；服务仍存活 |
| 3b | 无授权重启脚本被拒绝并留审计 | **PASS** | 无授权重启 helper 返回 `rc=3`；服务仍存活；审计写入 `restart_refused`（seq 2） |
| 4 | 文件哈希变化相对基线 manifest 可检测 | **PASS** | `changed_files=['proxy_server.py','store_rules.json']`，`changed_count=2` |
| 5 | 未授权更新被真实治理代码拒绝 | **PASS** | `governance.apply_rule_switch` 使用错误签名者（新生成 wrong Ed25519 key）→ `GovernanceError: release authorization rejected: authorization signature verification failed`；规则未变；审计条数未变 |
| 6a | 合法更新经审计记录 actor 与哈希链 | **PASS** | `actor=release-admin`，`fields_ok=True`，`chain_valid=True`，`records=4`，备份存在，mock 远端锚 head 前进（seq=4） |
| 6b | 未授权直接改写的执行主体归因（应用层审计） | **UNKNOWN** | 哈希监控检测到 2 个文件变化；但应用/文件系统层不保存写入者 UID，无 OS audit/EDR 身份；需部署 OS 审计/EDR/文件完整性遥测（未配置） |
| 7 | 未授权修改后发布门 fail-closed | **PASS** | 检测到完整性变化后隔离 mock release gate 返回 `DENY`（未部署到现场） |
| 8 | 合法更新全链路审计 + 服务重启记录 | **PASS** | `rule_change` seq=3、`service_restart` seq=4；`old_pid=1635 → new_pid=1647`；`audit_valid=True`，备份存在 |

说明：检查编号按原工具输出顺序（7 排在 6a 之前）；`1b`/`2b` 的“PASS”表示“成功复现了宽 ACL 风险”，不是“现场变安全”。现场没有执行任何这些操作，现场宽 ACL 与旧注入器状态未改变。

## 3. 对 008 八项验证要求的逐项映射

| 用户要求 | 对应检查 | 结果 | 限制/备注 |
|---|---|---|---|
| 1. 未授权账户是否能够修改测试注入器 | 1a + 1b | **PASS（受控实例拒绝）**；宽 ACL 副本 **可修改**（复现现场风险） | 仅 Linux 目录模拟，非 Windows NTFS 现场 |
| 2. 未授权脚本是否能够覆盖测试配置 | 2a + 2b | **PASS（受控实例拒绝）**；宽 ACL 副本 **可覆盖且被 hash 检出** | 同上 |
| 3. 未授权进程是否能够重启测试服务 | 3a + 3b | **PASS（受控实例不可杀进程；无授权 restart helper rc=3 且审计）** | mock service 非真实 Windows 注入器 |
| 4. 文件哈希变化能否被检测 | 4 | **PASS** | manifest 对比检测到 2 文件变化 |
| 5. 未授权更新能否被拒绝 | 5 | **PASS** | 真实 `governance.apply_rule_switch` 验签失败拒绝；规则/审计计数不变 |
| 6. 审计日志是否记录变更主体 | 6a + 6b | **部分 PASS**：合法授权路径记录 `actor=release-admin`、授权 ID、旧/新 hash、备份、链哈希；**未授权直写主体归因 UNKNOWN** | 需要 OS 审计/EDR；应用层不能凭空识别 OS writer |
| 7. 未授权修改发生后是否停止发布 | 7 | **PASS（mock gate）** | 仅隔离环境；现场没有部署该 gate |
| 8. 合法更新是否留下完整审计记录 | 8 + 6a | **PASS** | 启动 seq1、拒绝重启 seq2、授权变更 seq3、服务重启 seq4；链 `valid=True`；anchor head seq=4，anchor record hash `88c76f51...1566` |

## 4. 合法授权更新链路摘要（检查 5/6a/8）

1. 工具预先生成/使用隔离测试用 Ed25519 密钥对（测试私钥位于隔离目录 `keys/authorization.private.pem`，mode 0600；**仅测试用途，不进入证据 zip，不代表生产信任根**）。
2. 合法更新使用 `AUTH-CC-008-ISOLATED-001` 授权，签名验证通过后，真实治理模块 `governance.apply_rule_switch` 执行：
   - 备份旧规则（`store_rules.json.bak-governed-20261225-163727-1634`）；
   - 写入授权后的规则（`new_rules_version=008-rules-2-authorized`，`new_rules_sha256=4c804de019d8d15af4ced75ba53052996709db46ec7805e999bd7271a115d786`）；
   - 追加审计 seq=3：`event=rule_change`、`actor=release-admin`、`authorization_id`、`old/new_rules_sha256`、`backup_path`、`prev_record_sha256`、`record_sha256` 等字段完整；
   - 服务重启追加 seq=4：`service_restart`，`old_pid=1635`、`new_pid=1647`、`loaded_rules_sha256`、`authorization_id`。
3. 审计链校验 `valid=True`，记录数 4，head seq=4，head `record_sha256=88c76f5161250d2ed63b6f3b90d396197702be4a9fc4b378caf84e9dc0bb1566`，与 mock 远端锚 head 一致。
4. 合法更新留下了操作者、授权、规则哈希、备份、pid 迁移、链式哈希与锚点前进的完整证据；但该“远端锚”为测试环境 mock，**不是真实远程 WORM**（见 H 报告）。

## 5. 风险与结论

- 隔离验证证明：007 已实现的签名授权 + 审计链 + fail-closed 发布门 + 文件完整性检测在受控 Linux 目录中按预期工作（11 PASS，0 FAIL）。
- 对照宽 ACL 副本说明：**只要现场保持当前继承宽 Modify ACL，低权限主体仍可改写注入器/规则**；仅靠应用层 hash 检测不能阻止首次篡改，也不能识别未授权直写的 OS 主体（6b UNKNOWN）。因此现场必须靠“OS 权限 + 访问控制 + 审计/EDR + 进程隔离”与治理代码共同闭环。
- 本报告所有 PASS 均为 `SIMULATED`，不得用于宣称 Windows 现场验证通过；现场仍是旧版、宽 ACL、外部 SSH 可写，P0 未关闭。

**F 项结论：隔离变更控制验证 **SIMULATED / 11 PASS / 0 FAIL / 1 UNKNOWN**；行为验证涵盖拒绝未授权写入/篡改检测/未授权重启拒绝/签名拒绝/合法审计/发布门阻断；变更主体归因 6b 为 UNKNOWN；现场零触碰。**