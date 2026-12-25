# UNKNOWN_AND_UNRESOLVED_ITEMS · 未解事项与未知清单

> 原则：证据不足不宣布安全。以下每项标注类型（UNKNOWN / 未复核 / 治理待决）、已知证据、影响、以及**关闭条件**（需要什么才能解决）。关闭条件涉及写操作或跨会话交互的，本调查**未执行**，留给用户决定。

| ID | 事项 | 类型 | 当前状态 |
|---|---|---|---|
| U-01 | 00:48:00.335 的 0 字节 `.git/index.lock` 由谁创建 | UNKNOWN | OPEN |
| U-02 | 01:35:05.926 出现的第二枚 `.git/index.lock` 由谁创建、何时/被谁移除 | UNKNOWN | OPEN |
| U-03 | E0 在 01:40:48 的快照读到 `HEAD=7a9fc0da` + 45 项 status，与 reflog（01:39:33 已回 main）不符 | UNKNOWN（有合理推测：torn read） | OPEN |
| U-04 | E0 记录 01:40:54 / 01:45:15「2 个修改含 `.gitignore`」，但仓库证据显示 `.gitignore` 当时 = main 版（未修改） | UNKNOWN（有高置信替代解释：实为 `IMPORT_MANIFEST.json` + `.tsv`） | OPEN |
| U-05 | E0 记录 01:29:01 `.gitignore` modified / mtime，但 `.gitignore` 的 mtime 为 01:39:33.109824，无法回溯 01:29:01 状态 | UNKNOWN | OPEN |
| U-06 | 写者会话 38461952001249538 跨会话写正式仓库是否获得用户授权 | UNKNOWN（治理判断，**由用户裁定**） | OPEN |
| U-07 | 调查 cutoff（02:14）之后仓库继续被写入：02:17:54 出现第 4 个提交 `074f58e0`（106 快照，voice-013）；之后可能还有 011/013 后续同步 | 事实已记录；后续走向 UNKNOWN | OPEN（持续） |
| U-08 | 会话 38461970002679042 的 `git worktree add` 是否与写者会话/用户约定一致；第二工作树内是否已有新写入 | UNKNOWN | OPEN |
| U-09 | 4 个 dangling 对象（`4cba3a73…`、`d3ccfd5e…`、`dcd7d618…` commit；`5a52098c…` blob）的确切产生过程 | 合理推测（工作副本提交/amend 残留）；未逐个追溯 | OPEN（低风险） |
| U-10 | 写者自证的测试结果（`scripts/test_all.sh` 29/29、`run_v02_tests.sh` 23/23、P0 扫描 rows=38）以及 DSH 七份独立审查交付物 | 未复核 / 本调查不替代 | 见 §10 |

---

## U-01 · 00:48:00.335 的 `.git/index.lock`

- **已知**：写者会话 L354 的 `git checkout -b work/core-v0.2 main` 因 `Unable to create '…/.git/index.lock': File exists` 失败（exit 128）；L355–L356（01:31:13 之前）`ls -la .git/index.lock` 显示 `-rw-r--r-- 1 user user 0 Dec 26 00:48 .git/index.lock`；L357–L358（01:31:13）`stat` 得 `2026-12-26 00:48:00.335683671 +0800`，随后写者 `rm -f .git/index.lock` 并 `git update-ref -d refs/tmp/eng-v02`。
- **未知**：谁在 00:48:00.335 创建了这枚锁。写者删除前 `pgrep -af git` 输出（L358 截断）未见其他 git 进程。00:48 前后正式仓库的 reflog 没有对应写入记录（HEAD 在 23:49:51 之后直到 01:33:06 无变化）。
- **影响**：说明在写者会话之外，00:48 前后已有某个进程在正式仓库里执行过需要 index 锁的 git 操作（或异常残留）。这不能证明存在「另一个写者」，但也**不能排除**。
- **关闭条件**：找到 00:48 前后在正式仓库运行过 git 写操作的进程/会话日志（如系统审计日志、其他会话轨迹的 `git` 调用）。**不在本调查范围内（未去逐个扫描所有会话轨迹）。**

