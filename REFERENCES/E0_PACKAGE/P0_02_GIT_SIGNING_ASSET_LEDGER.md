# P0-02 历史 Git 对象及签名资产证据台账（E0-04 交接件）

- 文档编号：`MG4X-E0-04-P0-02`
- 日期：2026-12-26（UTC+8）
- 执行角色：豆包（只读 Git 元数据与路径证据整理）
- 独立审查角色：DSH（尚未收到交付物；本文件不是独立审查结论）
- 证据等级：`STATIC_READ_ONLY_GIT_METADATA`（仅 `rev-parse`、`show-ref`、`for-each-ref`、`ls-tree`、`cat-file -t/-s`、`log --raw` 路径元数据；**未读取、未打印、未复制任何 blob 内容**）
- 权威明细表：`P0_02_GIT_SIGNING_ASSET_LEDGER.csv`（19 行）
- 机器快照：`E0_EVIDENCE_SNAPSHOT.json`

## 1. 结论（按要求的结论分类）

| 结论项 | 判定 | 证据等级 | 说明 |
|---|---|---|---|
| P0-02 门禁 | **FAIL / OPEN** | `STATIC_READ_ONLY_GIT_METADATA` | 本地 legacy commit `91dbd411...` 及 `signing/appbridge-release.p12` blob `3507a4f7...`（2702 字节）仍存在于对象库并由 legacy ref 保持可达；差异来源未查明，远端证据缺失。 |
| 远端 commit/blob 核验 | **BLOCKED** | `NONE` | 仓库 `remote` 配置数为 0；`fafbad82`、`40b2ddd` 在本地对象库中不存在（`Not a valid object name`）；需所有者提供只读远端证据，不能靠猜测补全。 |
| 本地/远端差异来源 | **UNKNOWN** | `UNKNOWN` | 无远端证据，不能判断差异由何操作产生；标记 `UNKNOWN_NOT_VERIFIABLE_IN_THIS_ENVIRONMENT`。 |
| 该 p12 是否为真实签名密钥/已泄露/已被使用 | **UNKNOWN** | `NO_CONTENT_ACCESS` | 未读取内容、未验证 PKI 属性、未查发布签名记录；既不能判定无害，也不能判定已泄露；在获得授权审查前按潜在风险处理。 |
| 密钥轮换/吊销/历史清理 | **BLOCKED** | `GOVERNANCE` | 需密钥所有者、安全审查与用户明确授权；E0 未执行也未建议擅自清理。 |
| 未覆盖差异/历史证据 | **PASS（限 E0 行为）** | `GIT_METADATA_READ_ONLY` | E0 未覆盖文件、未重写历史、未清理对象；只新增 `next/E0/` 文档。 |
| 正式仓库工作树完整性 | **FAIL（外部并发异常）** | `GIT_METADATA_READ_ONLY` | E0 观测窗口内出现非本 E0 执行的 checkout/cherry-pick/commit、未跟踪目录与修改；`refs/heads/main` 仍为 `e5c46de...`，但工作树不干净。详见第 5 节。 |
| DSH 独立复核 | **BLOCKED** | `WAITING_FOR_DSH_DELIVERABLES` | DSH 七份交付物未到；本台账是豆包证据制备，不预判 DSH 结论。 |

> **一句话：** 当前 main 树虽然不含 `.p12/.pfx/.jks/.keystore` 扩展名文件，但历史对象并未消失：本地 legacy ref 仍能解析到含 `signing/appbridge-release.p12` 的提交与 blob；远端对应物和差异来源不可核验。**P0-02 继续 OPEN，PR #3 禁止合并，禁止任何覆盖/清理消差操作。**

## 2. 证据链（已核验事实）

