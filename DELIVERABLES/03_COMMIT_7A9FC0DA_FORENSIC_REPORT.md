# COMMIT_7A9FC0DA_FORENSIC_REPORT · 提交 `7a9fc0da…` 取证报告

| 项 | 值 |
|---|---|
| 完整 SHA | `7a9fc0da37c87c5b62fc5a8733ef47cd5dc671cf` |
| 所在引用（cutoff 02:14） | `refs/heads/work/core-v0.2`（tip，第 6 个提交） |
| 是否在 `main` 历史中 | **否**（`git merge-base --is-ancestor 7a9fc0da main` → exit 1；`main…work/core-v0.2` 在 02:13:51 为 `2 6`） |
| 共同祖先 | `e5c46de77e8b5d121790d1b9c49f9a15d457348b`（= 任务书基线 = 写者建分支时的 main） |
| 结论 | 该提交是写者会话 38461952001249538 在 01:33–01:37 的 `checkout work/core-v0.2` + 5×`cherry-pick` + `commit` 的产物，**非 E0 执行**；来源 CONFIRMED；未进入 main；未被任何后续提交/合并引用 |

---

## 1. 对象本体（逐字来自 `git cat-file -p 7a9fc0da…`，`raw/03` 第 1–7 行）

```
tree 893fea6db2ec9973b1e8a420c96f6bb582455a2b
parent c80149b5e3870accfade0e70ea0607ebe2a360ff
author MG4X Local Checkpoint <mg4x-local@example.invalid> 1798220255 +0800
committer MG4X Local Checkpoint <mg4x-local@example.invalid> 1798220255 +0800

chore(engineering): adapt V0.2 test runner and P0 read-only scanner to unified repo layout
```

| 字段 | 值 |
|---|---|
| tree | `893fea6db2ec9973b1e8a420c96f6bb582455a2b` |
| parent（唯一） | `c80149b5e3870accfade0e70ea0607ebe2a360ff` |
| author | `MG4X Local Checkpoint <mg4x-local@example.invalid>`，epoch `1798220255` = **2026-12-26 01:37:35 +08:00** |
| committer | 同上，`1798220255` = **01:37:35 +08:00** |
| 提交信息 | `chore(engineering): adapt V0.2 test runner and P0 read-only scanner to unified repo layout` |

> 身份说明：该 author/committer 是写者会话在命令行用 `git -c user.name="MG4X Local Checkpoint" -c user.email=…` 传入的显示名（`raw/12` L387–L388）；**不能据此认定任何现实人员或会话**。提交时间的可信度来自 `.git/logs/HEAD` 同 epoch 的 reflog 记录，不是来自 author 字段本身。

---

## 2. 父链与 5 个前置 cherry-pick 提交

`work/core-v0.2` 自 `e5c46de` 起的 6 个提交（`git log --format=… e5c46de..work/core-v0.2`；`raw/02` 第 29–33、36 行；`raw/06` 第 63–68 行）：

| 序 | 提交 SHA | 类型 | 提交信息 | author/committer 日期 | reflog 落地时刻 |
|---:|---|---|---|---|---|
| 1 | `1262663897490ac35fc6fc083d22c2f58eaef883` | cherry-pick | test(core): add Cockpit Core V0.2 isolated prototype | 2026-12-26 00:54:00 +0800 | 01:33:13 |
| 2 | `7591418772c583cbb2c421e8f7b84549258faf34` | cherry-pick | test(ai-voice): add unified AI and voice prototype | 00:54:01 | 01:33:13 |
| 3 | `419a6417c4382e4120aeafb5faa27cc80c1eec17` | cherry-pick | test(data): add provenance-gated data adapters prototype | 00:54:01 | 01:33:13 |
| 4 | `2a80ad419b53f203019475326d6724076c445fbf` | cherry-pick | test(launcher): add Launcher and DP13 fallback prototype | 00:54:02 | 01:33:14 |
| 5 | `c80149b5e3870accfade0e70ea0607ebe2a360ff` | cherry-pick | test(tools): add reproducible V0.2 test runner and read-only P0 scanner | 00:56:02 | 01:33:14 |
| 6 | **`7a9fc0da37c87c5b62fc5a8733ef47cd5dc671cf`** | **commit（新写）** | chore(engineering): adapt V0.2 test runner and P0 read-only scanner to unified repo layout | **01:37:35** | 01:37:35 |

