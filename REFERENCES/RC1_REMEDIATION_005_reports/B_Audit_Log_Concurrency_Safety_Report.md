# B. 审计日志并发安全报告（MG4X-RC1-REMEDIATION-005）

- **状态：并发与哈希链实现完成；VM 与 Windows 测试通过；存在需生产前加强的本地 anchor 局限。**
- 对应提交：`feature/rc1-remediation-005` @ `d2d496c62e7e53bcc60aa769e40d3b454fa8e366`

## B-1. 问题与设计

004 遗留 H2：并发追加审计时可能出现重复 `seq`/`event_id`、链断裂；审计文件可被删行/改行/重排/拼接；本地 `APPROVED` 清单可被自改。005 在 `release-pipeline/injector/governance.py` 重写 `AuditLog`，通过“跨线程锁 + 跨进程文件锁 + 全局链校验 + 头锚点”保证单写者和可检测性。

### B-1-1. 锁模型

- 进程内：按审计路径维护 `threading.RLock`（`_THREAD_LOCKS` + `_THREAD_LOCKS_GUARD`），同一路径线程串行。
- 进程间：`_exclusive_file_lock(lock_path)` 打开专用 `<audit>.lock`（`O_CREAT|O_RDWR`，chmod 0600），POSIX 使用 `fcntl.flock(LOCK_EX)`，Windows 使用 `msvcrt.locking(..., LK_LOCK, 1)` 对 1 字节锁文件加独占锁；两种方案都在 `finally` 解锁/关闭。
- 所有 `append`、`read_all`、`verify_report`、`assert_valid` 在锁内执行，避免读写并发观察到半写记录。

### B-1-2. 记录格式与哈希链

- 每条记录字段：`seq`（从 1 连续递增）、`event_id`（UUID4）、`timestamp_utc`（UTC ISO-8601）、`event`、`actor`、`pid`、`reason`、`prev_record_sha256`（首条为 `""`，`_GENESIS_PREV = ""`）、`record_sha256`，以及事件自定义字段（如 `candidate_id`、`rules_sha256`、`apk_sha256`、`backup_path`、`authorization_id` 等）。
- 哈希计算：`record_sha256 = SHA-256(canonical_json(record_without_record_sha256))`，`sort_keys=True, separators=(",", ":"), ensure_ascii=False`；调用方传入字段不得覆盖 `seq/event_id/timestamp_utc/prev_record_sha256/record_sha256`（`_reserved` 过滤/拒绝）。
- `append()`：锁内先 `_inspect_audit_file` 验证现有链；取最后 `seq+1` 与最后 `record_sha256`（首条用 `""`）；以 `O_WRONLY|O_APPEND|O_CREAT` 写入单行 JSON + `\n`，`os.fsync`；随后原子写 `<audit>.head`（临时文件 + fsync + `os.replace`），head 内容含 `seq`、`record_sha256`、`updated_at`。任何一步失败抛出 `AuditIntegrityError`，不会返回成功记录。
- `verify_report()`：检查 JSON 可解析、UTF-8、必填字段、`seq` 连续（从 1）、`event_id` 唯一且非空、`prev_record_sha256` 指向前一条摘要、记录自身摘要匹配、末行带换行（不完整尾部视为损坏）、`.head` 存在且 `seq`/`record_sha256` 与最后一条一致；发现缺失/修改/重排/重复/追加旧记录/不完整尾部/head 不匹配均返回 `valid=false` 并给出错误列表。
- `assert_valid()`：失败抛出 `GovernanceError`/`AuditIntegrityError`，调用方默认拒绝服务。
- 失败关闭集成：`Rules` 启动时先校验审计链、授权与规则，写 `startup` 事件；`open_verified_for_serve` 每次服务前 `assert_valid` + 验签/哈希校验，失败写 `serve_refused` 并返回 HTTP 503；`proxy_server.main()` 捕获 `GovernanceError` 退出码 2。

### B-1-3. 规则切换与并发/审计

`apply_rule_switch()` 在治理 CLI 中执行：先验证审计链、规则授权与 authorization_id；备份旧 `store_rules.json` 到 `.bak-governed-<timestamp>-<pid>`；临时文件 fsync + `os.replace` 切换；追加 `rule_change` 事件，字段含：
`old_rules_sha256`、`new_rules_sha256`、`old_candidate_id`、`new_candidate_id`、`actor`、`backup_path`、`authorization_id`、`authorization_sha256`、`requires_process_restart=true`；审计追加失败则恢复旧规则并抛错；运行中 `Rules` 不自动热加载，需重启后生效。

## B-2. 测试质量与结果

VM 与 Windows 均运行 `release-pipeline/tests/test_governance.py` 22 项（`logs/10_governance_tests_final.log`、`logs/52_windows_governance_tests_pass.log`）。并发/链完整性相关测试：