| 编号 | 项目 | 核验值 | 结论 | 证据等级 |
|---|---|---|---|---|
| P0-02-01 | 正式仓库 `refs/heads/main` | `e5c46de77e8b5d121790d1b9c49f9a15d457348b`（E0 初始读取 01:27–01:29 与 01:40:54 两次观测一致） | PASS（基线 ref 可读） | `GIT_METADATA_READ_ONLY` |
| P0-02-02 | 当前 main HEAD 树签名扩展名计数 | `.p12/.pfx/.jks/.keystore` = **0** | PASS（仅当前树静态） | `STATIC_READ_ONLY` |
| P0-02-03 | 本地 legacy commit | `91dbd41118e54dc0c3fb706395622184e315c915`，type=commit，size=962；parent=`c837813dafdd2cd595e4a9550c92cfdc18048ab8`；`author_date=2026-12-25T21:51:37+08:00`；subject=`feat(phase1): fix Crash Sentinel build, add System Guard / Recovery Center / App Manager` | FAIL（历史风险对象仍可达） | `STATIC_READ_ONLY` |
| P0-02-04 | 包含该 commit 的 refs | 仅 `refs/legacy-mg4x-appbridge-crashsentinel/feature/mg4x-crash-sentinel-v1`；无任何 `refs/heads/*` 包含它 | FAIL（legacy ref 保持可达） | `STATIC_READ_ONLY` |
| P0-02-05 | p12 blob 元数据 | 路径 `signing/appbridge-release.p12`；blob `3507a4f72f5decbc835d0aef20e1619e3dc83149`；size=**2702**；mode=100644（内容未读） | FAIL（对象存在且被 legacy 提交树引用） | `STATIC_READ_ONLY` |
| P0-02-06 | 路径历史 | `git log --all -- signing/appbridge-release.p12` 只返回 `91dbd411...`；`--raw` 显示该提交为 `A`（add）并以该 blob 加入；无可达删除/清理记录 | FAIL（删除 main 树不等同清除历史） | `STATIC_READ_ONLY` |
| P0-02-07 | `git remote` | 0 个 remote | BLOCKED（无法远端核验） | `STATIC_READ_ONLY` |
| P0-02-08 | 历史审计记录的远端 PR #3 HEAD `fafbad82` | 本地 `git cat-file -t fafbad82` → `Not a valid object name` | BLOCKED | `STATIC_READ_ONLY` |
| P0-02-09 | 历史审计记录的远端 p12 blob `40b2ddd` | 本地 `git cat-file -t 40b2ddd` → `Not a valid object name` | BLOCKED | `STATIC_READ_ONLY` |
| P0-02-10 | 本地/远端差异来源 | 无对象、无 remote、无日志可判定 → `UNKNOWN_NOT_VERIFIABLE_IN_THIS_ENVIRONMENT` | UNKNOWN | `STATIC_READ_ONLY` |
| P0-02-11 | 密钥真实性/用途/外泄状态 | 仅元数据：2702 字节 blob；内容与 PKI 属性未读 → UNKNOWN | UNKNOWN | `NO_CONTENT_ACCESS` |
| P0-02-12 | 轮换/吊销/历史清理决定 | 未实施；需所有者与安全批准 | BLOCKED | `GOVERNANCE` |
| P0-02-13 | E0 是否覆盖/消差 | 未覆盖、未重写、未清理；证据原样保留 | PASS | `GIT_METADATA_READ_ONLY` |

**链式摘要：** `legacy ref` → commit `91dbd411...` → `signing/appbridge-release.p12` → blob `3507a4f7...`（2702 bytes）；`main` 当前树 0 个 p12 扩展名；远端 `fafbad82`/`40b2ddd` 本地缺失；差异来源 `UNKNOWN`。

## 3. 同仓库其他敏感命名资产（仅元数据，未读内容）

通过 `git rev-list --objects --all` 路径名扫描发现以下位于当前 main 树 legacy APK-Injector 的 `certs/keys` 目录的敏感命名文件。**它们不是本次 P0-02 的核心 p12 blob，内容一律未读取，无法确认是否为密钥/口令/恢复数据；按 `UNKNOWN` 记录，需所有者与 DSH 分类处置：**

| 台账 ID | 路径 | Blob SHA-1 | 大小 | 结论 | 备注 |
|---|---|---|---|---|---|
| P0-02-14 | `legacy/MG4X-APK-Injector/working-tree/android/certs/keys/_secrets.json` | `b0e7d3fefdf38144e2ef8bd5280ca139c74102a4` | 1274 | UNKNOWN | 当前 main 树中存在；内容未读；性质/归属未知 |
| P0-02-15 | `legacy/MG4X-APK-Injector/working-tree/win/certs/keys/_secrets.json` | `1acc5ed5c6e728631621512c67804d9c94b2b272` | 1307 | UNKNOWN | 同上 |
| P0-02-16 | `legacy/MG4X-APK-Injector/working-tree/android/certs/keys/_recovery.json` | `5f27411fbebf66af14f3c90262dbea41da85cdb5` | 5539 | UNKNOWN | 文件名含 recovery/key 路径；未读内容；不可直接定性为凭据 |
| P0-02-17 | `legacy/MG4X-APK-Injector/working-tree/win/certs/keys/_recovery.json` | `033b7aff2f8eb723ac16ba7fcfbce991b1d9a7e3` | 5682 | UNKNOWN | 同上；路径元数据见 commit `06c7548` |

