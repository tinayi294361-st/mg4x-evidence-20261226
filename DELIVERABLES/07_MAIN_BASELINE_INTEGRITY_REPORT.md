# MAIN_BASELINE_INTEGRITY_REPORT · main 基线完整性报告

| 项 | 内容 |
|---|---|
| 任务 | MG4X-REPO-INTEGRITY-INCIDENT-001（只读取证） |
| 任务书基线（追认对象） | `refs/heads/main = e5c46de77e8b5d121790d1b9c49f9a15d457348b`，`chore(legacy): organize current code — sync RC1 remediation-005/006 and delivery patches (92 snapshots)`，2026-12-25 23:49:51 +08:00 |
| 主证据 cutoff | 2026-12-26 02:14:00 +08:00（`raw/00`–`raw/14`） |
| post-cutoff 观测 | `raw/16_post_cutoff_state_0217.txt`（02:17:54 启动，02:21:35 完成；`GIT_OPTIONAL_LOCKS=0`） |
| 最终判定 | **main 基线完整性 = FAIL** |

> 判定口径：任务书以「`main` 是否仍为 `e5c46de…`」为基线完整性核对项。核对结果：**否**。同时核实「`e5c46de` 对象是否仍完整、是否被改写、是否仍在 main 历史中」——结论是「**完整、未被改写、仍是 main 的祖先**」，因此这是**基线被并发会话 fast-forward 前移（基线漂移）**，不是历史伪造或对象损坏。

---

## 1. main 提交链（只读，`git log --format='%H %P %ci %s' main`）

| 序 | 提交 | parent | 提交时间（+08:00） | 信息 | 相对 e5c46de |
|---:|---|---|---|---|---|
| 0 | `e5c46de77e8b5d121790d1b9c49f9a15d457348b` | `466ffe09…` | 2026-12-25 23:49:51 | chore(legacy): organize current code — sync RC1 remediation-005/006 and delivery patches (92 snapshots) | 基线（任务书给定） |
| 1 | `3470727cfa5b691976ef459749c27adf5e878dee` | `e5c46de…` | 2026-12-26 01:50:58 | chore: summarize and plan current code; import remediation-007~009, P0 remediation delivery, V0.2 engineering prototypes and plans (100 snapshots) | +1（fast-forward） |
| 2 | `ae7369dcd34f1050005a3ea52f39023722464806` | `3470727c…` | 2026-12-26 02:10:24 | chore(legacy): sync remediation-010, voice-012, Launcher V2 plan and portfolio overview (104 snapshots) | +2（fast-forward） |
| 3（cutoff 之后） | `074f58e047bf6a78107ae27e39a9352bf2206147` | `ae7369dc…` | 2026-12-26 02:17:54 | chore(legacy): sync voice-013 copilot integration branch and delivery (106 snapshots) | +3（fast-forward） |

tree 与变化量：

| 提交 | tree | 变化量（相对 parent） | 文件类别 | 来源（详见 `EXECUTION_SOURCE_TRACE.md`） |
|---|---|---|---|---|
| `3470727c` | `1c526ef6…`（`raw/05` 全值） | 1250 files changed, +258,682 / −36 | 1244 新增（9 个 untracked 目录 1,243 文件 + `docs/CURRENT_CODE_SUMMARY_AND_PLAN.md`）+ 6 修改（`README.md`、`docs/CODE_INDEX.md`、`docs/SOURCE_CONSOLIDATION_REPORT.md`、`legacy/IMPORT_MANIFEST.json`、`legacy/IMPORT_MANIFEST.tsv`、`legacy/README.md`） | 会话 38461952001249538，L429–L434（01:50:58） |
| `ae7369dc` | `5ca9ee37…`（`raw/14` 全值） | 599 files changed, +119,605 / −24 | 591 新增（rc1-remediation-010 分支 272 + 交付 32、voice-012 分支 239 + 交付 41、Launcher V2 5 + 总览 2；**注：累计 591 = 272+32+239+41+5+2**）+ 8 修改（README、CODE_INDEX、CURRENT_CODE_SUMMARY_AND_PLAN、SOURCE_CONSOLIDATION_REPORT、docs/plans/README.md、IMPORT_MANIFEST.json/.tsv、legacy/README.md） | 会话 38461952001249538，L462–L474（02:10:24） |
| `074f58e0`（post-cutoff） | `41f1cd586b591bf1369274e171e2ad9e436201a7` | 326 files changed, +49,616 / −24 | A：voice-013 分支与交付目录（283+41 文件，剔除 .gitignore 等重复统计以 diff 为准）；M：README、CODE_INDEX、CURRENT_CODE_SUMMARY_AND_PLAN、SOURCE_CONSOLIDATION_REPORT、IMPORT_MANIFEST.json/.tsv、legacy/README（6 M 见 name-status 前 6 行） | 会话 38461952001249538，`raw/15` L479–L484（02:17:54 落盘）；`raw/16` |

> 说明：`3470727c` 的 tree 在 `raw/05` 中记录为 `1c526ef6c992c05d6b65e3553e3eb44360ff8e4e`；如需逐字核对请打开 `raw/05_commit_3470727c_forensics.txt`。`ae7369dc` 的 tree = `5ca9ee373fdb488ee38281c9031d3d8e7aa0d535`（`raw/14`）。

---

## 2. 祖先关系与历史完整性核验