| 测试 | 覆盖内容 |
|---|---|
| `test_single_process_consecutive_and_unique_ids` | 20 条连续写入：seq 1..20、20 个唯一 event_id、链有效 |
| `test_multithread_concurrent_append` | 12 线程 × 20 条 = 240 条并发追加；无异常、seq 1..240、240 个唯一 event_id、链有效 |
| `test_multiprocess_concurrent_append` | 4 个独立子进程 × 25 条 = 100 条并发追加（共享文件锁）；全部 rc=0、seq 1..100、唯一 ID、链有效 |
| `test_chain_detects_delete_modify_reorder_and_insert` | 删中间行、修改历史字段、重排、插入重复记录 → `verify_chain()` 均 false |
| `test_replay_old_log_and_partial_write_detected` | 旧日志替换当前日志（当前 head 更新）被检测；包含旧 head 的完整旧快照会本地自洽（见残余风险）；向旧日志追加重复 seq/event_id 拒绝；无换行不完整尾部拒绝 |
| `test_abnormal_process_exit_and_partial_write_detected` | 子进程写半条记录后 `os._exit(1)`：检测无效 JSON/不完整尾部，父进程拒绝继续 append |
| `test_head_anchor_mismatch_and_missing_anchor_detected` | 删除 `.head`：verify false 且 append 抛错 |
| `test_corrupt_audit_stops_serving` | 审计尾部追加垃圾字节后 `verify_for_serve` 与 `open_verified_for_serve` 均抛 `GovernanceError` |
| `test_cli_verify_and_status_reject_bad_chain` | CLI verify 正常返回 0；公钥不存在返回非零；状态/verify 检查链 |
| `test_startup_audit_serve_verify_and_tamper` | 启动写 `startup`、服务写记录、篡改审计后拒绝 |
| `test_rule_switch_requires_signed_auth_backup_and_audit` | 错误 authorization_id/缺失公钥拒绝；成功切换写 `rule_change`、备份存在、旧运行实例仍服务旧候选、重启后切新候选 |
| `test_open_fd_is_fixed_during_serve` | POSIX 下 open fd 期间替换路径不会改变已打开 fd；Windows 仅验证已打开 fd 内容与无密钥残留（见残余说明） |

## B-3. 审查结论与残余风险

**结论**：在单机同一文件系统、遵守“所有写者均经 `AuditLog.append`”的前提下，线程并发与进程并发不会产生重复 seq/event_id，追加后 fsync + `.head` 原子替换；缺行、改行、乱序、重复、残缺尾部、head 不匹配可检测且默认拒绝服务。测试不是空测：多线程/多进程测试实际创建并发写者并断言完整序列、唯一 ID 和链有效性。

**残余问题**：
1. **P1（生产前加强）**：本地 `.head` 是单机信念锚。如果攻击者同时把旧日志和旧 `.head` 作完整一致回放，本地 `verify_chain()` 会返回 `true`（测试中已明确记录该限制）；防御需要将每日/每事件链头推送到远程不可变/WORM 存储或带外审计服务，或在注入器重启时从独立介质读取锚点。当前仅本机，不能声称可抵抗有本机写权限的攻击者完整回滚。
2. **P2**：锁文件与审计/头文件权限依赖创建时 `os.open(..., 0o600)` 与目录权限；Windows 上权限语义不同，部署时需确认目录 ACL 限制，防止其他本地用户读写。
3. **P3（测试平台差异）**：`test_open_fd_is_fixed_during_serve` 在 Windows 上无法执行 `os.unlink` 替换断言（Windows 打开句柄阻止替换语句本身抛出 `WinError 32`），因此该断言仅 POSIX 执行；Windows 由 OS 文件共享语义阻止路径替换，但非应用层显式验证。VM 最终日志仍为 22/22 全过。
4. **P2**：本地审计只证明“记录没有被本机文件级篡改（在锚点未被同步回滚的前提下）”，不提供远程不可否认性；生产需与签名服务/制品库审计关联。
5. 审计失败时 `serve_refused` 事件本身也可能因链损坏无法写入（只记录日志/返回 503）；这是 fail-closed 预期行为，需运维日志系统补足告警。

## B-4. 证据

- 代码：`release-pipeline/injector/governance.py`（`AuditLog`、`apply_rule_switch`、`validate_rules_authorized`）
- 测试：`release-pipeline/tests/test_governance.py`（22 项）
- 日志：`logs/10_governance_tests_final.log`、`logs/10_governance_tests_initial.log`、`logs/52_windows_governance_tests_pass.log`、`logs/53_windows_governance_tests_first_attempt.log`、`logs/57_windows_validation_audit.jsonl`
- diff：`patches/005_remediation_full.patch`