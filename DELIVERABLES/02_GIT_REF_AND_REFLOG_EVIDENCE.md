# GIT_REF_AND_REFLOG_EVIDENCE · Git 引用与 reflog 证据

| 项 | 内容 |
|---|---|
| 任务编号 | MG4X-REPO-INTEGRITY-INCIDENT-001（只读取证） |
| 仓库 | `/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit` |
| 采集方式 | `GIT_OPTIONAL_LOCKS=0` + 只读管道（`git for-each-ref` / `show-ref` / `reflog` / `cat .git/logs/**` / `stat`）；**未运行任何会写 repo 的 git 命令** |
| 原始采集 | `raw/00_capture_meta.txt`、`raw/01_all_refs_0154.txt`（49 refs @ ~01:51）、`raw/02_reflog_HEAD_raw.txt`（`.git/logs/HEAD` 原文）、`raw/07_recheck_0205_state.txt`（49 refs @ 02:00）、`raw/14_final_state_0213.txt`（50 refs @ 02:13:51） |
| 采集时刻 | 01:51:46 / 01:52:07 / 01:58:50 / 02:05:49 / 02:11:23 / 02:13:51（+08:00） |

> 说明：本文件中的 refs 表来自 **02:13:51 的最终采集（50 条）**。01:51:46–02:05:49 的采集中 refs 为 49 条（不含 `work/launcher-v2-round2`）；其余 49 条 SHA 在两次采集间完全一致。

---

## 1. 引用总表（50 条 = 9 个 `refs/heads/*` + 41 个 `refs/legacy-*`）

- `git show-ref | wc -l`：01:51:46 时 = **49**；02:06:16 起 = **50**。
- 无 `packed-refs`（`stat .git/packed-refs` → No such file）；全部为 loose refs（`.git/refs/**` 50 个文件）。
- 无 remote（`git remote | wc -l` = 0）。
- `git for-each-ref` 全量（按 refname 排序，heads 在前）：

