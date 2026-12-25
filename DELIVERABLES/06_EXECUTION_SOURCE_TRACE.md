# EXECUTION_SOURCE_TRACE · 变更来源追踪

| 项 | 内容 |
|---|---|
| 任务 | MG4X-REPO-INTEGRITY-INCIDENT-001（只读取证） |
| 目的 | 回答「01:28–02:10 对正式仓库的并发写入来自哪里」；严格区分 **CONFIRMED / 合理推测 / UNKNOWN**；**不根据作者名或时间戳认定执行者，不联系、不归责任何执行者** |
| 证据 | `raw/12_writer_session_evidence.md`（写者会话轨迹摘录，源 trajectory 885,130 B / sha256 `8669f59a…`）、`raw/15_writer_session_tail_L467_484.md`（02:15 后追加尾部，源 909,333 B / sha256 `00c37cf9…`）、`raw/13_e0_observation_extract.md`（E0 观测摘录）、`raw/02`、`raw/14`、`raw/16` |

---

## 1. 结论摘要

| 被解释的写入 | 来源会话（trajectory 位置） | 分级 |
|---|---|---|
| 01:28–01:29 向正式仓库拷入 9 个目录、改 `legacy/IMPORT_MANIFEST.json` | 会话 `38461952001249538` / agent `m_0cwrstbouGA`（轨迹 L340–L352 附近） | **CONFIRMED** |
| 01:31:13 删除 00:48:00.335 的陈旧 `.git/index.lock` | 同上（L357–L358） | **CONFIRMED**（谁创建该锁 = **UNKNOWN**，U-01） |
| 01:33:06 新建 `work/core-v0.2` + 5×cherry-pick + 01:33:16 回 main | 同上（L353–L362） | **CONFIRMED** |
| 01:35:05.926 出现的第二枚 `.git/index.lock` | **未知**（写者只是遇到了它，并在 L385 看到它自行消失；未删除它）。**不能排除是本调查会话 01:35–01:37 早期未加 `GIT_OPTIONAL_LOCKS=0` 的只读 `git status` 瞬时创建**（见 `EXECUTION_RECORD.md` §4 自我披露） | **UNKNOWN**（U-02） |
| 01:37:23 checkout `work/core-v0.2`、01:37:35 commit `7a9fc0da` | 会话 38461952001249538（L381–L388） | **CONFIRMED** |
| 01:39:33 回 main、`rm -rf build-v02 logs`、01:39:37 重生成 `legacy/IMPORT_MANIFEST.tsv` | 同上（L391–L396） | **CONFIRMED** |
| 01:43–01:45 新建 `docs/CURRENT_CODE_SUMMARY_AND_PLAN.md`、改 4 篇文档 | 同上（L403–L422） | **CONFIRMED** |
| 01:50:58 commit `3470727c`（main）、01:52:23 `git branch -f work/source-unification main` | 同上（L429–L434） | **CONFIRMED** |
| 01:59–02:10 第二轮：导入 010/voice-012/Launcher V2/总览、改 8 文件、02:10:24 commit `ae7369dc` + 再次 `branch -f work/source-unification main` | 同上（L462–L474；用户 L441「继续」触发） | **CONFIRMED** |
| 02:06:16 新建 `work/launcher-v2-round2`（`git worktree add -b … 3470727`，新增第二工作树 `../MG4X-Cockpit-v2-round2`） | **会话 `38461970002679042` / agent `m_0cwrs2GWyKc`**（其轨迹 L2009） | **CONFIRMED**（不同会话） |
| 02:15–02:17 第三波：导入 voice-013（106 快照）、改 7 文档、后台启动 commit「106 snapshots」 | 会话 38461952001249538（`raw/15` L479–L484） | **CONFIRMED**（在 02:14 cutoff 之后；结果见 `raw/16`） |
| 00:48:00.335 `.git/index.lock` 的创建者、01:35:05.926 `.git/index.lock` 的创建/释放者 | — | **UNKNOWN**（U-01、U-02） |
| 写者会话是否获得用户授权跨会话写正式仓库 | 写者与用户有直接对话（L1「那现在所有的项目的源代码写入仓库内部」），但跨会话写正式仓库的授权边界未在证据中明确 | **UNKNOWN**（U-06，交用户判定；本调查不作治理裁决） |

---

