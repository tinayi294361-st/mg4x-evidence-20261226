# EXECUTION_RECORD · 调查执行记录

| 项 | 内容 |
|---|---|
| 任务编号 | MG4X-REPO-INTEGRITY-INCIDENT-001 |
| 任务性质 | 正式仓库外部并发写入独立调查；**只读取证**；优先级最高 |
| 执行者 | 豆包（MainAgent 会话 `38461992454509314` / agent `m_0cwrsaftDnJ`）；角色：只读证据整理、报告、哈希清单 |
| 执行环境 | 云主机 `vm`（Linux），shell：Bash；git 2.34.1 |
| 被调查仓库 | `/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit`（无 remote） |
| 证据目录（仓库外） | `/home/user/Doubao/chats/38461992454509314/MG4X-REPO-INTEGRITY-INCIDENT-001/` |
| 主证据采集窗口 | 2026-12-26 01:51:46 – 02:14:00 +08:00 |
| Post-cutoff 追加采集 | 2026-12-26 02:17:54 – 02:21:35 +08:00（`raw/15`、`raw/16`） |
| 报告撰写 | 02:15 – 02:2x（期间未再执行任何改动仓库的命令；仅一次 post-cutoff 只读采集） |

> 本目录与 E0 的取证目录 `…/38461911638377730/MG4X-REPO-INTEGRITY-INCIDENT-001/` **不是同一目录**；本调查未写入、未修改 E0 任何交付物。

---

## 1. 执行时间线（+08:00）

| 时刻 | 动作 | 输出/结果 | 证据文件 |
|---|---|---|---|
| 01:51:46 | 开始取证；`pwd`、`git rev-parse HEAD`、`git --version`；`git for-each-ref`、`git show-ref`、`cat .git/logs/HEAD`、`stat` refs | HEAD=`3470727c…`（main）；refs 49 | `raw/00`、`raw/01`、`raw/02` |
| 01:52:07 | `git cat-file -p 7a9fc0da`、`git show -s --format=raw/fuller`、祖先检查、`git diff --stat 7a9fc0da^..`、`git diff --name-status` | 7a9fc0da 元数据、3 文件 +24/−6、非 main 祖先 | `raw/03`、`raw/06` |
| 01:52:07 | `git status --porcelain=v2 --branch`（`GIT_OPTIONAL_LOCKS=0`） | **干净**（0 行）；HEAD=3470727c | `raw/04` |
| 01:55 | `git cat-file -p 3470727c`、`git show --stat`、`git diff-tree --numstat e5c46de 3470727c` | 3470727c 元数据、1250 files、6 M 列表与 blob | `raw/05` |
| 01:58:50 | `git for-each-ref`（49 条）、`git log`、`stat` refs 与 logs、`git count-objects -v`、`git fsck --connectivity-only`（约 02:00 完成）、`git remote -v`、`stat .git/packed-refs` | 49 refs 未变；fsck exit=0；dangling 4 对象；无 remote/packed-refs | `raw/07` |
| 02:03–02:05:49 | 复核（02:05:49）：`git rev-parse HEAD`、`git status --porcelain`、`git diff --stat`、`stat` 修改文件 mtime、未跟踪目录大小 | HEAD 仍 3470727c；**8 M + 6 ??**（第二轮写入）；diff 8 files +231/−24 | `raw/07`、`raw/08` |
| 02:06–02:09 | 解析历史态 9 个未跟踪条目：逐文件 `sha256sum`、`git hash-object`?（仅用 `git ls-tree`/`git rev-parse` 读对象）、聚合 sha、mtime 范围；wave2 未跟踪逐文件清单 | 9 条目 = 1,243 文件 / 14,480,722 B；聚合 sha 9 个；`raw/09`、`raw/10`（wave2 未跟踪清单） | `raw/09`、`raw/10`、`raw/11`、`UNTRACKED_FILE_SHA256.csv` |
| 02:09–02:10 | 写 `UNTRACKED_FILE_SHA256.csv`（1,243 行）、`WORKTREE_CHANGE_INVENTORY.csv`（17 行）；02:10:24 观测 `ae7369dc` 落盘 | 两份 CSV 落盘 | 本目录两份 CSV |
| 02:10–02:11:23 | 读写者会话 trajectory（会话 38461952001249538）、E0 轨迹摘录、E0 文件；复核 02:11:23 状态（HEAD=ae7369dc，refs 50，3 M + 2 ??） | `raw/12`（60,998 B）、`raw/13` | `raw/12`、`raw/13` |
| 02:13:51 | 最终采集（cutoff）：refs 50 全表、worktree list、ae7369dc 元数据与 numstat、`rev-list --left-right --count main...work/core-v0.2` = 2 6、status（3 M + 2 ??） | `raw/14` | `raw/14` |
| 02:15 | 追加写者轨迹尾部（L467–L484，含 `ae7369dc` 落盘与 voice-013 在途） | `raw/15` | `raw/15` |
| 02:17:54–02:21:35 | Post-cutoff 只读状态采集：`rev-parse`、`log -4`、`show-ref`、`status --porcelain`、`worktree list`、`logs` mtime；追加 074f58e0 元数据 | main=`074f58e0`（02:17:54），refs 50，status 0 行，2 worktrees | `raw/16` |
| 02:15–02:3x | 撰写 7 份 Markdown 报告 + README + 本记录；生成 `SHA256SUMS.txt`；打 ZIP；上传/交付 | 见 §3 | 全部 |