| 检查 | 命令（`GIT_OPTIONAL_LOCKS=0`） | 结果 |
|---|---|---|
| e5c46de 是 main 祖先？ | `git merge-base --is-ancestor e5c46de main` | exit 0（是；02:00、02:13 均验证） |
| 3470727c 是 ae7369dc 祖先？ | `git merge-base --is-ancestor 3470727c ae7369dc` | exit 0 |
| 3470727c 是 074f58e0 祖先？ | 同上 | exit 0（raw/16 显示线性 parent 链） |
| e5c46de..main 提交数 | `git rev-list --count e5c46de..main` | 02:00：1；02:13：2；02:21：**3** |
| 7a9fc0da 是否进入 main | `git merge-base --is-ancestor 7a9fc0da main` | exit 1（否） |
| e5c46de 对象是否仍在 | `git cat-file -t e5c46de…` | commit（存在；`git show e5c46de` 正常） |
| 历史是否被改写 | `git reflog` 无 `reset`/`rebase`/`amend` 指向 main；main reflog 全部为 `commit` 递进 | 否（纯 fast-forward） |
| 对象完整性 | `git fsck --connectivity-only` | exit 0（仅 dangling 对象，见 `GIT_REF_AND_REFLOG_EVIDENCE.md` §5） |

---

## 3. 引用变化对基线的影响

| 引用 | 基线时点（任务书，01:40） | 02:14 cutoff | 02:21（post-cutoff） | 对基线的意义 |
|---|---|---|---|---|
| `refs/heads/main` | `e5c46de…` | `ae7369dc…` | `074f58e0…` | **已漂移（+3 提交）**；任务书给定基线 SHA 不再等于 main |
| `refs/heads/work/core-v0.2` | `7a9fc0da…`（tip） | `7a9fc0da…` | `7a9fc0da…`（02:17:54 观测未变） | 不变 |
| `refs/heads/work/source-unification` | `e5c46de…`（= main） | `ae7369dc…` | `074f58e0…` | 随 main 两次/三次 `branch -f` 前移；**不再指向旧基线** |
| `refs/heads/work/launcher-v2-round2` | 不存在 | `3470727c…`（02:06:16 新建） | 同 | 新增引用，指向中间提交 `3470727c`，带独立工作树 `../MG4X-Cockpit-v2-round2` |
| 其它 46 条（5 个 phase2.2 + 41 个 legacy） | — | 未变 | 未变 | 无影响 |
| refs 总数 | — | 50 | 50 | — |

---

## 4. 当前工作树是否适合作为后续工程审查基线？

**不适合。** 理由（按证据强度排序）：

1. **工作树在窗口内不是稳定对象**：01:40:54–01:45:15（2 M + 9 ??）→ 01:50:58 全部被 `3470727c` 收编 → 工作树变干净 → 01:59–02:10 再次写入（8 M + 6 ??）→ 02:10:24 被 `ae7369dc` 收编 → 02:13:51 又是 3 M + 2 ?? → 02:17:54 被 `074f58e0` 收编、02:21 观测干净。**「干净」只是写者又一次 `add -A` 的结果，不代表现场被授权或经过审查。**
2. **基线定义会随并发会话移动**：`main` 在 2.8 小时内从 `e5c46de` 前移到 `074f58e0`，期间 3 次 fast-forward；任何按「当前 main / HEAD」写的报告或构建都不可复现。
3. **脏工作树与未跟踪条目不是基线**：工作树的文件内容不等于任何被审查的提交；用工作树代替基线会把未审查的导入（包括 1,243 个 untracked 文件、voice-013、以及写者生成的中文文档）当成「当前代码事实」。
4. **提交作者/时间不是可信度依据**：4 个新提交的 author 身份是命令行临时指定或继承的 `MG4X Lab <mg4x-lab@local>` / `MG4X Local Checkpoint <mg4x-local@example.invalid>`。

**若要只读审查，可用且仅可用以下完整 SHA 的 Git 对象身份（三者都完整存在于对象库）：**

| 用途 | 建议 SHA | 说明 |
|---|---|---|
| 任务书基线（冻结口径） | `e5c46de77e8b5d121790d1b9c49f9a15d457348b` | 2026-12-25 23:49:51，92 快照；**未被改写**；不含任何 12-26 写入 |
| 事件中间态（第一波入库后） | `3470727cfa5b691976ef459749c27adf5e878dee` | 2026-12-26 01:50:58，100 快照 |
| 第二波入库后 | `ae7369dcd34f1050005a3ea52f39023722464806` | 2026-12-26 02:10:24，104 快照（本报告 cutoff 时的 main） |
| 最新已提交状态（post-cutoff） | `074f58e047bf6a78107ae27e39a9352bf2206147` | 2026-12-26 02:17:54，106 快照；`main` 当前指向；**未审查** |

使用方式：`git -C <repo> rev-parse <sha>^{tree}` 固定 tree，或 `git worktree add --detach <新目录> <sha>`（**属于写操作，须用户授权，本调查未做**）。引用前先用 `GIT_OPTIONAL_LOCKS=0 git -C <repo> rev-parse main` 重新核对实际 HEAD。

---

## 5. 判定

- **main 基线完整性：FAIL**（任务书给定 `e5c46de` 已非 main；现 main 为 `074f58e0`（post-cutoff），cutoff 时 `ae7369dc`；`e5c46de` 仍是祖先，历史未被改写）。
- **Git 引用完整性：PASS**（引用/对象完整、可解析、可连通；引用漂移记入基线 FAIL 与 U-07）。
- **是否适合继续工程开发：NO**（冻结门禁 + 基线漂移 + 并发写入持续）。
- **基线锚定方式**：只用完整 Commit SHA / Git 对象身份；**不得用脏工作树代替**；不得用分支名（`main`、`work/source-unification`、`work/core-v0.2`）代替 SHA，因为分支会被 `branch -f` 移动。