> 处理原则：不删除、不修改、不输出内容；只在 DSH/所有者明确授权后按安全流程分类。P0-02 不因当前 main 树无 `.p12` 扩展名而关闭。

## 4. 远端证据请求（提交给用户/仓库所有者/DSH，不由豆包臆造）

要关闭 P0-02 的“证据链完整、差异来源明确”要求，至少需要以下**只读**材料之一（由授权方提供，不经过豆包读取密钥内容）：

1. 远端仓库地址与只读访问方式，或仓库所有者导出的 `git ls-remote`/refs 清单、`fafbad82` commit 元数据、`40b2ddd` blob 的 `cat-file -t/-s` 及路径（无需输出内容）。
2. 明确书面确认：远端仓库不存在对应对象、已不可访问，或历史已被平台清理；并说明依据。
3. 本地 `91dbd411...` 与历史 `fafbad82` 的关系说明（谁在何时以何操作产生差异；是否曾 force-push/覆盖/清理）；无证据时保持 `UNKNOWN`。
4. 密钥所有者/安全负责人对 `signing/appbridge-release.p12` 的处置决定：轮换、吊销、历史重写（若做，必须另立授权任务并在隔离镜像实施、保留前后证据），或证明不是真实密钥；E0 不做也不执行。

## 5. 关键异常：E0 窗口内正式仓库被外部并发改动（非本 E0）

上一轮授权前基线核验曾记录正式仓库工作树干净；本轮 E0 首次读取（约 01:27–01:29）已观测到工作树 dirty=9，并在 E0 只读执行期间继续观测到外部进程（非本 E0 调用，本 E0 只读）的写入：

- reflog（只读）显示 01:33:06–01:39:33 期间在 `refs/heads/work/core-v0.2` 上执行 checkout、cherry-pick（`1262663`、`7591418`、`419a641`、`2a80ad4`、`c80149b`）及 commit `7a9fc0da37c87c5b62fc5a8733ef47cd5dc671cf`（subject: `chore(engineering): adapt V0.2 test runner and P0 read-only scanner to unified repo layout`）。
- 台账/快照 `E0_EVIDENCE_SNAPSHOT.json` 在 `2026-12-26T01:40:48+08:00` 捕获时 HEAD 瞬时为 `7a9fc0da...`（`work/core-v0.2`），`git status --porcelain` 有 45 项（含 staged `engineering/**`）。
- `01:40:54+08:00` 复核：当前分支回到 `main`，HEAD=`e5c46de77e8b5d121790d1b9c49f9a15d457348b`；`refs/heads/main` 仍 `e5c46de77...`，`refs/legacy-...` 仍 `91dbd411...`；但工作树有 2 个已修改（`.gitignore`、`legacy/IMPORT_MANIFEST.json`）+ 9 个未跟踪目录（`docs/plans/`、`legacy/MG4X-AppBridge-CrashSentinel/p0-remediation-doubao-01/`、`legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-007/008/009/`、对应 deliverables、`rc1-vs-009-code-diff/`）。
- 未跟踪目录 mtime 为 01:28:31–01:29:01；新分支 `work/core-v0.2` 现指向 `7a9fc0da...`。

**声明与判定：** 这些写入不是本 E0 工具调用产生的（本 E0 对正式仓库仅执行 `git` 读命令；写操作仅发生在 `next/E0/` 交付目录）。本 E0 不清理、不回退、不切换分支、不归因责任人。该异常判定为 **FAIL（基线完整性/冻结执行偏差）**，必须由用户/Muse/DSH 查明来源并在后续审查中选择一个不可变快照（建议：以 `refs/heads/main=e5c46de77...` 的 Git 对象为基线，忽略未跟踪工作树；不要在未审查前提交或清理这些外部文件）。P0-02 审查应以 commit 对象而非当前脏工作树为准。

## 6. 交接与约束

- 本文件与 CSV 仅为豆包证据制备；不是 P0-02 关闭、不是 PR #3 放行、不是密钥处置授权。
- 未运行任何会修改 Git 对象库/工作树的命令；未读取或打印任何签名文件或 `_secrets.json`/`_recovery.json` 内容。
- 后续 E1 若获授权，也只允许在隔离副本/分支起草处置提案；真实密钥操作、历史重写与强制推送需另行授权并保留完整前后证据。
- 复核命令（只读）：`git -C <official-repo> show-ref | grep legacy-mg4x-appbridge-crashsentinel`；`git -C <official-repo> cat-file -t 91dbd411...`；`git -C <official-repo> cat-file -s 3507a4f7...`；`git -C <official-repo> for-each-ref --contains 91dbd411...`。不要用 `git show`/`git cat-file -p` 读取 blob 内容。