- 5 个 cherry-pick 的 author/committer 也是 `MG4X Local Checkpoint <mg4x-local@example.invalid>`，但其 author date 为 **00:54–00:56**（原工作副本里的提交时间），**实际落入正式仓库的时间是 reflog 的 01:33:13–01:33:14**。这一「author date 早于仓库落地时间」的现象是 cherry-pick 保留原 author date 的正常结果，不是时钟异常。
- 写者会话在 cherry-pick 后校验：正式仓库 `work/core-v0.2` 的 tree 与工作副本 `work/core-v0.2` 的 tree 完全一致（`raw/12` L361–L362：两者 tree 均为 `df6f450db8c0c985e9fbc80c029cfdd2a6c5cd82`「OFFICIAL TREE == WORKSPACE TREE … (df6f450db8c0)」；工作副本 tip 为 `dcd7d61`，此前还有一次 base commit `9ae38b1`）。工作副本路径：`/home/user/Doubao/chats/38461911638377730/MG4X-MASTER-ENGINEERING-002/workspace/repo`（`raw/12` L361 上下）。

---

## 3. 祖先关系（`raw/03` 第 30–35 行；`raw/14`）

| 检查 | 命令 | 结果 |
|---|---|---|
| 7a9fc0da 是 main 的祖先？ | `git merge-base --is-ancestor 7a9fc0da main` | **exit=1（不是）** |
| 7a9fc0da 是 work/core-v0.2 的祖先？ | `git merge-base --is-ancestor 7a9fc0da work/core-v0.2` | exit=0（是，tip） |
| merge-base(main, work/core-v0.2) | `git merge-base main work/core-v0.2` | `e5c46de77e8b5d121790d1b9c49f9a15d457348b` |
| 分叉计数 | `git rev-list --left-right --count main...work/core-v0.2` | 02:00 时 `1 6`（main=3470727c）；**02:13:51 为 `2 6`**（main=ae7369dc） |

含义：`work/core-v0.2` 完整承载 6 个「V0.2 原型 + 适配」提交；它既没有被合并进 main，也没有被 main 的任何提交引用。`main` 上的 `3470727c`、`ae7369dc` 只带入了 `engineering/` 目录的**文件**（从工作副本拷贝），**没有**引入 `work/core-v0.2` 的提交图。可验证：`git merge-base --is-ancestor c80149b main` → 应为 exit 1（c80149b 是 7a9fc0da 的父；`main…work/core-v0.2` 的 left-right 计数为 2 6，说明 main 独有 2 个提交、core-v0.2 独有 6 个提交）。

---

## 4. 变更清单

### 4.1 相对父提交 `c80149b…`（`git diff 7a9fc0da^ 7a9fc0da`；`raw/06` 第 1–62 行）

3 files changed, 24 insertions(+), 6 deletions(-)

| 文件 | 变更 | blob（父 → 本提交） | 变更摘要 |
|---|---|---|---|
| `.gitignore` | M（+2） | `4dd62639…` → `64537472c08c0c8c545b7fb9166dc4a1ff33bb53` | 末尾新增 `/build-v02/`、`/logs/`（两行） |
| `engineering/scripts/run_v02_tests.sh` | M（+7/−2，mode 100755） | `7aa42a0` → `0665073` | 兼容统一仓库布局：若 `engineering/` 在仓库根，则 `BASE=REPO=$HERE`；否则回退旧的 `<task>/workspace/repo` 布局 |
| `engineering/tools/p0_readonly_scan.py` | M（+15/−4，mode 100755） | `e1b1375` → `3bcc7ed` | 兼容统一布局：存在 `legacy/` 时 `COPY=OFFICIAL=_ROOT`、`DOCS=_ROOT/docs/plans/MG4X-MASTER-ENGINEERING-002/docs`；新增环境变量 `P0_SCAN_OUT` 覆盖 `DOCS`；旧布局分支保留 |

### 4.2 相对基线 `e5c46de…`（`git diff --stat e5c46de 7a9fc0da`；`raw/06` 第 70–74 行）

**35 files changed, 2192 insertions(+), 0 deletions** —— 即 6 个提交合计：34 个 `engineering/**` 新增/修改文件 + `.gitignore`（+2）。其中 `engineering/scripts/run_v02_tests.sh`（34 行）与 `engineering/tools/p0_readonly_scan.py`（174 行）为 V0.2 测试运行器与 P0 只读扫描器；其余 32 个为 V0.2 原型 Java 文件与脚本。

### 4.3 写者提交后自验（`raw/12` L389–L390）

- `bash engineering/scripts/run_v02_tests.sh` 输出：`ALL V0.2 PROTOTYPE JVM TESTS: 9+9+3+2=23 expected PASS`；
- P0 只读扫描器输出 rows=38（只读，输出写入工程任务目录而非正式仓库）。
- 该验证发生在 `7a9fc0da` 检出状态下、01:37:35 之后、01:39:33 回到 main 之前，属**写者自证**，本调查未复跑（只读取证，不执行改变现场的脚本）。

---

## 5. `.gitignore` 在 7a9fc0da 与 main 的关系（回应任务书「工作树 2 个修改含 .gitignore」）