## U-02 · 01:35:05.926 的第二枚 `.git/index.lock`

- **已知**：L381–L382 写者 `git checkout work/core-v0.2` 因 `index.lock` 失败（并导致 `FileNotFoundError`，exit 1）；L383–L384（01:35:25）`stat`：`2026-12-26 01:35:05.926098286 +0800`，0 B；写者当时是 main、未删锁；L385–L386 等待循环第 1 次检查即 `lock free at try 1`，随后 checkout 成功（reflog 01:37:23）。
- **未知**：锁的创建者、释放者与确切释放时刻（在 01:35:25 至 L385 执行之间）。写者会话**未**删除此锁（其 `age>8` 分支未触发）。
- **本调查的自我披露（重要）**：本调查会话（`38461992454509314` / `m_0cwrsaftDnJ`）在 01:35–01:37 的早期取证中，曾**未加 `GIT_OPTIONAL_LOCKS=0`** 运行过只读的 `git status --short`。git 的 `status` 在需要刷新 index stat cache 时会短暂创建 `.git/index.lock`（0 B，完成后自动删除）——这与「01:35:05.926 出现 0 字节锁、约 20–30 s 后自行消失、无 pgrep 到其他 git 进程」的特征一致。**因此 01:35:05.926 的锁不能排除是本调查早期只读命令的瞬时副作用**；由于当时未记录该命令的精确起止时间，无法证实也无法否认。自 02:51 起本调查全部 git 命令均加 `GIT_OPTIONAL_LOCKS=0`。
- **影响**：与 U-01 不同，U-02 有可能并非「第三方写者」；若成立，则 01:35 并无外部写操作。U-01（00:48）发生在本调查开始之前，仍为来源不明。
- **关闭条件**：对照本调查会话 trajectory 中 01:35–01:37 各 Bash 调用的时间戳（`/home/user/.doubao/agent_mode/workspace/.sessions/38461992454509314/agents/m_0cwrsaftDnJ/system/trajectory.jsonl`）与 01:35:05.926 是否吻合。**本报告未做该对照（未再读自身轨迹）。**

## U-03 · E0 01:40:48 快照的 `HEAD=7a9fc0da` 与 45 项 status

- **已知**：E0 的 `E0_EVIDENCE_SNAPSHOT.json` 记录 `official_head = 7a9fc0da…`、status 45 项（首项 `M  .gitignore` staged、约 33 条 `A  engineering/…`、` M legacy/IMPORT_MANIFEST.json`、9 条 `??`），`generated_at` = 01:40:48；E0 在 01:40:54、01:45:15 复核时已是 main / `e5c46de` / 49 refs / 2 M + 9 ??。
- **与 reflog 冲突**：reflog 显示 01:39:33 已 checkout 回 main，且 01:39:33–01:50:58 无 HEAD 移动；45 项中 staged 的 `.gitignore` + `engineering/…` 只可能出现在 `work/core-v0.2` 检出态（或 `work/core-v0.2` 与 main 之间）。
- **合理推测**：E0 快照脚本连续调用多条 `git` 子进程（`rev-parse`、`status --porcelain`、`branch`、`log`…），生成时间 01:40:48 是脚本结束时刻；其中部分子命令若在 01:39:33 之前启动/读取，就会得到 `work/core-v0.2` 检出时的视图，后续子命令得到 main 视图 → **torn read（跨 checkout 的非原子快照）**。但**没有 E0 快照脚本逐步时间戳可证**。
- **影响**：E0 快照的「HEAD=7a9fc0da」不可作为「01:40:48 时 HEAD 指向 7a9fc0da」的事实使用；但不影响「仓库被非本轮会话改动」的结论（reflog 与提交记录是硬证据）。
- **关闭条件**：重读 E0 快照脚本或其 trajectory 中每条子命令的时间戳（若轨迹记录了每次工具调用的 duration），或用独立复现证明 torn read。**未执行跨会话深挖。**

## U-04 · E0 记录「2 个修改含 `.gitignore`」

