# J. P0/P1/P2/P3 问题清单与责任归因证据

- 生成时间：2026-12-26（UTC+8）
- 状态图例：仅使用 `PASS / FAIL / BLOCKED / NOT_TESTED / SIMULATED / UNKNOWN`；资源状态另标 `NOT_CONFIGURED / DESIGN_ONLY`（按用户指定术语）。
- 责任归因规则：Owner/进程名≠责任个人；无日志/审计证据一律 UNKNOWN；时间相邻仅 B 级；设计完成≠部署完成；隔离测试≠现场验证。

## 1. P0 问题（阻断发布/阻断准入；P0 未关闭）

| 编号 | 问题 | 关键证据 | 当前状态 | 责任归因 |
|---|---|---|---|---|
| P0-009-01 | 现场旧 `proxy_server.py` 仍在运行，serve 无发布授权验证、无审计主体、无每请求 SHA，任意命中规则的映射 APK 可被服务 | `55_proxy_server_snapshot.py`（`do_serve` 路径直接 open）；`51` 无 release/authorization/audit 关键字；当前 `4C73...89D3`；PID 43988；无 `release_manifest.json` | **FAIL** | 现场运行主体：计划任务 `MG4APKProxy`（Principal `29436`）启动 python PID 43988；代码/配置责任主体 UNKNOWN/未指定现场治理责任人 |
| P0-009-02 | 现场宽 Modify ACL：`FIELD` 下关键目录/文件（含 `pki\leaf.key.pem`、`apk`、`proxy_server.py`、`store_rules.json`）对 `YI\CodexSandboxUsers` 与未知 SID 赋予 `Modify,Synchronize`；`sshd_config` 对 `Authenticated Users` 赋 `Modify` | `04_acl_records.json`、`acl_permission_matrix_009.json`、`58_group_members_selected_009.json` | **FAIL**（ACL 风险开放）；未知 SID 身份 **UNKNOWN** | 对象 Owner `BUILTIN\Administrators`（不是实际写入者）；`CodexSandboxUsers` 是本地组（非 29436 成员）；未知 SID 责任主体 **UNKNOWN**；批准/遗留该 ACL 的管理责任人 **UNKNOWN** |
| P0-009-03 | 现场未授权修改/替换路径可直达投递：旧注入器下 `CodexSandboxUsers`/未知 SID 若可解析可改 `apk` 当前文件，下一次请求即被 serve（静态推导）；rules 改写需重启，29436 的 `schtasks` 重启已时间关联观测 | `acl_permission_matrix_009.json`；`55_proxy_server_snapshot.py`（`Rules` 启动加载一次、`do_serve` 每次打开文件）；`39` #9/`40_switch_409.ps1`/`32` PID/`33` LastRun | **FAIL**（未授权路径存在）；现场利用 **NOT_TESTED**（009 禁止） | ACL 与旧 proxy 设计共同导致；实际利用者 **UNKNOWN**；非管理员 RPC 控制能力 **NOT_TESTED/UNKNOWN** |
| P0-009-04 | SSH 入口暴露面大且持续活动：`sshd` 监听 `0.0.0.0:22`/`:::22`（全接口）；捕获窗口 411 次 Accepted（全部 `29436`/`100.101.178.3`/`Hv0w...`）；30 次失败/非法尝试同源；51 个 sshd 后代含自 12-23 起长期 cmd/powershell；00:54–00:56 快照后仍有 8 次 Accepted | `32_processes_sshd_proxy_009.json`；`35`/`60` OpenSSH 合并统计；`04`/`06_sshd_config.txt` | **FAIL**（治理/暴露）；登录来源/账户/指纹 **PASS（直接证据）**；自然人/自动化 **UNKNOWN** | 登录来源节点 `muse`（`100.101.178.3`），Tailscale 账户 `tinayi294361@gmail.com`（UserID `8244728323740408`）；Windows 账户 `29436`；自然人/自动化/管理责任人 **UNKNOWN** |
| P0-009-05 | 历史 RC2 完整下载已证实但无授权验证/无主体审计：2026-12-25 19:56:41 两次 serve 命中（1B Range 探测 + 59,257,992B 完整下载），RC2 为 QUARANTINED；安装/运行未证实 | `48_proxy_log_snapshot_0055.log` L2744–2768；`31_apk_hashes_009.json`；`proxy_serve_events_009.json` | **FAIL**（授权/审计控制缺失）；完整下载 **PASS**；安装/运行 **UNKNOWN**；执行主体 **UNKNOWN** | 旧 proxy（历史 PID UNKNOWN）serve；下载端 UA `okhttp/3.14.9`/`OkDownload/1.0.7` 非身份；发起者/安装者/运行者 **UNKNOWN**；无授权责任人（机制缺失） |
| P0-009-06 | 现场变更仍持续且无法完整归因：快照后 00:54–00:56 SSH 8 次 Accepted；00:45–00:51 两次完整下载 v409；v406/v408/v409 有 29436 上下文命令正文，v407 命令正文缺失；每次改写的 OS 进程/自然人 UNKNOWN | `39_winps_field_commands_009.json` #3/#5-#9；`38`；`56`；`60`；`60_openssh_delta`；`45_handle_query_attempt.txt` | **FAIL**（持续变更/审计缺失）；命令文本 **PASS**；SSH 因果 **B（仅关联）**；v407 写入者 **UNKNOWN** | Windows 账户 `29436`（命令日志上下文）；SSH 会话来源 muse；具体自然人/自动化 **UNKNOWN**；v407 写入者 **UNKNOWN** |
| P0-009-07 | 外部独立审查未获真实签署：009 已准备 DSH/第三方审查包与签署模板，但无真实审查机构/审查人/日期/意见/签名 | `evidence/independent_review/SIGNATURE_TEMPLATE_009.md` 空白；`09_Independent_Review..._009.md` | **BLOCKED / NOT_SIGNED** | 真实审查人/机构未指定 **UNKNOWN**；禁止伪造签署 |
| P0-009-08 | Windows 现场无 OS 级写入者审计：无 Security 4663/4624 对象访问事件，Task Scheduler Operational 未启用，Classic PowerShell 无 PID/Session ID，无 `handle.exe`/文件句柄归因；`administrators_authorized_keys` 内容/ACL 读取被拒 | `45_handle_query_attempt.txt`；`52_icacls_admin_authorized_keys.txt`；task operational RecordCount 0；`07_authorized_keys_public.json` | **FAIL**（审计缺口）；该公钥内容/ACL **BLOCKED**；文件句柄 **UNKNOWN** | 审计配置责任主体 UNKNOWN/未指定；`administrators_authorized_keys` 内容责任主体 **UNKNOWN** |