| 位置 | `.gitignore` blob | 大小 | 备注 |
|---|---|---|---|
| `e5c46de`（基线 main） | `4dd62639b3465e2ecaa4612fb438c11a75f72cc6` | 54 B | sha256 `6c684ba7c1d7fb844edede6b34866f094edc6964c6f9fdeec23833a3c25ecb9d` |
| `7a9fc0da`（work/core-v0.2） | `64537472c08c0c8c545b7fb9166dc4a1ff33bb53` | 56 B | 加了 `/build-v02/`、`/logs/`；**该版本从未进入 main** |
| `3470727c` / `ae7369dc`（新 main） | `4dd62639…`（与 e5c46de 相同） | 54 B | 写者在 01:39:33 checkout 回 main 时 `.gitignore` 被还原；两次新提交都没有改 `.gitignore`（`git diff --name-status e5c46de 3470727c` 不含 `.gitignore`；`3470727c..ae7369dc` 8 个 M 也不含） |
| 工作树（01:39:33.109824 起至 cutoff） | 内容 = `4dd62639…`（与 main 一致） | 54 B | mtime 01:39:33.109824 是 `git checkout` 写回该文件的时刻 |

结论：**在 01:40:54、01:45:15 两个时点，`.gitignore` 与 HEAD（`e5c46de`）一致，不是 modified**。E0 记录的「`.gitignore` modified」（01:29:01 及 01:40:54/01:45:15 的 2 M 之一）无法从仓库对象/mtime 得到支持；最可能的原因是 01:37:23–01:39:33 期间 `work/core-v0.2` 检出时 `.gitignore` 为 7a9fc0da 版本（相对 main 是修改态），E0 的后续观测沿用了旧快照或跨 checkout 的 torn read。列为 U-04（详见 `UNKNOWN_AND_UNRESOLVED_ITEMS.md`）。

---

## 6. 与 reflog / 写者会话的逐条对账

| reflog（`.git/logs/HEAD`） | 写者会话 trajectory（`raw/12`） | 一致？ |
|---|---|---|
| `checkout: moving from main to work/core-v0.2` @ 01:33:06 | L353–L354：先 `git fetch --no-tags "$WS" +refs/heads/work/core-v0.2:refs/tmp/eng-v02`（从工作副本 fetch 分支到临时 ref），`git checkout -b work/core-v0.2 main` **失败**于 00:48:00.335 遗留的 `.git/index.lock`（exit 128）；L355–L356：6 s 后查看，锁仍在（mtime 00:48）；L357–L358（01:31:13）：`rm -f .git/index.lock`、删临时 ref；L359–L360：重新 fetch + `git checkout -b work/core-v0.2 main` 成功 | 一致（成功那次落 reflog 01:33:06） |
| 5×`cherry-pick` @ 01:33:13–14 | L359–L360：`git cherry-pick 9ae38b1..refs/tmp/eng-v02`（一次范围移植 5 个提交，输出依次为 c80149b / 2a80ad4 / 419a641 / 7591418 / 1262663；`34 files changed, 2174 insertions`）；L361–L362：tree 校验 `df6f450d…` 一致；随后 `git update-ref -d refs/tmp/eng-v02`、`git checkout main` | 一致 |
| `checkout: moving from work/core-v0.2 to main` @ 01:33:16 | L363–L368：回 main | 一致 |
| `checkout: moving from main to work/core-v0.2` @ 01:37:23 | L381–L382：`git checkout work/core-v0.2` 失败（`.git/index.lock`，产生于 **01:35:05.926**，来源未知，见 U-02），后续 `python3` 改文件因不在目标分支报 `FileNotFoundError`；L383–L384（01:35:25）：`stat` 确认锁 mtime `2026-12-26 01:35:05.926098286 +0800`，当时分支仍 main；L385–L386：等待循环输出 `lock free at try 1`（锁已消失），`git checkout work/core-v0.2` → `Switched to branch 'work/core-v0.2'` | 一致（reflog 01:37:23） |
| `commit: chore(engineering): adapt…` @ 01:37:35 | L387–L388：`git -c user.name="MG4X Local Checkpoint" -c user.email="mg4x-local@example.invalid" commit -m "chore(engineering): adapt V0.2 test runner and P0 read-only scanner to unified repo layout"`，随后 `git rev-parse HEAD` 输出 `7a9fc0da37c87c5b62fc5a8733ef47cd5dc671cf` | 一致 |
| `checkout: moving from work/core-v0.2 to main` @ 01:39:33 | L391–L392：`git checkout main`；随后 `rm -rf build-v02 logs` | 一致 |

---

## 7. 判定

- **`7a9fc0da` 的来源：CONFIRMED**（写者会话 38461952001249538，agent `m_0cwrstbouGA`，命令与输出均见 `raw/12`）。
- **是否进入 main：否**；`work/core-v0.2` 仍停在 `7a9fc0da`（cutoff 02:14）。
- **作者名 `MG4X Local Checkpoint` / 时间戳不作为归因依据**，仅引用为「提交对象字段」。
- **本提交不构成任何工程授权**；`work/core-v0.2` 上的 23 项 JVM 测试自证不能替代实车验证或 DSH 独立审查。