## 2. 写者会话 `38461952001249538`（agent `m_0cwrstbouGA`）

- 轨迹文件：`/home/user/.doubao/agent_mode/workspace/.sessions/38461952001249538/agents/m_0cwrstbouGA/system/trajectory.jsonl`
- 首次摘录：02:04 观测 863,626 B → `raw/12` 摘录时 885,130 B / 472 行 / sha256 `8669f59affce33485981d51d543fbe5bcef78bd9c6c7926fb18d48eec75b8e48`；02:15 追加摘录时 909,333 B / 484 行 / sha256 `00c37cf98b1f8d602d424c326ed4ca981021b335d05573f133bf4dad56900124`。
- 工作目录/上下文：会话工作目录 `/home/user/Doubao/chats/38461952001249538`；命令中显式 `cd` 到正式仓库 `/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit`。
- 用户消息：L1「那现在所有的项目的源代码写入仓库内部」；L441「继续」。

### 2.1 关键命令—输出对（逐条，含证据行号）

| 轨迹行 | 命令（摘要） | 输出（摘要） | 对应仓库事实 |
|---|---|---|---|
| L353–L354 | `git fetch --no-tags "$WS" +refs/heads/work/core-v0.2:refs/tmp/eng-v02`；`git checkout -b work/core-v0.2 main` | `[new branch] work/core-v0.2 -> refs/tmp/eng-v02`；`fatal: Unable to create '…/.git/index.lock': File exists.` exit 128 | 首次 checkout 被 00:48 遗留锁挡住 |
| L355–L356 | sleep 6；`ls -la .git/index.lock`；`git branch -a`；`git log` | `-rw-r--r-- 1 user user 0 Dec 26 00:48 .git/index.lock`；当前分支 main、HEAD `e5c46de` | 锁仍在（0 B） |
| L357–L358 | `date`；`stat -c '%y' .git/index.lock`；`rm -f .git/index.lock`；`git update-ref -d refs/tmp/eng-v02` | `now 01:31:13`；`2026-12-26 00:48:00.335683671 +0800 .git/index.lock`；` M legacy/IMPORT_MANIFEST.json` | 删锁时刻 01:31:13（**唯一一次 `rm` 锁**） |
| L359–L360 | `git fetch … refs/tmp/eng-v02`；`git checkout -b work/core-v0.2 main`；`git cherry-pick 9ae38b1..refs/tmp/eng-v02`；`git checkout main`；`git status --porcelain \| wc -l` | `[work/core-v0.2 c80149b] …`；`3 files changed, 221 insertions(+)`；`34 files changed, 2174 insertions(+)`；`9` | reflog 01:33:06–01:33:16；工作树 1 M + 8 ?? = 9 行 |
| L361–L362 | `git rev-parse work/core-v0.2:engineering`（两处） | 正式 `df6f450db8c0c985e9fbc80c029cfdd2a6c5cd82` = 工作副本 `df6f450d…` | 移植物树与工作副本一致 |
| L369–L370 | `mkdir -p docs/plans/…`；`cp -a` 研究/审计/工程化目录 | `79`（文件数）；`1.2M docs/plans` | 9 个未跟踪条目之一 `docs/plans/` 出现（后为 80 文件） |
| L371–L372 | `git archive work/core-v0.2 engineering` 到 `/tmp` 并跑 `run_v02_tests.sh` | `exit=1`；`mkdir: cannot create directory '//build-v02': Permission denied` | 触发 L381 的布局适配（`.gitignore` 加 `/build-v02/` `/logs/`） |
| L381–L382 | `git checkout work/core-v0.2`；python 改三文件；`git commit -am "chore(engineering): adapt…"` | `fatal: Unable to create '…/.git/index.lock'`；`FileNotFoundError: 'engineering/scripts/run_v02_tests.sh'` exit 1 | 因 01:35:05.926 的锁而失败（**该锁非写者创建**） |
| L383–L384 | `date`；`ls -la .git/index.lock`；`stat`；`pgrep -af git`；`git status` | `01:35:25`；`-rw-r--r-- … Dec 26 01:35 .git/index.lock`；`2026-12-26 01:35:05.926098286 +0800`；`M legacy/IMPORT_MANIFEST.json`、`?? docs/plans/`、`?? …`；分支 main | 锁 01:35:05.926 存在；pgrep 无其他 git 进程（截断输出未见） |
| L385–L386 | 循环等锁 6 次×2 s，`age>8s` 才删；`git checkout work/core-v0.2` | `lock free at try 1`；`Switched to branch 'work/core-v0.2'`；`M legacy/IMPORT_MANIFEST.json` | reflog 01:37:23；**锁在 01:35:25–01:37:23 之间自行消失，写者未删** |
| L387–L388 | python 改 `run_v02_tests.sh`、`p0_readonly_scan.py`、`.gitignore`；`git add …`；`git -c user.name="MG4X Local Checkpoint" -c user.email="mg4x-local@example.invalid" commit -m "chore(engineering): adapt V0.2 test runner and P0 read-only scanner to unified repo layout"` | `[work/core-v0.2 7a9fc0d] … 3 files changed, 24 insertions(+), 6 deletions(-)`；log：`7a9fc0d` / `c80149b` / `2a80ad4` | **`7a9fc0da37c87c5b62fc5a8733ef47cd5dc671cf`** |
| L389–L390 | `bash engineering/scripts/run_v02_tests.sh`；`P0_SCAN_OUT=/tmp/p0scan-$$ python3 engineering/tools/p0_readonly_scan.py`；`git status \| grep -v legacy\|docs/plans` | `exit=0`；`ALL V0.2 PROTOTYPE JVM TESTS: 9+9+3+2=23 expected PASS`；`scan exit=0`；`"rows": 38`；输出仅写 `/tmp` | 写者自证；未写仓库 |
| L391–L392 | `git checkout main`；`rm -rf build-v02 logs`；`head -3 legacy/IMPORT_MANIFEST.tsv` | `M legacy/IMPORT_MANIFEST.json` | reflog 01:39:33；`.gitignore` 还原为 main 版 |
| L393–L396 | 重写 `legacy/IMPORT_MANIFEST.tsv`；`git status --porcelain` | `snapshots 100 files 17906 bytes 150340165 MiB 143.4 excluded 388`；status：`M legacy/IMPORT_MANIFEST.json`、`M legacy/IMPORT_MANIFEST.tsv`、9 个 `??` | **01:39:37 起 2 M + 9 ??**（与 E0 01:40:54 计数吻合；E0 记的 `.gitignore` 不在其中，U-04） |
| L403–L426 | 写 `docs/plans/README.md`、`docs/CURRENT_CODE_SUMMARY_AND_PLAN.md`、`docs/CODE_INDEX.md`、`docs/SOURCE_CONSOLIDATION_REPORT.md`；改 `README.md`、`legacy/README.md`；跑 `scripts/test_all.sh` | `29/29 PASS`（Core 10、Adapters/Bridges 13、Chain 6）；01:45:54 status：6 M + 10 ??:（新文件 + 9 目录） | 01:40:54–01:45:15 现场的 2 M + 9 ?? 在 01:45:54 扩为 6 M + 10 ?? |
| L429–L434 | `git add -A`；`git diff --cached --stat`；`NAME="$(git log -1 --format=%an main)"`；`git -c user.name="$NAME" -c user.email="$EMAIL" commit -q -m "chore: summarize and plan current code; import remediation-007~009, P0 remediation delivery, V0.2 engineering prototypes and plans (100 snapshots)"`；`git branch -f work/source-unification main`；`bash scripts/test_all.sh` | `1250 files changed, 258682 insertions(+), 36 deletions(-)`；`3470727 (HEAD -> main)`；`0`（status 空）；`refs: 3470727 3470727 7a9fc0d`；`test exit=0`；`tracked files: 18051` | **`3470727c…`**；`work/source-unification` 01:52:23 前移；作者名继承自 `git log -1 --format=%an main` |
| L441 | 用户：「继续」 | — | 第二轮触发 |
| L462–L464 | 用其会话内脚本 `import_legacy_snapshot.py` 导入 rc1-remediation-010 分支（277 文件/2,767,563 B）、010 交付（32）、voice-012 分支（244）、voice-012 交付（41） | 各 snapshot JSON 摘要 | 第二轮 6 个新 ?? 目录 |
| L465–L466 | `cp -a` Launcher V2（5 文件）与总览（2 文件：`MG4X_全项目总览_20261226.md/.html`）进 `docs/plans/…`；重生成 TSV | `snapshots 104 files 18500 bytes 157322886 MiB 150.0 excluded 414` | 8 M + 6 ?? 的现场（我 02:05:49 快照 `raw/08` 与 02:10:00 `raw/11` 一致） |
| L467–L470 | 更新 7 个文档；查 011/013 状态 | `14`；status 8 M + 6 ?? | — |
| L471–L474 | `bash scripts/test_all.sh`；`git add -A`；`NAME="$(git log -1 --format=%an HEAD)"`；`git commit -q -m "chore(legacy): sync remediation-010, voice-012, Launcher V2 plan and portfolio overview (104 snapshots)"`；`git branch -f work/source-unification main` | `test exit=0`；`ALL JVM TESTS PASSED`；`599 files changed, 119605 insertions(+), 24 deletions(-)`；`ae7369d (HEAD -> main, work/source-unification)`；`0` | **`ae7369dcd34f1050005a3ea52f39023722464806`**；`work/source-unification` 02:10:24 再前移 |
| L475–L480 | 检查 voice-013；再次 `import_legacy_snapshot.py` 导入 `voice-013-copilot-integration`（283 文件/2,418,670 B，commit `02344c9…`）与 `voice-copilot-integration-013`（41 文件/600,109 B）；重生成 TSV | `snapshots 106 files 18824 MiB 152.9 excluded 427` | 02:13–02:16 的 3 M + 2 ?? 现场（`raw/14`、`raw/16`） |
| L481–L484 | 改 7 文档（`7 files changed, 119 insertions(+), 24 deletions(-)`）；后台启动 `git add -A` + `git commit -q -m "chore(legacy): sync voice-013 copilot integration branch and delivery (106 snapshots)"` + `git branch -f work/source-unification main` | L484 仅返回 `Command running in background with ID: task-7`（截获时尚未落盘结果） | **02:14 cutoff 之后的第 4 次提交进行中**（`raw/15`；`raw/16` 02:17:54 时 HEAD 仍 `ae7369dc`） |