## 2. P1 问题（高风险/准入必需，P1 未关闭）

| 编号 | 问题 | 关键证据 | 当前状态 | 责任归因 |
|---|---|---|---|---|
| P1-009-01 | 活跃 TLS 叶子私钥明文 + 8 个 CA 私钥 + 2 个秘密 JSON 位于宽 Modify ACL 目录；未做处置/轮换 | `secret_asset_inventory_009.json`；`04_acl_records.json`；`46` | **FAIL**（暴露风险开放）；清单 **PASS**；私钥内容核验/轮换 **NOT_TESTED/BLOCKED**（009 禁止） | 密钥资产责任人/CA 密钥所属主体 **UNKNOWN**；现场对象 Owner Administrators（非写入者）；未指定治理责任人 |
| P1-009-02 | 密钥资产用途/生命周期/备份管理未建立：`certs\keys` 8 私钥+`_secrets.json`+`_recovery.json` 用途/消费者/责任主体 UNKNOWN；备份搜索仅非递归 4 个目录且无命中，全盘/注册表/云/其他主机未测 | `46`/`47`；`secret_asset_inventory_009.json`；`05_Key..._008` 旧证据 | **UNKNOWN**（用途/备份）；全盘核查 **NOT_TESTED**；47 局部搜索 **PASS（无命中）** | 密钥管理员/资产责任人 **UNKNOWN** |
| P1-009-03 | SSH 配置宽 ACL 与弱配置：`sshd_config` 对 Authenticated Users Modify（Users ReadAndExecute），未显式关闭 PasswordAuthentication；18 次 Failed password 对 29436 说明可达；管理员 authorized_keys 内容/ACL BLOCKED；是否存在共享公钥 UNKNOWN | `04_acl_records.json`；`06_sshd_config.txt`；`openssh_combined_summary_009.json`；`52` | **FAIL**（配置风险）；共享公钥 **UNKNOWN**；有效凭据内容 **BLOCKED** | SSH 配置管理责任主体 **UNKNOWN**；muse 来源账户 `tinayi294361@gmail.com`；自然人 UNKNOWN |
| P1-009-04 | 运行时 trust policy 接受 DEV 策略（配置绕过面）：`Rules.__init__` 丢弃 `validate_anchor` 分类结果；production NOT_CONFIGURED 被拒，但 DEV 策略 `production_configured=false` 仍被运行时接受；若生产误指 DEV policy，DEV 测试钥匙可进入 | `evidence/probes/runtime_policy_probe_009.json`：`runtime_accepts_dev_policy.accepted=true`；`proxy_server.py` Rules | **FAIL**（P1 残余，未修复） | 工程代码（005–007 运行时设计）；审核/修复责任人 UNKNOWN/未授权修复 |
| P1-009-05 | 发布授权未绑定 rules/patch：`validate_rules_authorized` 仅结构校验 patch；探针篡改 patch 后仍 ACCEPTED（candidate/authorization/apk_sha 未变）；有现场写权限者可能改 patch/rules 并重启绕过审计（不能直接换 APK 文件，serve 仍受 manifest 路径/每次 SHA 约束） | `runtime_policy_probe_009.json`：`unsigned_patch_rule_change_accepted.accepted=true`；`governance.py` | **FAIL**（P1 治理残余，未修复） | 工程代码（授权 payload 设计）；现场写权限主体见 P0-009-02 |
| P1-009-06 | 生产 HSM/KMS 未配置：无责任主体/管理/创建/签名/导出限制/审计/撤销/备份恢复；`production_trust_policy.json NOT_CONFIGURED`；无真实签名权限 | `production_trust_policy.json`；`08_HSM..._009.md` §2 | **NOT_CONFIGURED / BLOCKED** | 生产密钥管理责任主体 **NOT_CONFIGURED/UNKNOWN** |
| P1-009-07 | 远程 WORM 未配置：`remote_audit_anchor.json enabled=false/NOT_CONFIGURED`；无真实写/读/管理权限、保留期、删除保护、可用性；仅 InMemory 模拟回放检测 PASS | `remote_audit_anchor.json`；`validation_report_009.json` check 09；`08..._009.md` §3 | **NOT_CONFIGURED / DESIGN_ONLY**；模拟回放 **SIMULATED PASS** | 远程审计服务所有者 **NOT_CONFIGURED/UNKNOWN** |
| P1-009-08 | 现场 `proxy_server.py` 仍旧版、无 manifest、发布治理标记 0；治理版注入器未部署（本阶段禁止） | `00`/`05`；现场快照；`30_second_pass_state.json` | **FAIL** | 现场运行/治理责任人未指定 **UNKNOWN** |
| P1-009-09 | `administrators_authorized_keys` 不可读导致 SSH 有效凭据与共享公钥判定 BLOCKED；当前快照非提升 token；无法验证实际授权文件内容与 ACL | `52_icacls_admin_authorized_keys.txt`；`05_programdata_ssh_listing.json`；`07_authorized_keys_public.json` | **BLOCKED / UNKNOWN** | 现场管理员/SSH 责任人 **UNKNOWN**；需后续授权专门只读采集 |

