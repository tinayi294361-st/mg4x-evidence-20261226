# C. Windows 隔离注入器验证报告（006）

**状态：隔离验证 PASS（27/27 + Windows 治理测试 36/36）；现场部署 BLOCKED（未部署，按任务禁止）**  
**边界：仅在独立目录 `C:\Users\29436\MG4X-Injector-006-Validation\instance-006` 验证，未写入现场，不代表现场已治理。**

## C-1 隔离实例与测试材料

- 代码包：`patches/006_release_pipeline_code.zip`（69,443 bytes，SHA-256 `f597c22c5c08c1dac004d1bed371f2604ee20ef555c4346d0eb4ef8268a5b179`）。
- 解压位置：`C:\Users\29436\AppData\Local\Temp\mg4x-006-validation\release-pipeline`（重新下载后 SHA-256 校验一致）。
- 隔离实例：`C:\Users\29436\MG4X-Injector-006-Validation\instance-006`（全新目录）。
- 密钥目录：`C:\Users\29436\MG4X-Injector-006-Validation\keys-006`（实例与注入器目录之外，`no_private_key_material_in_instance_injector` 检查通过）。
- Windows 解释器：`C:\Users\29436\AppData\Local\Programs\Python\Python312\python.exe`（含 `cryptography 51.0.1`；默认 PATH 中的 Python 不含该包，首次调用因导入失败，改用显式解释器后通过）。

## C-2 执行结果

| 测试 | 平台 | 结果 | 日志 |
|---|---|---|---|
| `windows_instance_validation_006.py`（27 项） | Windows | **PASS 27/27**（`{"passed": 27, "failed": 0}`） | `logs/42_windows_006_isolated_validation.log` |
| `test_governance_006.py`（14 项） | Windows | **PASS 14/14** | `logs/43_windows_006_governance_tests.log` |
| `test_governance.py`（22 项） | Windows | **PASS 22/22** | `logs/44_windows_006_governance_005_regression.log` |
| 同上 14 项 | VM Linux | PASS 14/14 | `logs/10_governance_006_tests.log` |
| 同上 22 项 | VM Linux | PASS 22/22 | `logs/11_governance_005_regression.log` |
| JVM 全量 | VM Linux | PASS 223/223，0 fail，0 skip | `logs/20_junit_all_006.log` |

隔离执行原始结果：`evidence/windows006/instance_006_validation_summary_006.json`、`instance_006_injector_audit.jsonl`（24 条，链有效）、`instance_006_expired_startup_audit.jsonl`。

## C-3 隔离验证覆盖项（27/27）

1. 密钥在实例目录之外生成（Ed25519，指纹 `469240f28ea53695c99f19918dda1647e045124f2da350415b8184191b6950a6`）；实例内注入器目录不含私钥。
2. 错误密钥生成/使用：错公钥拒绝并审计。
3. 带 `expires_at` 的签名授权生成；缺 `expires_at`、过期授权（2020-01-02）拒绝并审计；签名篡改拒绝。
4. 身份绑定：6 项（package/version_code/version_name/commit/tag/signer cert）任一不匹配均拒绝（`accepted=[]`）。
5. APK 篡改拒绝并审计（实际 SHA 与预期 SHA 打印）；APK 替换后旧授权重放拒绝（`apk_sha256` 不匹配）；规则 `apk_sha256` 篡改拒绝。
6. 未知 APK 默认拒绝；无授权候选拒绝并审计；RC2/RC3 不可服务（由治理测试覆盖）。
7. 生产信任策略 `NOT_CONFIGURED` fail-closed；隔离 DEV 信任策略接受 pinned 测试公钥（仅隔离）。
8. 远程审计锚 `NOT_CONFIGURED` fail-closed，不降级本地校验。
9. 规则切换：`store_rules.json` 签名备份 `store_rules.json.bak-governed-20261225-152827-42804`；审计记录 `rule_change` 含 `actor`、`old_rules_sha256`/`new_rules_sha256`（前后哈希）、`authorization_id`、`reason`、`seq`。
10. 运行时 `Rules`：startup 成功；合法 serve 通过；已验证 fd 固定（篡改路径文件后新 serve 被拒，已打开 fd 仍为原始字节）；`serve_refused` 审计事件。
11. 过期授权在 `Rules` 启动时拒绝并写 `startup_refused` 审计（独立审计文件链有效）。
12. 审计链 24 条记录有效，覆盖 `startup`/`verify_ok`/`verify_rejected`/`serve_verified`/`serve_refused`/`startup_refused`/`rule_change` 等；`verify_rejected=17`、`verify_ok=2`。
13. 现场目录三文件前后哈希/mtime 未变（`field_directory_unchanged_by_validation=True`）。

## C-4 现场目录保护与差异