> 上表只摘录与仓库写入有关的命令；写者会话也有大量只读/输出到 `/tmp` 或会话目录的命令，不影响仓库。

### 2.2 写者使用的身份字段（仅作事实记录，不作归因）

- `7a9fc0da`：`git -c user.name="MG4X Local Checkpoint" -c user.email="mg4x-local@example.invalid" commit …`（L387）。
- `3470727c`、`ae7369dc`：`NAME="$(git log -1 --format=%an main)"`、`EMAIL="$(git log -1 --format=%ae main)"` 继承现有 HEAD 作者身份（即 `MG4X Lab <mg4x-lab@local>`），由 `git -c user.name="$NAME" -c user.email="$EMAIL"` 传入（L429、L471）。
- `work/launcher-v2-round2` 的 reflog 身份也是 `MG4X Lab <mg4x-lab@local>`（继承自环境/全局配置，见 `raw/14`）。
- **结论：提交作者名不能作为执行者认定依据；执行者归属以「会话轨迹中的命令 + 输出」与 reflog/对象时间线一一对应为准。**

### 2.3 非本轮（E0）执行的证明

- E0 会话 `38461911638377730` / agent `m_0cwrHoBa79O` 的轨迹（`raw/13`）：L5431/L5432 在 01:40:48 做快照；L5433/L5434 在 01:40:54 复核；L5462 在 01:45:15 复核；之后 E0 仅做只读记录，未见任何 `git add/commit/cherry-pick/checkout/branch -f` 命令。
- E0 自己在 L5553/L5525/L5623/L5627 观测到了 `3470727c`/`ae7369dc` 并记录为「非本轮执行」。
- 四个被移动/新增的 refs 的全部 reflog 条目均与写者会话 38461952001249538（及 38461970002679042 的 worktree）命令时间一一对应（见 `GIT_REF_AND_REFLOG_EVIDENCE.md` §3–§4）。
- 因此：**正规仓库 01:28–02:10 的 ref/提交/工作树写入不是 E0 执行的**（CONFIRMED）。

