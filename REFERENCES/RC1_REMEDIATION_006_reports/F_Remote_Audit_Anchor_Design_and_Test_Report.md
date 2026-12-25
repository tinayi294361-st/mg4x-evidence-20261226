# F. 远程审计锚设计与测试报告（006）

**状态：设计与模拟接口测试 PASS（SIMULATED）；真实远程 WORM/受控日志服务 `NOT_CONFIGURED` / NOT_DEPLOYED**

## F-1 问题背景

005 的本地审计日志为哈希链 + `.head`，具备并发写锁、链校验与尾部/截断检测；但拥有本机写权限者可同时替换旧日志及对应旧 `.head`，使本地校验自洽，从而完整回放旧状态（`005` B 报告已指出）。006 目标是引入远程不可随意改写的审计锚，使本地整体回放、删除、插入、重排、旧版本回放和锚点缺失可被识别；远程不可用时必须停止发布，不得静默降级。

## F-2 设计与实现（`release-pipeline/injector/remote_audit_anchor.py`）

### F-2-1 配置校验 `load_remote_anchor_config`

- 必须是合法 JSON、`schema_version=1`；
- 必须 `enabled is True` 且 `status == "CONFIGURED"`，否则抛 `RemoteAnchorConfigError`（`remote audit anchor is <status>; refusing to fall back to local-only audit verification`）；
- `url` 必须为 `https://` 且有 host（拒绝 HTTP/空 host）；
- `namespace`、`token_env` 非空；
- 可配置 `timeout_sec`（默认 5s）、`ca_file`（可选自定义 CA）。

当前仓库配置 `release-pipeline/trust/remote_audit_anchor.json`：`enabled=false, status=NOT_CONFIGURED, url=""`；按设计加载即拒绝。

### F-2-2 远程锚客户端 `HttpWormAnchorClient`

- 仅使用 `urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile=...))`，禁止重定向（`_NoRedirect` 抛错）；
- Bearer token 从环境变量读取（缺失即 `RemoteAnchorUnavailable` fail-closed），不在配置文件中存明文 token；
- 协议：`GET /head?namespace=<ns>` 返回 `{head: {seq, record_sha256}|null}`；`POST /head` 提交 `{namespace, seq, record_sha256}`，要求响应 `accepted=true` 且返回 head 与提交一致；
- 校验 head 格式：整数 `seq >= 1`（排除 bool）、64 位十六进制 `record_sha256`、namespace 匹配；
- 网络超时/TLS/HTTP 非 200/201/无效 JSON 均抛错并 fail-closed；不重试降级。

### F-2-3 校验与发布函数

- `_local_head(audit_path)`：调用 `governance.AuditLog.verify_report()`，本地链无效直接抛 `AuditAnchorMismatch`；空日志返回 None。
- `verify_local_against_remote(audit_path, anchor, allow_empty_bootstrap=False)`：
  - 本地链无效 → 拒绝；
  - 本地空/未初始化：仅当远程也无 head 且显式 `allow_empty_bootstrap=True` 才允许 bootstrap，否则拒绝；
  - 远程无 head（锚点缺失）→ 拒绝；
  - 本地 head 与远程 head 的 `seq`、`record_sha256` 任一不一致 → 拒绝；
  - 远程异常 → `RemoteAnchorUnavailable`（不降级）。
- `publish_local_head(audit_path, anchor)`：要求本地链非空有效，发布当前 head；远程返回的 head 必须与本地一致，否则拒绝；`InMemoryWormAnchor` 进一步拒绝旧 seq 回滚与同 seq 不同哈希冲突；旧 head 回放被识别。
- 测试模拟实现 `InMemoryWormAnchor` 仅用于单测（`simulated=True`，无网络、无持久化），**不是远程服务**。

### F-2-4 注入器与 CLI 接入