- **已知**：任务书 / E0 记录：01:40:54、01:45:15 工作树 2 个修改为 `.gitignore` 与 `legacy/IMPORT_MANIFEST.json`。仓库证据：`.gitignore` 在 01:39:33 由 `git checkout main` 写回 main 版（blob `4dd62639b3465e2ecaa4612fb438c11a75f72cc6`，54 B，mtime `2026-12-26 01:39:33.109824`），且 `git diff e5c46de` 不含 `.gitignore`；同时写者在 01:39:37 重生成 `legacy/IMPORT_MANIFEST.tsv`（mtime ≈ 01:39:37），`git status` 显示 `M legacy/IMPORT_MANIFEST.tsv`（写者 L396 输出，01:40–01:45 之间）。E0 在 01:40:54 只打印了计数「2 M」，未保存两个文件名。
- **高置信推断**：01:40:54–01:45:15 的 2 个 M 实为 `legacy/IMPORT_MANIFEST.json`（mtime 01:29:01.038）与 `legacy/IMPORT_MANIFEST.tsv`（mtime 01:39:37）。`.gitignore` 只在 01:37:23–01:39:33 的 `work/core-v0.2` 检出窗口内相对 main 是 modified。
- **影响**：不改变「非本轮写入」结论；影响任务书现场描述的精确性。
- **关闭条件**：E0 若保留 01:40:54/01:45:15 的原始 `git status --porcelain` 输出可对照；或接受本报告的替代解释并在后续引用中更正。

## U-05 · E0 所称 01:29:01 `.gitignore` mtime

- **已知**：`.gitignore` 当前 mtime = 01:39:33.109824（checkout 写回），此前更早 mtime 不可从文件系统回溯（除非取证当时的 `stat` 快照）。写者 L387 修改 `.gitignore` 发生在 work/core-v0.2 检出态（约 01:37:2x–01:37:35 之间），提交于 7a9fc0da（01:37:35）；01:39:33 被 main 版覆盖。
- **未知**：E0 是否在 01:29:01 真的观测到 `.gitignore` 被改（写者在 01:29:01 正在修改的是 `legacy/IMPORT_MANIFEST.json`，见 `raw/07` 的 mtime 01:29:01.038），还是 E0 文件把两个文件名对错。
- **影响**：同 U-04。
- **关闭条件**：E0 原始日志；或接受本报告的 mtime 对照。

## U-06 · 跨会话写入的授权归属

- **已知**：写者会话 38461952001249538 的用户在 L1 说「那现在所有的项目的源代码写入仓库内部」，L441 说「继续」；写者执行了导入 + 分支 + 提交 + `branch -f`。会话 38461970002679042 另建 worktree。用户在本任务书角色表中被定为「后续任何写操作的最终授权人」。
- **未知**：这些会话的写入是否属于用户已有授权的范围；是否与 E0 的「只读取证」约定冲突；是否需追认。
- **判定**：**不属本调查取证范围，不归责，不作治理裁决。**
- **关闭条件**：由用户审阅本报告后裁定（任务书「七、冻结条件」：本调查不构成任何工程实施授权）。

## U-07 · cutoff 后继续漂移（post-cutoff 观测）

- **事实（`raw/15`、`raw/16`）**：
  - 02:15–02:16 写者会话导入 `voice-013-copilot-integration`（283 文件 / 2,418,670 B / commit `02344c977eb21a453e130033518c6dbf08a0b9de`）与 `voice-copilot-integration-013`（41 文件 / 600,109 B），IMPORT_MANIFEST 统计到 106 快照 / 18,824 文件 / 152.9 MiB / 排除 427。
  - 02:17:54 **第 4 个提交 `074f58e047bf6a78107ae27e39a9352bf2206147`** 落盘（parent `ae7369dc`，tree `41f1cd58…`，author/committer `MG4X Lab <mg4x-lab@local>` 1798222674），`326 files changed, 49,616 insertions(+), 24 deletions(-)`；`main` 与 `work/source-unification` 移到 `074f58e0`。
  - 02:21:35 观测：`HEAD = refs/heads/main = 074f58e0`，refs 50，`git status --porcelain` 0 行（工作树干净），`git worktree list` 两棵（main `074f58e`、`MG4X-Cockpit-v2-round2` `3470727`）。
  - 写者 L476/L481 提到 `RC1_INDEPENDENT_AUDIT_011`（报告/证据目录尚空）「待其完整后再入下一轮」——**第 5 次提交可能还在后面**。