---

## 3. 会话 `38461970002679042`（agent `m_0cwrs2GWyKc`）— `work/launcher-v2-round2`

- 轨迹：`/home/user/.doubao/agent_mode/workspace/.sessions/38461970002679042/agents/m_0cwrs2GWyKc/system/trajectory.jsonl`，L2009 命令：`git worktree add -b work/launcher-v2-round2 ../MG4X-Cockpit-v2-round2 3470727`。
- 结果：新增 `refs/heads/work/launcher-v2-round2 = 3470727c…`（reflog `branch: Created from 3470727`，02:06:16），新增 linked worktree `/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit-v2-round2`（`git worktree list` 见 `raw/14`）。
- 该会话与本调查无关；本调查未再读取其内容，也未与其交互。**它没有改 `main`、`work/core-v0.2` 或原工作树。**

---

## 4. 两级分级：已确认事实 / 合理推测 / 未知

### 4.1 已确认事实（CONFIRMED）

1. 01:28–02:10 正式仓库中全部 4 类写入（9 个目录导入、`7a9fc0da`、`3470727c`、`ae7369dc`）以及 2 次 `work/source-unification` 前移，均来自会话 38461952001249538 的 Bash 工具调用（命令+输出+reflog 三方吻合）。
2. 02:06:16 的 `work/launcher-v2-round2` 来自会话 38461970002679042。
3. 写者会话曾删除过**一枚** `.git/index.lock`（00:48:00.335 遗留，01:31:13 删）；对 01:35:05.926 那枚锁，写者仅等待其消失（L385–L386），未删除。
4. 写者会话在 01:45–01:50 与 01:59–02:10 两次执行 `git add -A` 并把当时全部脏项、未跟踪项提交进 main 与 `work/source-unification`。
5. 写者会话在 02:15 之后仍在继续（voice-013 导入与第 4 次提交在途，`raw/15`）。
6. 所有 refs/对象完整（fsck exit 0），无历史改写，基线 `e5c46de` 仍是 main 的祖先。