| # | 引用 | 对象 | 完整 SHA | 提交时间（+08:00） | 主题（截断） |
|---:|---|---|---|---|---|
| 1 | `refs/heads/main` | commit | `ae7369dcd34f1050005a3ea52f39023722464806` | 2026-12-26 02:10:24 | chore(legacy): sync remediation-010, voice-012, Launcher… |
| 2 | `refs/heads/work/core-v0.2` | commit | `7a9fc0da37c87c5b62fc5a8733ef47cd5dc671cf` | 2026-12-26 01:37:35 | chore(engineering): adapt V0.2 test runner and P0 read-o… |
| 3 | `refs/heads/work/launcher-v2-round2` | commit | `3470727cfa5b691976ef459749c27adf5e878dee` | 2026-12-26 01:50:58 | chore: summarize and plan current code; import remediati… |
| 4 | `refs/heads/work/phase2.2-adapters` | commit | `763dc8cfd38c85fc5e0f6ef3a7107d8c6a548883` | 2026-12-25 20:56:03 | fix(instrument-model): keep road fields as raw UNKNOWN v… |
| 5 | `refs/heads/work/phase2.2-cockpit-core` | commit | `98951ac818e53ddce2b4818cef148bd471c078a7` | 2026-12-25 20:50:02 | feat(cockpit-core): implement V0.1 state service, event … |
| 6 | `refs/heads/work/phase2.2-dp13-instrument` | commit | `55752b0a2c37611406551a839ba40c2a2b1f8ee9` | 2026-12-25 20:56:49 | feat(dp13-instrument): add standalone AIDL client and se… |
| 7 | `refs/heads/work/phase2.2-integration` | commit | `84d801a5f030c7d1a9af66036ff7020e77474374` | 2026-12-25 21:02:32 | test(chains): add chain A-F JVM scenarios, evidence runn… |
| 8 | `refs/heads/work/phase2.2-launcher-integration` | commit | `56f4f9b156c85d754f23078faf3aefce898d9388` | 2026-12-25 20:57:13 | feat(launcher-integration): read Core services, navigati… |
| 9 | `refs/heads/work/source-unification` | commit | `ae7369dcd34f1050005a3ea52f39023722464806` | 2026-12-26 02:10:24 | chore(legacy): sync remediation-010, voice-012, Launcher… |
| 10 | `refs/legacy-appbridge/feature/appbridge-stage5-reliability` | commit | `54829f2e88db8411f47df2e40f72802f61ff5408` | 2026-12-25 12:25:44 | stage5(muse): release dedup slot when task registration … |
| 11 | `refs/legacy-mg4x-appbridge-crashsentinel/feature/mg4x-crash-sentinel-v1` | commit | `91dbd41118e54dc0c3fb706395622184e315c915` | 2026-12-25 21:51:43 | feat(phase1): fix Crash Sentinel build, add System Guard… |
| 12 | `refs/legacy-mg4xcontrol-round5/work/phase10-round5-security` | commit | `65152906b6a36a2f5826a8088bce2abf42e54618` | 2026-12-25 12:18:42 | baseline: import incomplete Round 4 lab snapshot into is… |
| 13 | `refs/legacy-mg4xcontrol/audit/v29.3-independent-review` | commit | `f328caff8d58d8ac7449532859a3adf397b9f8b9` | 2026-12-24 23:56:12 | docs(projection): V29.3 audit preparation, P0 acceptance… |
| 14 | `refs/legacy-mg4xcontrol/feature/appbridge-design-skeleton` | commit | `32be7a11a6f1543b3952b56fcfb082626ddb7586` | 2026-12-25 12:42:54 | feat(appbridge): add isolated V1/V2 bridge and task engi… |
| 15 | `refs/legacy-mg4xcontrol/feature/cluster-bridge-v19` | commit | `7560a88c42dae4c6167f0dc91d83fbff73d03039` | 2026-12-23 21:24:44 | fix(cluster-bridge): resolve build errors, add L1 voice … |
| 16 | `refs/legacy-mg4xcontrol/feature/cluster-bridge-v20` | commit | `19ff83a8ac186fb0f2bd284e811f104bbedbc8f4` | 2026-12-23 21:50:14 | research(cluster-bridge): V20 display1 preflight, safe d… |
| 17 | `refs/legacy-mg4xcontrol/feature/cluster-bridge-v21` | commit | `38a6c93ce62b226a18eb9d5041c7c48b2b9f846d` | 2026-12-23 22:14:06 | docs(cluster-bridge): fill V21.1 commit SHA, validation … |
| 18 | `refs/legacy-mg4xcontrol/feature/cluster-bridge-v22-research` | commit | `67e8eb609d445b785c40f14f50c0f384e7c7d1f1` | 2026-12-23 22:41:57 | proposal(cluster-bridge): V22 independent patch - shared… |
| 19 | `refs/legacy-mg4xcontrol/feature/cluster-bridge-v22.1-research` | commit | `7b15d06a3641403a9f61734ecc64560e92b2164a` | 2026-12-23 23:06:17 | docs(cluster-bridge): add V22.1 delivery report, evidenc… |
| 20 | `refs/legacy-mg4xcontrol/feature/display-probe-v1.0` | commit | `5b5754f4b18df6e8c629ddafe1b88acb545b4e0d` | 2026-12-24 03:03:54 | feat(display-probe): add read-only Android Display Probe… |
| 21 | `refs/legacy-mg4xcontrol/feature/navigation-bridge-v2-prototype` | commit | `48275e38dc50e851bdc7a0fa4d20277ba6fcaabf` | 2026-12-25 16:08:35 | wip(nav-bridge-v2): checkpoint round3 security v2 core w… |
| 22 | `refs/legacy-mg4xcontrol/feature/voice-lab-v20` | commit | `bc14340ad1afd2e109360be792853c96f63ba633` | 2026-12-23 21:54:42 | chore(voice-lab): remove stray duplicate demo wav from e… |
| 23 | `refs/legacy-mg4xcontrol/feature/voice-lab-v21.2-research` | commit | `2af50ba2bcc773768095925f30620ba730e732e4` | 2026-12-23 22:38:06 | research(voice-lab): V21.2 separate-line X-ASR vs SenseV… |
| 24 | `refs/legacy-mg4xcontrol/feature/voice-lab-v22.1-research` | commit | `8efac484007f4e1f2c2419d26c1e43f964ca7cd8` | 2026-12-23 23:05:40 | research(voice-lab): V22.1 SenseVoice vs X-ASR desktop c… |
| 25 | `refs/legacy-mg4xcontrol/fix/desktop-layout-recovery-3.1.9` | commit | `3c5999b3774a589e35a600cb9061d38c3b93f965` | 2026-12-25 02:08:53 | fix(build): tolerate native stderr under Windows PowerSh… |
| 26 | `refs/legacy-mg4xcontrol/fix/v29.2-auth-closure` | commit | `94f0d040889ee47f2286132d1d5704f70c1163cb` | 2026-12-24 22:30:45 | docs(projection): V29.2 round 2 read-only security audit… |
| 27 | `refs/legacy-mg4xcontrol/fix/v29.3-security-reliability` | commit | `ccac7f22a1630dcec288a9593eec13c3ac65607c` | 2026-12-25 01:20:11 | docs(projection): V29.3 delivery reports, 60-case test m… |
| 28 | `refs/legacy-mg4xcontrol/integration-v29` | commit | `aa31a7746ece5b304f062254f5e60d42e19b3c23` | 2026-12-24 21:47:37 | docs(projection): V29.1 WorkBuddy self-review, security … |
| 29 | `refs/legacy-mg4xcontrol/main` | commit | `35795529b42cbaa9a3e454df46a0b0b945baabef` | 2026-12-23 21:00:34 | docs: add AI assistant handoff instructions |
| 30 | `refs/legacy-mg4xcontrol/remote-novehicle-5.2` | commit | `e39fc0ccc418df0b6e9ecb56b1f86531ef12dbd6` | 2026-12-23 00:58:02 | MG4X Desktop round4 diagnostic accuracy (unversioned 5.2… |
| 31 | `refs/legacy-mg4xcontrol/work/cluster-probe-v1.1-20261224` | commit | `ee9efd4c578ea42f46e8b6a803e117ada6e5fde3` | 2026-12-24 03:41:23 | feat(cluster-probe): V0.3.0 navigation event V2 reducer,… |
| 32 | `refs/legacy-mg4xcontrol/work/dp03-independent-map` | commit | `59330c6d838a249872ecbd4a662b1dbca3ce68ab` | 2026-12-25 19:54:23 | docs(dp03): record commit metadata and final checksums |
| 33 | `refs/legacy-mg4xcontrol/work/dp04-blocker-clearance` | commit | `428d0e546b05c4896ed41c292b56dc7b428bed45` | 2026-12-25 20:12:56 | DP04: clear blockers (auth materials, iOS static review,… |
| 34 | `refs/legacy-mg4xcontrol/work/dp06-key-navi-verification` | commit | `88c047e31056909f3b0fb1419c43426c73986ece` | 2026-12-25 20:35:02 | DP06: add per-file SHA256SUMS manifest |
| 35 | `refs/legacy-mg4xcontrol/work/iteration-09-cluster-bridge-hardening` | commit | `a392ef83d212cdc35ce1be3f83aa500fe9c1e626` | 2026-12-25 04:24:51 | docs(cluster-bridge): add iteration 9 audit, test, evide… |
| 36 | `refs/legacy-mg4xcontrol/work/iteration-09-cluster-bridge-hardening-2` | commit | `139f906a7b68592823f97c3576be46e6641226dc` | 2026-12-25 05:09:33 | fix(cluster-bridge): harden iteration 09 round 2 securit… |
| 37 | `refs/legacy-mg4xcontrol/work/iteration-09-cluster-bridge-hardening-3` | commit | `2535135944dc57fa56f714dd233456d516d82450` | 2026-12-25 05:26:35 | test(cluster-bridge): update versionCode assertion for r… |
| 38 | `refs/legacy-mg4xcontrol/work/phase10-device-integration` | commit | `2535135944dc57fa56f714dd233456d516d82450` | 2026-12-25 05:26:35 | test(cluster-bridge): update versionCode assertion for r… |
| 39 | `refs/legacy-mg4xcontrol/work/phase10-round2-companion` | commit | `ae16984d11ee562e8675c09c387727d3dec2bc62` | 2026-12-25 12:21:47 | feat(cluster-bridge): phase 10 round 2 companion transpo… |
| 40 | `refs/legacy-mg4xcontrol/work/phase11-a-ble-peripheral` | commit | `7351e95e2373d6f093a4fa01b1d7470c014ba5a2` | 2026-12-25 16:23:10 | Phase 11-A: BLE GATT server diagnostic prototype and com… |
| 41 | `refs/legacy-mg4xcontrol/work/phase11-ios-companion-mvp` | commit | `ae16984d11ee562e8675c09c387727d3dec2bc62` | 2026-12-25 12:21:47 | feat(cluster-bridge): phase 10 round 2 companion transpo… |
| 42 | `refs/legacy-mg4xcontrol/work/phase11.1-security-remediation` | commit | `ae16984d11ee562e8675c09c387727d3dec2bc62` | 2026-12-25 12:21:47 | feat(cluster-bridge): phase 10 round 2 companion transpo… |
| 43 | `refs/legacy-mg4xcontrol/work/phase11.2-verification` | commit | `ae16984d11ee562e8675c09c387727d3dec2bc62` | 2026-12-25 12:21:47 | feat(cluster-bridge): phase 10 round 2 companion transpo… |
| 44 | `refs/legacy-mg4xcontrol/work/phase11.3-remediation` | commit | `ae16984d11ee562e8675c09c387727d3dec2bc62` | 2026-12-25 12:21:47 | feat(cluster-bridge): phase 10 round 2 companion transpo… |
| 45 | `refs/legacy-mg4xcontrol/work/phase11.4-pairing-redesign` | commit | `ae16984d11ee562e8675c09c387727d3dec2bc62` | 2026-12-25 12:21:47 | feat(cluster-bridge): phase 10 round 2 companion transpo… |
| 46 | `refs/legacy-mg4xcontrol/work/v33-nav-companion` | commit | `c7d6b62284c0cb57ed0be9a171fe5cc254a193e5` | 2026-12-25 18:18:53 | chore(v33): record V33 git state and delivery hashes |
| 47 | `refs/legacy-mg4xcontrol/work/v34-device-link` | commit | `3cd38c05a0c452dfeac54d936893d3b3a9ab49a3` | 2026-12-25 18:40:23 | chore(v34): record V34 git state and delivery hashes |
| 48 | `refs/legacy-mg4xcontrol/work/v34-linkmap-round1` | commit | `0e2ce7edbf40c2e6ef9ada81cdccaefddc9129b5` | 2026-12-25 21:50:00 | V34 round1: add v34link core, Android prototype, tests, … |
| 49 | `refs/legacy-mg4xcontrol/work/voice-v21.2-hardening` | commit | `2af50ba2bcc773768095925f30620ba730e732e4` | 2026-12-23 22:38:06 | research(voice-lab): V21.2 separate-line X-ASR vs SenseV… |
| 50 | `refs/legacy-mg4xcontrol/work/wb-v29-projection-protocol` | commit | `b0786a718f0b64f13f418ab50c4a92ab830d8736` | 2026-12-24 03:45:34 | fix(projection): correct canonical header parser escaping |


---

## 2. 与任务书基线（01:40 快照口径）相比的引用变化

| 引用 | 任务书/基线时点值 | cutoff（02:14）值 | 变化 | 发生时间 | 记录位置 | 解释来源 |
|---|---|---|---|---|---|---|
| `refs/heads/main` | `e5c46de77e8b5d121790d1b9c49f9a15d457348b` | **`ae7369dcd34f1050005a3ea52f39023722464806`** | fast-forward ×2：`e5c46de → 3470727c → ae7369dc` | 01:50:58、02:10:24 | `.git/logs/HEAD`、`.git/logs/refs/heads/main` | 会话 38461952001249538（`raw/12` L429–L432、L471–L474） |
| `refs/heads/work/core-v0.2` | 不存在（01:33:06 新建） | `7a9fc0da37c87c5b62fc5a8733ef47cd5dc671cf` | 新增分支（基于 `e5c46de`）+6 提交 | 01:33:06 → 01:37:35 | `.git/logs/refs/heads/work/core-v0.2` | 会话 38461952001249538（`raw/12` L359–L360、L387–L388） |
| `refs/heads/work/source-unification` | `e5c46de77…`（= main） | **`ae7369dcd34f1050005a3ea52f39023722464806`** | `git branch -f` 二次前移：`e5c46de → 3470727c`（01:52:23），`3470727c → ae7369dc`（02:10:24） | 01:52:23、02:10:24 | `.git/logs/refs/heads/work/source-unification`（`branch: Reset to main`） | 会话 38461952001249538（L433、L471） |
| `refs/heads/work/launcher-v2-round2` | 不存在 | `3470727cfa5b691976ef459749c27adf5e878dee` | 新增分支（refs 49→50）；同时生成第二工作树 `../MG4X-Cockpit-v2-round2` | 02:06:16 | `.git/logs/refs/heads/work/launcher-v2-round2`（`branch: Created from 3470727`） | **会话 38461970002679042**（`git worktree add -b work/launcher-v2-round2 ../MG4X-Cockpit-v2-round2 3470727`） |
| `refs/heads/work/phase2.2-*`（5 个） | 见 §1 | 同 §1 | 无变化 | — | ref 文件 mtime 均为 2026-12-25 20:50–21:02 | — |
| `refs/legacy-*`（41 个，含 crashsentinel `91dbd411…`、legacy-appbridge `54829f2e…`、round5 `65152906…`） | 见 §1 | 同 §1 | 无变化（ref 文件 mtime 均 ≤ 2026-12-25；`logs/` 无新条目） | — | `find .git/logs -newermt '2026-12-26 00:00'` 仅命中 main / core-v0.2 / launcher-v2-round2 / source-unification / HEAD | — |

**仅从 reflog 时间线看，2026-12-26 00:00 之后发生过写入的引用只有 4 个**：`main`、`work/core-v0.2`、`work/source-unification`、`work/launcher-v2-round2`。ref 文件 mtime 与之一致（见 `raw/07`、`raw/14` 的 `stat` 输出）：
`refs/heads/main` 02:10:24.902、`refs/heads/work/source-unification` 02:10:24.997、`refs/heads/work/launcher-v2-round2` 02:06:16.498、`refs/heads/work/core-v0.2` 01:37:35.302。

---

## 3. `.git/logs/HEAD` 原文（关键窗口：行 28–40）

> 原文格式：`<old-sha> <new-sha> <identity> <epoch> +0800<TAB><action>`。以下为逐字摘录（`raw/02_reflog_HEAD_raw.txt` 第 28–38 行 + 02:10:24 追加行）：

```
e5c46de77e8b5d121790d1b9c49f9a15d457348b e5c46de77e8b5d121790d1b9c49f9a15d457348b MG4X Lab <mg4x-lab@local> 1798219986 +0800	checkout: moving from main to work/core-v0.2
e5c46de77e8b5d121790d1b9c49f9a15d457348b 1262663897490ac35fc6fc083d22c2f58eaef883 MG4X Local Checkpoint <mg4x-local@example.invalid> 1798219993 +0800	cherry-pick: test(core): add Cockpit Core V0.2 isolated prototype
1262663897490ac35fc6fc083d22c2f58eaef883 7591418772c583cbb2c421e8f7b84549258faf34 MG4X Local Checkpoint <mg4x-local@example.invalid> 1798219993 +0800	cherry-pick: test(ai-voice): add unified AI and voice prototype
7591418772c583cbb2c421e8f7b84549258faf34 419a6417c4382e4120aeafb5faa27cc80c1eec17 MG4X Local Checkpoint <mg4x-local@example.invalid> 1798219993 +0800	cherry-pick: test(data): add provenance-gated data adapters prototype
419a6417c4382e4120aeafb5faa27cc80c1eec17 2a80ad419b53f203019475326d6724076c445fbf MG4X Local Checkpoint <mg4x-local@example.invalid> 1798219994 +0800	cherry-pick: test(launcher): add Launcher and DP13 fallback prototype
2a80ad419b53f203019475326d6724076c445fbf c80149b5e3870accfade0e70ea0607ebe2a360ff MG4X Local Checkpoint <mg4x-local@example.invalid> 1798219994 +0800	cherry-pick: test(tools): add reproducible V0.2 test runner and read-only P0 scanner
c80149b5e3870accfade0e70ea0607ebe2a360ff e5c46de77e8b5d121790d1b9c49f9a15d457348b MG4X Lab <mg4x-lab@local> 1798219996 +0800	checkout: moving from work/core-v0.2 to main
e5c46de77e8b5d121790d1b9c49f9a15d457348b c80149b5e3870accfade0e70ea0607ebe2a360ff MG4X Lab <mg4x-lab@local> 1798220243 +0800	checkout: moving from main to work/core-v0.2
c80149b5e3870accfade0e70ea0607ebe2a360ff 7a9fc0da37c87c5b62fc5a8733ef47cd5dc671cf MG4X Local Checkpoint <mg4x-local@example.invalid> 1798220255 +0800	commit: chore(engineering): adapt V0.2 test runner and P0 read-only scanner to unified repo layout
7a9fc0da37c87c5b62fc5a8733ef47cd5dc671cf e5c46de77e8b5d121790d1b9c49f9a15d457348b MG4X Lab <mg4x-lab@local> 1798220373 +0800	checkout: moving from work/core-v0.2 to main
e5c46de77e8b5d121790d1b9c49f9a15d457348b 3470727cfa5b691976ef459749c27adf5e878dee MG4X Lab <mg4x-lab@local> 1798221058 +0800	commit: chore: summarize and plan current code; import remediation-007~009, P0 remediation delivery, V0.2 engineering prototypes and plans (100 snapshots)
3470727cfa5b691976ef459749c27adf5e878dee ae7369dcd34f1050005a3ea52f39023722464806 MG4X Lab <mg4x-lab@local> 1798222224 +0800	commit: chore(legacy): sync remediation-010, voice-012, Launcher V2 plan and portfolio overview (104 snapshots)
```

epoch → UTC+8 换算（Python `datetime.fromtimestamp(...,+08:00)` 核验）：

| epoch | UTC+8 | 事件 |
|---:|---|---|
| 1798219986 | 01:33:06 | checkout main → work/core-v0.2（新分支创建，`logs/refs/heads/work/core-v0.2` 第 1 行 `branch: Created from main`） |
| 1798219993 | 01:33:13 | cherry-pick ×3（1262663、7591418、419a641） |
| 1798219994 | 01:33:14 | cherry-pick ×2（2a80ad4、c80149b） |
| 1798219996 | 01:33:16 | checkout work/core-v0.2 → main |
| 1798220243 | 01:37:23 | checkout main → work/core-v0.2 |
| 1798220255 | 01:37:35 | commit `7a9fc0da…`（work/core-v0.2） |
| 1798220373 | 01:39:33 | checkout work/core-v0.2 → main |
| 1798221058 | 01:50:58 | commit `3470727c…`（main） |
| 1798221143 | 01:52:23 | `work/source-unification` reset 到 main（`3470727c`；`logs/refs/heads/work/source-unification`） |
| 1798221976 | 02:06:16 | `work/launcher-v2-round2` 由 `git worktree add -b` 创建于 `3470727` |
| 1798222224 | 02:10:24 | commit `ae7369dc…`（main），`work/source-unification` 同步 reset 到 main |

**`.git/logs/HEAD` 的连续性**：第 27 行（`466ffe0 → e5c46de`，epoch 1798213791 = 2026-12-25 23:49:51）之后，直到第 28 行（01:33:06）之间没有任何 HEAD 变动记录；01:33:06–02:10:24 的每一条 HEAD 移动都连续、首尾相接（new-sha 与下一条 old-sha 一致，除 cherry-pick 段）。**01:39:33 至 01:50:58 之间没有任何 HEAD 移动记录**——这与 E0 的「01:40:48 HEAD=7a9fc0da」读数不吻合（见 `UNKNOWN_AND_UNRESOLVED_ITEMS.md` U-03）。

---

## 4. 分支级 reflog 文件（`.git/logs/refs/heads/**`）

修改时间在 2026-12-26 的文件（`find .git/logs -type f -printf '%TY-%Tm-%Td %TH:%TM:%TS %s %p\n' | sort`，02:11 采集）：

| 文件 | 最后 mtime | 大小 | 关键内容 |
|---|---:|---:|---|
| `.git/logs/HEAD` | 02:10:24.904 | 8,063 → 8,3xx | 见 §3 |
| `.git/logs/refs/heads/main` | 02:10:24.908 | 2,151 | 末尾：`3470727c → ae7369dc`（commit，1798222224） |
| `.git/logs/refs/heads/work/core-v0.2` | 01:37:35.308 | 1,505 | `branch: Created from main` → 5×cherry-pick → `commit 7a9fc0da` |
| `.git/logs/refs/heads/work/source-unification` | 02:10:25.000 | 1,594 | `branch: Reset to main`（466ffe0→e5c46de）→（e5c46de→3470727c）→（3470727c→ae7369dc） |
| `.git/logs/refs/heads/work/launcher-v2-round2` | 02:06:16.504 | 154 | `branch: Created from 3470727`（identity 记录为 `MG4X Lab <mg4x-lab@local>`） |
| 其余 `.git/logs/refs/heads/work/phase2.2-*`（5 个） | 2026-12-25 20:50–21:02 | — | 自基线以来无新行 |

> `work/core-v0.2` 的 `branch: Created from main` 与 5 条 `cherry-pick`、1 条 `commit` 行，身份写作 `MG4X Local Checkpoint <mg4x-local@example.invalid>`——这是写者会话在命令行用 `git -c user.name=… -c user.email=…` 临时指定的值（`raw/12` L359、L387）。**该名字不是执行者身份的证明**，仅记录为事实。

---

## 5. 完整性检查（只读）

| 检查 | 命令（`GIT_OPTIONAL_LOCKS=0`） | 结果 |
|---|---|---|
| 引用可解析 | `git show-ref \| wc -l` | 49（01:51–02:05）→ 50（02:06:16 起） |
| 对象连通性 | `git fsck --connectivity-only --no-progress`（timeout 240 s，02:00 执行） | **exit=0**；仅报告 dangling 对象：`4cba3a73…`（commit）、`d3ccfd5e…`（commit）、`dcd7d618…`（commit）、`5a52098c…`（blob）。无 missing/corrupt 报告 |
| 对象库 | `git count-objects -v` | count=4240, in-pack=13168, packs=6, garbage=0 |
| remote | `git remote -v` | 空（0 个） |
| packed-refs | `stat .git/packed-refs` | 不存在（全部 loose refs） |
| 历史改写迹象 | `git merge-base --is-ancestor e5c46de main`、`git merge-base --is-ancestor 3470727c ae7369dc`、`git rev-list --count e5c46de..main` | 均 exit 0；count=2 → 纯 fast-forward，无改写 |

dangling 对象说明（合理推测，非结论）：`dcd7d618…` 是写者工作副本（`MG4X-MASTER-ENGINEERING-002/workspace/repo`）的 `work/core-v0.2` 旧 tip（`raw/12` L361 的输出里出现过 `dcd7d61 test(tools): …`）；`4cba3a73…`、`d3ccfd5e…` 疑为 amend/重写前的临时提交。它们不被任何 ref 引用，无 `dangling tag/tree` 之外的损坏提示。正式结论以 `git fsck` exit=0 为准。

---

## 6. 与任务书「A. Git 引用和提交调查」逐项对照

| 任务书要求 | 本报告对应内容 | 状态 |
|---|---|---|
| 只读记录全部本地 refs | §1（50 条全表） | ✅ |
| 记录 main、work/core-v0.2、legacy refs 完整 SHA | §1 第 1、2 行；legacy 41 条全部在 §1 | ✅（`refs/legacy-mg4x-appbridge-crashsentinel/feature/mg4x-crash-sentinel-v1` = `91dbd41118e54dc0c3fb706395622184e315c915` 未变） |
| 核实 `7a9fc0da` 完整元数据/父提交/提交时间 | `COMMIT_7A9FC0DA_FORENSIC_REPORT.md` | ✅ |
| 核实其与 main 的祖先关系及文件变更清单 | 同上（`is-ancestor of main` = exit 1；merge-base=`e5c46de`；35 files/+2192；3 files/+24 −6 vs parent） | ✅ |
| 记录 reflog 中相关操作的完整上下文 | §3（原文 + epoch 换算）、§4 | ✅ |
| 检查其他异常提交、引用移动或分支变化 | §2（仅 4 个引用在 00:00 后有写入；无其他 ref 移动）；`ae7369dc` 见 `MAIN_BASELINE_INTEGRITY_REPORT.md` | ✅（2 个额外提交 `3470727c`、`ae7369dc` 均由同一写者会话产生，见 `EXECUTION_SOURCE_TRACE.md`） |

---

## 7. Post-cutoff 追加（`raw/16_post_cutoff_state_0217.txt`，采集 02:17:54–02:21:35）

主证据 cutoff（02:14）之后，只读复核（`GIT_OPTIONAL_LOCKS=0`）发现仓库被写者会话继续推进了一个提交：

| 项 | cutoff（02:13:51） | post-cutoff（02:21:35） |
|---|---|---|
| `refs/heads/main` | `ae7369dcd34f1050005a3ea52f39023722464806` | **`074f58e047bf6a78107ae27e39a9352bf2206147`** |
| `refs/heads/work/source-unification` | `ae7369dc…` | **`074f58e0…`**（02:17:54 再次 `branch -f`） |
| `refs/heads/work/core-v0.2` | `7a9fc0da…` | `7a9fc0da…`（未变） |
| `refs/heads/work/launcher-v2-round2` | `3470727c…` | `3470727c…`（未变） |
| refs 总数 | 50 | 50 |
| HEAD reflog 末行 | `ae7369d` @ 02:10:24 | `ae7369d → 074f58e` commit @ **02:17:54**（epoch 1798222674；`chore(legacy): sync voice-013 copilot integration branch and delivery (106 snapshots)`） |
| 工作树 | 3 M + 2 ??（voice-013 导入中） | `git status --porcelain` = 0 行（已被第 4 次提交收编） |
| worktree list | 2 棵 | 2 棵：`MG4X-Cockpit` → `074f58e [main]`；`MG4X-Cockpit-v2-round2` → `3470727 [work/launcher-v2-round2]` |

`074f58e0` 对象字段（`raw/16`）：tree `41f1cd586b591bf1369274e171e2ad9e436201a7`，parent `ae7369dcd34f1050005a3ea52f39023722464806`，author/committer `MG4X Lab <mg4x-lab@local>` 1798222674 +0800 = 2026-12-26 02:17:54；`326 files changed, 49616 insertions(+), 24 deletions(-)`；`git rev-list --count e5c46de..main` = **3**。
来源：写者会话 38461952001249538 的 L479–L484 命令（`raw/15`：导入 voice-013 两份快照、改 7 文档、后台 `git add -A` + commit「106 snapshots」+ `git branch -f work/source-unification main`），trajectory 截获时（02:16–02:17）只返回了后台任务 ID，落盘结果见 `raw/16`。

**影响**：`main` 相对任务书基线已漂移 3 个提交（`e5c46de → 3470727c → ae7369dc → 074f58e0`），仍全部为 fast-forward，无历史改写；`git fsck --connectivity-only` 结论（exit 0）未受影响（未在 074f58e0 后重跑，因 fsck 只读但耗时长；对象完整性可由线性 parent 链与正常 `git log`/`cat-file` 印证）。