- **影响**：本报告所有「当前」值只在各自采集时刻有效；**交付后仓库可能已经又是另一个 SHA**。
- **关闭条件**：用户决定是否冻结写者会话（暂停 WorkBuddy / 暂停并行导入），之后重新取证或复核。

## U-08 · 第二工作树与 `work/launcher-v2-round2`

- **已知**：02:06:16 会话 38461970002679042 执行 `git worktree add -b work/launcher-v2-round2 ../MG4X-Cockpit-v2-round2 3470727`；`git worktree list` 显示该工作树 HEAD=`3470727 [work/launcher-v2-round2]`。
- **未知**：该工作树内是否有未提交改动/后续提交（本调查未进入该目录做 status，因任务范围为正式仓库 `MG4X-Cockpit`；只读取证不扩散）。
- **影响**：`.git/worktrees/MG4X-Cockpit-v2-round2` 是正式仓库 `.git/` 的一部分；该工作树后续的 git 操作也会写正式仓库对象库。
- **关闭条件**：经用户授权后，对其做只读 `git -C ../MG4X-Cockpit-v2-round2 status` 等核查。

## U-09 · dangling 对象

- **已知**：`git fsck --connectivity-only` 报 3 个 dangling commit（`4cba3a73…`、`d3ccfd5e…`、`dcd7d61840556015fdcc20d4a21a8821645d5d24`）+ 1 个 dangling blob（`5a52098c…`）；无损坏。
- **合理推测**：`dcd7d618…` 是写者工作副本 `work/core-v0.2` 的 tip（L354 输出 `dcd7d61`）；`4cba3a73…`/`d3ccfd5e…` 可能是该工作副本在 cherry-pick 之前的旧提交（`9ae38b1` 之前）或 amend 残留。非本轮 12-26 写入造成。
- **影响**：低。dangling 对象不含任何 ref，不会被常规审查看到。**未清理（禁止清理对象）。**
- **关闭条件**：若需确认，可逐个 `git cat-file -p` 看提交信息（只读）；本调查未展开。

## U-10 · 未复核的声明与不替代的审查

- 写者自证（`raw/12`）：`scripts/test_all.sh` 29/29 PASS；`run_v02_tests.sh` 23/23 PASS；`p0_readonly_scan.py` rows=38；`git ls-files` = 18,051（01:52 时）。**本调查未复跑任何测试/扫描**（只读取证，不复现写操作；且当前 HEAD 已非测试时点）。
- **DSH 七份独立审查交付物**：仍须 DSH 单独完成；本调查（9 份 + 清单）不能替代，也不代表 DSH 结论。
- 冻结条件原文（保持）：P0-01：FAIL / OPEN；P0-02：FAIL / OPEN；PR #1：HOLD；PR #2/#3：禁止合并；G0：FAIL；P6：暂停；E1–E7：未授权。

---

## 汇总：为什么「是否存在无法解释的写入」判 UNKNOWN 而非 NO

- 「所有可核对的 ref 移动 / 提交 / 工作树内容写入」都能解释到会话 38461952001249538 或 38461970002679042（CONFIRMED）。
- 但仍有 **U-01、U-02 两枚来源不明的 index.lock**（说明有非写者会话在 00:48 与 01:35 对正式仓库发起过需要写锁的 git 操作，其内容与结果未知），以及 **U-03/U-04/U-05 E0 观测证据无法完全对齐**、**U-07 仓库仍在继续变化**。
- 按「证据不足时不得宣布安全」，给 **UNKNOWN**。若用户只关心「可核对的写入」，可读作「未发现第四方无法追溯的写入」；但作为正式结论，不能写 NO。