**注**：`raw/07` 文件名为 `07_recheck_0205_state.txt`，实际包含 02:00 前后的复核（时间戳以文件内记录为准）。

---

## 2. 只读保证

- 自 01:51:46 起，本调查对正式仓库执行的 **全部** git 命令均带 `GIT_OPTIONAL_LOCKS=0`（环境变量），命令类型仅限：`rev-parse`、`show-ref`、`for-each-ref`、`reflog`（读 `.git/logs/**`）、`cat-file`、`ls-tree`、`show`、`diff`、`diff-tree`、`rev-list`、`merge-base`、`fsck --connectivity-only`、`count-objects`、`status --porcelain`、`worktree list`。
- **未执行**（逐条核对）：`git reset`、`git clean`、`git checkout`、`git stash`、`git cherry-pick`、`git rebase`、`git merge`、`git commit`、`git push`、`git fetch`、`git pull`、`git add`、`git branch -f/-d`、`git update-ref`、`git gc/prune`、`git update-index`。
- **未修改**：Git refs、reflog、index、工作树、hook、config；未删除/重命名/覆盖仓库内任何文件；未清理历史对象。
- **未读取/输出**任何签名密钥内容；未打开 `*.p12`/`*.pem`/`*.jks` 等文件（本调查未列目录内容做密钥读取；`raw/12` 里写者文档提到被排除的密钥文件名，仅是名称，不含内容）。
- 所有调查输出、临时表、报告均写在仓库外本证据目录（`/home/user/Doubao/chats/38461992454509314/MG4X-REPO-INTEGRITY-INCIDENT-001/`）与 `/tmp`（临时中间文件，未写入仓库）。
- 未向任何写者/执行者会话发送消息，未与其交互。

---

## 3. 本调查产生的文件清单