- `Rules.__init__(..., remote_anchor=None, remote_anchor_config=None)` / env `PROXY_REMOTE_AUDIT_ANCHOR_CONFIG`：配置存在时构建 `HttpWormAnchorClient`（`NOT_CONFIGURED` 配置会抛错导致启动拒绝并写 `startup_refused`）；启动时 `verify_local_against_remote(..., allow_empty_bootstrap=True)` 并在写 `startup` 后 `publish_local_head`；
- `verify_for_serve` / `open_verified_for_serve` 每次先 `_anchor_verify()`（不允许空 bootstrap），失败写 `serve_refused` 并拒绝服务；成功写 `serve_verified`/`rule_change` 后 `_anchor_publish()`；
- CLI `verify --remote-anchor-config` 要求同时提供 `--audit`，远程锚校验失败即拒绝并记录 `verify_rejected`；`status --remote-anchor-config` 输出校验结果；配置加载/校验错误返回码 2；
- 审计记录/事件包含 `remote_anchor_enabled` / `remote_anchor_enforced` 字段。

## F-3 测试证据

| 测试/验证 | 结果 | 证据 |
|---|---|---|
| 旧 head 回放、锚点缺失、远程不可用、本地链无效、远程缺失 head 检测 | PASS（模拟） | `test_remote_anchor_detects_old_head_replay_missing_and_unavailable`；`test_remote_anchor_detects_tamper_delete_insert_reorder_and_rollback` |
| 删除、插入、改记录、重排、旧版本回放被本地链/远程锚识别 | PASS（模拟） | 同上；`test_governance_006.py` |
| 配置为 `NOT_CONFIGURED` / 非 HTTPS / 空 namespace/token 拒绝 | PASS | `test_remote_anchor_config_is_not_configured_and_https_only` |
| `Rules` 启动 bootstrap、serve 锚定、远程不可用/冲突时 fail-closed | PASS（模拟） | `test_rules_with_remote_anchor_bootstraps_serves_anchors_and_fails_closed` |
| CLI `verify` 记录 `verify_ok`/`verify_rejected` 并执行远程锚 | PASS（模拟） | `test_cli_verify_records_verify_ok_and_verify_rejected` |
| Windows 隔离实例 `NOT_CONFIGURED` 远程配置 fail-closed | PASS | `remote_anchor_not_configured_fails_closed`（`evidence/windows006/instance_006_validation_summary_006.json`） |
| VM 治理测试 14/14、Windows 14/14 | PASS | `logs/10_governance_006_tests.log`、`logs/43_windows_006_governance_tests.log` |
| 真实 WORM/受控日志服务部署与真实网络验证 | **NOT_CONFIGURED / NOT_TESTED** | `remote_audit_anchor.json` 为 disabled/NOT_CONFIGURED；无真实端点、无 token、无服务端 |

## F-4 局限与发布边界

1. 当前无真实 WORM 存储/受控日志服务与服务端实现；所有远程锚测试均为 `InMemoryWormAnchor` 模拟，不能表述为“远程审计已部署”。
2. `HttpWormAnchorClient` 仅验证 TLS 与 Bearer；真实服务端需额外实现 namespace 隔离、append-only/WORM 保留、认证、防重放/回滚拒绝（服务端也应拒绝旧 seq 与同 seq 冲突）、可用性 SLA；建议服务端返回独立签名/时间戳以增强不可否认性。
3. **运维漏配风险**：`Rules` 的 `remote_anchor_config` / `PROXY_REMOTE_AUDIT_ANCHOR_CONFIG` 仍为可选项；若生产部署不设置该环境/参数，`self.remote_anchor is None` 会退回仅本地链校验（虽仍校验本地链，但无法检测整套本地日志+head 回放）。生产启动包装必须强制要求远程锚配置，或者下一版改为生产模式缺失配置即拒绝。该风险已列入 J（006-P1-05/P2）。
4. 远程服务不可用时已确认会拒绝启动/serve/verify（fail-closed），不会静默降级。

## F-5 原始证据

`release-pipeline/injector/remote_audit_anchor.py`、`release-pipeline/trust/remote_audit_anchor.json`、`release-pipeline/tests/test_governance_006.py`、`logs/10_governance_006_tests.log`、`logs/43_windows_006_governance_tests.log`、`evidence/windows006/instance_006_validation_summary_006.json`。