- 隔离脚本运行前后对现场 `proxy_server.py`、`store_rules.json`、`proxy.log` 做哈希快照：均未变；006 对现场零写入。
- 本次现场快照与 005 调查相比已发生外部更新：`proxy_server.py` 哈希未变（仍旧版），但 `store_rules.json`、`proxy.log`、`apk/` 与脚本文件有外部变更（见 B）。因此现场旧版与治理版差异、迁移、回滚与部署风险如下（仅方案，未执行）：

### C-4-1 旧版 vs 治理版差异

| 控制项 | 现场旧版 | 006 治理版 |
|---|---|---|
| 启动校验 | 读 `store_rules.json` 即服务，无 candidate/manifest/签名 | 必须显式 `candidate_id`、匹配 manifest 与签名授权、校验 APK SHA-256 后才启动 |
| 授权 | 无签名授权；规则可直接改 | Ed25519 签名绑定 13 字段（含 `expires_at`）；缺授权/过期/错签/绑定不匹配拒绝 |
| 规则切换 | `update_rules.py`/手工改写 + `restart_proxy.ps1` 任意切换 | `apply-rules` 需签名授权、operator/authorization_id/reason、备份、前后哈希与 actor 审计；运行中不热加载 |
| APK 漂移 | 只按路径/文件名，运行中可替换 | 每次 serve 前校验哈希并从已校验 fd 流式返回（POSIX 替换窗口收窄；Windows OS 共享语义） |
| 审计 | `proxy.log` 文本，无哈希链/无 head | 哈希链 JSONL + `.head` + 线程/进程锁；每次决策记录；启动/服务/拒绝全审计 |
| 信任根 | 无 | DEV 测试锚与 PRODUCTION 策略隔离；生产策略 `NOT_CONFIGURED` fail-closed；无策略路径时仍为 005 legacy 模式（部署必须强制传 `--trust-policy`） |
| 远程审计 | 无 | 可选远程 HTTPS anchor；本次 `NOT_CONFIGURED`；未启用时仅本地校验（生产需强制配置） |
| 规则格式 | 现有 `store_rules.json` 无 `candidate_id`/`apk_sha256`/`authorization_path` | 必须包含上述字段且与 manifest/授权一致 |

### C-4-2 迁移方案（待批准后执行，不在 006 执行）

1. 在维护窗口停止 `\MG4APKProxy` 与旧 proxy 进程，记录现场全目录哈希/备份。
2. 安装治理版 `proxy_server.py`、`governance.py`、`governance_cli.py`、`release_authorization.py`、`trust_policy.py`、`remote_audit_anchor.py` 与 `release_manifest.json`；私钥不放现场。
3. 将现有应用 APK 纳入独立 manifest 候选（逐文件计算 SHA-256、包名、versionCode/Name、签名证书指纹），生成独立签名授权；**RC2/RC3 永久禁止**；旧的无关 APK 服务须审批后按白名单迁移。
4. 重写 `store_rules.json` 为治理格式（显式 `candidate_id`、`apk_path`、`apk_sha256`、`authorization_path`），使用 `governance_cli.py verify` 校验通过。
5. 收紧目录 ACL（移除 `CodexSandboxUsers` 等 Modify 主体），限制仅操作账户/管理员可写；部署生产/受控信任策略（当前 `NOT_CONFIGURED`，需先完成生产信任根与远程锚）。
6. 先以隔离端口/测试 APK 启动验证，再切换正式监听；记录部署前后哈希与审计链。
7. 部署后重启并做验证（startup/serve/拒绝场景）。

### C-4-3 回滚方案

- 保留旧版 `proxy_server.py`（SHA `4c73b0a0...`）及全目录备份与计划任务原配置；
- 如新版本启动/服务失败，停止新进程，恢复旧文件与旧 `store_rules.json`/计划任务，重启并确认端口；回滚本身不消除旧版风险，回滚后须重新进入受控维护；
- 回滚与切换全过程的旧/新哈希与操作者记录到变更单。

### C-4-4 部署风险

- 现场存在外部自动流程（`update_rules.py`、`restart_proxy.ps1`、`dl-v21*.ps1` 等）在 006 期间仍写入规则/APK；部署前必须先冻结这些流程，否则会与治理格式冲突并造成规则被外部覆盖。
- 现场历史服务 APK 与规则众多，迁移需按业务逐项建授权；不能把未授权 APK 直接放行。
- Windows ACL 宽泛；若不先收紧主机权限，攻击者/其他本机进程仍可改治理文件或删除审计（签名保护 APK 身份但本机可删审计/替换策略文件）。
- 006 仅完成隔离验证；部署需单独授权与维护窗口。

## C-5 原始证据

`logs/42_windows_006_isolated_validation.log`、`logs/43_windows_006_governance_tests.log`、`logs/44_windows_006_governance_005_regression.log`、`logs/45_windows_006_field_final_snapshot.log`、`evidence/windows006/*`。