| 类别 | 文件 |
|---|---|
| 9 份规定交付物 | `INCIDENT_EXECUTIVE_SUMMARY.md`；`GIT_REF_AND_REFLOG_EVIDENCE.md`；`COMMIT_7A9FC0DA_FORENSIC_REPORT.md`；`WORKTREE_CHANGE_INVENTORY.csv`；`UNTRACKED_FILE_SHA256.csv`；`EXECUTION_SOURCE_TRACE.md`；`MAIN_BASELINE_INTEGRITY_REPORT.md`；`UNKNOWN_AND_UNRESOLVED_ITEMS.md`；`SHA256SUMS.txt` |
| 辅助文件 | `README.md`（目录索引与复核方法）；`EXECUTION_RECORD.md`（本文件） |
| raw 证据 | `raw/00`…`raw/16`（17 个文件；`raw/00`–`raw/14` 为主窗口，`raw/15`、`raw/16` 为 post-cutoff 追加） |
| 空目录 | `logs/`（预留，空） |
| 压缩包 | `MG4X-REPO-INTEGRITY-INCIDENT-001_evidence.zip`（本目录除 ZIP 自身外的全部文件） |
| 校验 | `SHA256SUMS.txt`：对本目录内除 `SHA256SUMS.txt` 自身与 ZIP 外的所有文件（含 `raw/`）做 `sha256sum`，相对路径；可用 `sha256sum -c SHA256SUMS.txt` 验证 |

---

## 4. 调查者自我披露（必须记录）

1. **早期未加 `GIT_OPTIONAL_LOCKS=0` 的只读命令**：在本调查 01:51 正式取证开始之前，本会话（`38461992454509314`）在 **01:35–01:37** 左右曾对正式仓库运行过只读的 `git status --short`（当时未设置 `GIT_OPTIONAL_LOCKS=0`）。`git status` 在刷新 index stat cache 时可能短暂获取 `.git/index.lock`——这与写者会话在 **01:35:05.926** 观测到的 0 字节锁在时间上吻合，**不能排除该锁是本调查早期只读命令的瞬时副作用**（无法证实，见 `UNKNOWN_AND_UNRESOLVED_ITEMS.md` U-02）。该命令不修改 refs、不修改文件内容、不产生提交；其副作用最多是 index stat cache 刷新。
2. **索引 stat 缓存**：即便上述 `git status --short` 刷新过 index stat cache，`git diff`/对象内容/工作树文件内容均不受影响；且该缓存只影响「哪个文件被判定为 modified」的性能，不改变内容或历史。本调查未再触发任何 index 写入。
3. **未读自身轨迹做精确时间对照**：U-02 建议的「对照本会话 trajectory 时间戳」步骤**未执行**，留给用户或后续复核。
4. **fsck 未在 074f58e0 后重跑**：fsck 耗时长（约 2 分钟），post-cutoff 未重跑；对象完整性依据 02:00 的 fsck exit=0 + 线性 fast-forward 链 + `cat-file`/`log` 正常。
5. **两份 CSV 的写入时间**：`UNTRACKED_FILE_SHA256.csv` 02:09 写入、`WORKTREE_CHANGE_INVENTORY.csv` 02:15 改写（仅更新 state 字段以反映 `ae7369dc` 收编；未改 SHA 值）。CSV 内容与 `raw/` 原始证据一致；CSV 自身不在 `SHA256SUMS.txt` 的生成时刻之后被再改（生成顺序：先写全部报告 → 最后生成 `SHA256SUMS.txt`）。若之后需修订任何文件，必须重新生成 `SHA256SUMS.txt`。
6. **判断边界**：本调查未对「写者是否获授权」「是否应追责」做任何判断；作者名/时间戳未被用于归因；未联系任何执行者。

---

## 5. 冻结条件与停止声明

- 本调查**不构成任何工程实施授权**。
- 冻结状态（照录任务书，未改动）：**P0-01：FAIL / OPEN；P0-02：FAIL / OPEN；PR #1：HOLD；PR #2/#3：禁止合并；G0：FAIL；P6：暂停；E1–E7：未授权**。WorkBuddy 继续暂停正式代码修改。
- **DSH 七份独立审查交付物仍须单独完成**；本调查（9 份 + 清单 + raw）不替代 DSH 审查。
- 本调查**到此停止**，不再对正式仓库做任何采集（含只读）；等待用户审核。
- 风险提示：交付时 `main` 已为 `074f58e0…`（post-cutoff），且写者会话可能继续导入 `RC1_INDEPENDENT_AUDIT_011` 等；任何后续引用请先 `GIT_OPTIONAL_LOCKS=0 git -C <repo> rev-parse main` 核对实际 HEAD。