## 3. P2 问题（工程/运营治理残余）

| 编号 | 问题 | 关键证据 | 当前状态 | 责任归因 |
|---|---|---|---|---|
| P2-009-01 | `apply_rule_switch` 远端锚发布失败时非原子：先写新 rules + 追加本地 audit，`publish_local_head` 失败抛 GovernanceError 但不回滚；探针 rules SHA `52e88c...`→`8dc558...`、audit 1→2；重启会因锚校验拒绝但磁盘 rules 已变 | `runtime_policy_probe_009.json` `remote_anchor_publish_failure_leaves_new_rules`；`governance.py` | **FAIL**（P2 一致性残余，未修复） | 工程代码（rule switch 原子性） |
| P2-009-02 | 文档/策略口径不一致：`governance.SERVABLE_STATES=("APPROVED","CANDIDATE")` 且 manifest `servable_states` 含 CANDIDATE，但 README/manifest notes 多处写 APPROVED-only；`trust/README.md` 仍称无 policy 路径回退 005 legacy，与 007 `governance.py` 强制 policy 不一致 | `governance.py:43`；`manifest/release_manifest.json:5/67`；`README.md`；`trust/README.md:25-26`；`governance.py:260/577` | **FAIL**（文档/配置口径不一致） | 工程文档/政策维护者（未指定个人） |
| P2-009-03 | REAL_MODEL 响应端证据强度弱：`OpenAiCompatClient` 服务器缺 response id 时 `respId=requestId`（本地回退）；`OpenAiCompatTransport` 仅判 `requestId`/`responseRequestId` 非空；不是伪造 REAL_MODEL，但降低独立响应端证明力 | `OpenAiCompatClient.java:214`；`OpenAiCompatTransport.java:71-76` | **FAIL**（P2 证据强度） | 工程代码（Gateway 证据链） |
| P2-009-04 | 旧注入器 `proxy.log` 不记录客户端 IP、PID、授权主体、每请求 SHA；历史 RC2 下载端/历史 proxy PID 因此不可归因 | `48_proxy_log_snapshot_0055.log`；`55_proxy_server_snapshot.py` | **FAIL**（日志证据缺口） | 旧注入器设计/运行责任主体未指定 |
| P2-009-05 | 现场密码认证未显式关闭，18 次 Failed password 来自 muse；安全基线不符合最小暴露 | `06_sshd_config.txt`；`openssh_combined_summary_009.json` | **FAIL**（P2/P1 配置） | SSH 配置管理责任人 UNKNOWN |
| P2-009-06 | 现场 `MG4APKProxy` LastTaskResult 267009（运行中）与一次性未来触发器 2027-12-25；任务 Principal 29436/LT3/RunLevel 0；任务文件 ACL 与观测 schtasks 控制方式不一致，机制 UNKNOWN | `33_task_info.json`；`04_acl_records.json`；`40_switch_409.ps1` | **UNKNOWN**（机制）；配置状态 **PASS（读取）** | 任务创建/维护责任人 UNKNOWN |
| P2-009-07 | `FIELD` 目录含 `restart_proxy.ps1`/`start_proxy_task.ps1`/`update_rules.py` 等无授权改写/重启脚本，均继承宽 Modify ACL；具体执行主体与是否被使用未确认 | `04_acl_records.json`；`05` 文件列表 | **FAIL**（无授权脚本存在）；实际执行 **UNKNOWN/ NOT_TESTED** | 脚本作者/维护者 UNKNOWN；ACL 授权者 UNKNOWN |