### 4.2 合理推测（INFERENCE，非结论）

1. E0 在 01:40:48 读到的 `HEAD=7a9fc0da` + 45 项 status（含 `M .gitignore`、staged 的 `engineering/*`）与 reflog 01:39:33 已回 main 的事实冲突，最可能是 E0 快照脚本的多条 `git` 子进程在 01:39:33 前后**跨 checkout 过渡**串行执行导致的 **torn read**（快照生成时刻 01:40:48 是脚本结束时刻，部分子命令可能早于 01:39:33 启动）。同样可解释 E0 把 `.gitignore` 记为 modified：它在 01:37:23–01:39:33 的 `work/core-v0.2` 检出窗口内相对 main 是 modification。**这不改变 E0 报告的结论（非本轮写入确实存在），只影响其 01:40:48 快照细节的精确性。**
2. 两枚 index.lock：00:48 那枚（U-01）可能来自 23:49 之后某个并行会话的 git 操作异常中止，**早于本调查开始，非本调查产生**；01:35:05.926 那枚（U-02）既可能来自同时段另一个并发 git 进程，**也不能排除是本调查会话 01:35–01:37 未加 `GIT_OPTIONAL_LOCKS=0` 的只读 `git status` 刷新 index 时短暂创建的**（该命令确实运行过；无精确时间戳可对照）。两者**均无证据指向具体第三方，列为 UNKNOWN。**
3. E0 所称「01:29:01 `.gitignore` modified」与 `.gitignore` 的 mtime（01:39:33.109824）及 blob（`4dd6263`，= main 版）不符；仓库对象无法回溯 01:29:01 的工作树状态，故为 UNKNOWN。

### 4.3 未知（UNKNOWN）

见 `UNKNOWN_AND_UNRESOLVED_ITEMS.md` 全文（U-01 … U-10）。核心：两枚 index.lock 的来源、E0 快照细节的成因、写者跨会话写入是否获用户授权、cutoff 之后仓库的最终状态。

---

## 5. 不归责声明

- 本报告只陈述「哪个会话的哪条命令产生了哪项仓库写入」，**不评价**该行为是否合规、是否获授权（授权归属 = 用户，见任务书「四、角色」与「七、冻结条件」）。
- 未联系、未通知、未干预任何执行者；未向其会话发送任何消息。
- 未把提交作者名（`MG4X Lab`、`MG4X Local Checkpoint`）、邮箱、时间戳当作执行者身份的证明。
- 本调查与写者会话 38461952001249538 无共享状态；本调查的取证目录在 `38461992454509314` 下，不覆盖 E0 在 `38461911638377730/MG4X-REPO-INTEGRITY-INCIDENT-001/` 下的交付物。