## 4. P3 问题（低风险/证据补全）

| 编号 | 问题 | 证据/状态 | 建议 |
|---|---|---|---|
| P3-009-01 | OpenSSH 采集间隙：00:47:54.576–00:54:30.939 未获取事件；期间是否有登录/操作 UNKNOWN | `35`/`60` 合并窗口 | 后续只读采集使用连续游标/重叠窗口，说明事件日志轮转/清空边界 |
| P3-009-02 | 009 Windows 采集为非提升 token，多处对象（管理员 authorized_keys、部分进程 owner/命令行、handle/任务缓存）读取受限或显示为空 | `52`、`32`、`45` | 后续需明确授权的只读提升采集或管理员协助，不能静默绕过 |
| P3-009-03 | 历史 `proxy.log` 起点 2026-12-21 21:02:30 之前无日志；009 未做历史卷/内存取证 | `48` 首行 | 若需完整历史投递责任链，后续在授权下保全磁盘/日志备份/卷影 |
| P3-009-04 | 009 未重跑 JVM 223 测试/未重跑 CI test pipeline；仅保留 006 历史结果与 43 Python tests PASS | `logs/04`；006 历史 `voice-core-summary.json` | 后续如修改治理代码，需在独立分支补对应测试并重跑相关套件（不得合并/发布） |
| P3-009-05 | `certs\` 其余 41 项元数据中 `sign_leaf.py`/`recover_keys.py`/`e2e_patch_test.py`/`chains.zip` 未读内容，不能判断是否含额外秘密引用 | `46_secret_assets_metadata.json` | 后续在授权下做代码/脚本引用审计（不读私钥） |

## 5. P0/P1 验收问题逐项回答

| 验收问题（008/009 门槛） | 009 回答 | 状态 |
|---|---|---|
| 现场持续变更的真正来源是否确定？ | 来源输入已定位到 Tailscale peer `muse` 的 SSH 会话（411 次同账户/同公钥/同 IP）与账户 29436 上下文命令；v406/v408/v409 命令正文直接证据；v407 写入者、muse 背后自然人/自动化、每次改写的 OS 进程因果 **UNKNOWN**；时间关联 B 不写成因果 | **FAIL（完整归因）** / PASS（来源/账户/公钥）/ UNKNOWN（自然人、v407） |
| 历史 RC2 投递链是否可以追溯？ | 完整下载（59,257,992B + 1B 探测）直接证实；APK 大小/SHA 对应 QUARANTINED RC2；当时无授权验证、无主体审计；发起者/历史 PID/安装/运行 **UNKNOWN**；不能追溯执行主体 | **PASS（下载/事件）** / **FAIL（授权/审计）** / UNKNOWN（安装/运行/主体） |
| 现场旧注入器是否仍存在未授权投递风险？ | 是：旧 proxy 无授权校验/无每请求 SHA；`CodexSandboxUsers`/未知 SID Modify 可影响 APK/rules；现场无 manifest；当前仍运行 PID 43988；风险未整改 | **FAIL（风险开放）** |
| 外部审查是否获得真实签署？ | 否；材料/模板已准备，无真实审查人签署 | **BLOCKED / NOT_SIGNED** |
| 明文密钥资产是否完成清单和权限审计？ | 是；12 项资产（9 私钥 + 2 JSON + 1 链）元数据/ACL/引用完成；内容零读取/零哈希；用途/备份部分 UNKNOWN/NOT_TESTED | **PASS（清单/审计）** / FAIL（风险未处置） |
| 宽 ACL 和无授权脚本是否找到责任主体？ | ACL 授权/遗留责任主体未找到；`CodexSandboxUsers` 组/成员与未知 SID 已识别，未知 SID 身份 UNKNOWN；脚本作者/维护者/执行者 UNKNOWN；29436 的 v406/v408/v409 命令与 switch409 时间关联已识别 | **FAIL（责任主体）** / **UNKNOWN** |
| HSM/KMS 是否具备实际接入条件？ | 无真实服务/凭证/权限/审计/撤销/备份；`NOT_CONFIGURED` | **NOT_CONFIGURED / BLOCKED** |
| 远程 WORM 是否具备实际接入条件？ | 无真实服务；`enabled=false/NOT_CONFIGURED`；仅 InMemory 模拟 | **NOT_CONFIGURED / BLOCKED** |
| CI 是否具有完整的生产发布阻断方案？ | 代码/test 模式方案存在（build→pre-align→realign→sign→verify→post-sign 16KB→SHA→Ed25519→阻断）；production 缺 HSM/KMS 返回 3 不回退测试证书；但真实生产签名/WORM/信任根 NOT_CONFIGURED，探针 P1/P2 残余未修 | **PASS（阻断逻辑/代码）** / **NOT_CONFIGURED（生产资源）** |

## 6. 责任归因证据总表（直接证据 vs 时间关联 vs UNKNOWN）

| 事项 | 直接证据（A） | 时间关联（B） | UNKNOWN |
|---|---|---|---|
| SSH 登录来源/账户/公钥 | OpenSSH 411 次 Accepted：`29436` / `100.101.178.3` / `Hv0w...` | — | 自然人、客户端程序、会话级命令来源 |
| SSH 凭据控制 | 用户 `authorized_keys` 单键 ED25519 `Hv0w...`；`.ssh` ACL 仅 SYSTEM/Admins/29436 | 管理员 `administrators_authorized_keys` 同 93B、早 17ms 创建；**内容不可读** | 管理员文件内容/指纹/ACL；私钥持有人；是否共享公钥 |
| muse 节点控制 | Tailscale `muse` 与 `yi` 同 UserID `8244728323740408`（`tinayi294361@gmail.com`）；created 01:34:46.856 | 节点创建晚于 authorized_keys 2m51s | 账户背后自然人/自动化；管理后台审计；是否共享设备 |
| v406 规则改写 | Classic PowerShell 命令正文（00:17:34.723–34.852，Copy-Item+Replace+Set-Content）+ 备份创建 00:17:34.829 | SSH Accepted 00:17:33.488 | 具体会话/自然人；完整父进程 |
| v407 切换 | 备份创建 00:26:25.230；00:26:52 proxy.log 加载 v407；00:27:00.435 读取 proxy.log | SSH Accepted 00:26:51.035；rules mtime 00:26:31.480 | **v407 改写命令正文/写入者/具体进程** |
| v408 规则改写 | PowerShell 命令正文（00:33:08.135–08.258）+ rules mtime 00:33:08.840 + 00:33:15 加载 | SSH Accepted 00:33:05.282/06.832 | 具体会话/自然人 |
| v409 下载/切换 | curl 命令正文（00:41:06/34）+ APK mtime 00:43:47.364 + switch409.ps1 内容/执行 + schtasks + PID 43988 + 00:44:11 加载 | SSH Accepted 00:43:53/00:44:00/00:44:07 | 具体会话/自然人；下载源 `muse.ai` 的账号归属/内容发布者 |
| RC2 历史下载 | proxy.log L2746/L2753/L2757/L2768；文件 SHA/size 与 QUARANTINED 候选包一致 | 19:55:36–19:56:20 5 次 SSH Accepted | 发起端 IP/设备、历史 PID、下载/安装/运行主体、APK 放入者 |
| 当前服务身份 | PID 43988 owner 29436、PPID 1556 Schedule、命令行 proxy_server.py、LastRun 00:44:10 | 29436 switch409.ps1 与重启同秒级 | 任务控制提升/委派机制；非管理员 RPC 能力 |

## 7. 结论

- **P0 全部未关闭**：现场旧注入器无授权/审计、宽 ACL+未知 SID、SSH 全接口/高频/持续活动、RC2 完整下载且执行主体 UNKNOWN、外部审查未签署、OS 审计缺失。
- **P1 全部未关闭或 BLOCKED/NOT_CONFIGURED**：密钥暴露、备份/用途、SSH 配置/管理员公钥不可读、代码运行时 DEV policy 缺口、rules/patch 未签名绑定、HSM/KMS/WORM 未配置、现场旧版未治理。
- 009 的新增结论把“SSH 入口、账户、公钥、节点、命令链”推进到直接证据层，但**没有把 UNKNOWN 改写成 PASS**；跨 A–K 与 8 类评级保持一致。