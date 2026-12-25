# MG4X-MASTER-ENGINEERING-002 / E0-02 ~ E0-06 只读交付包

本目录是执行版 A 下 **E0-02 至 E0-06 唯一授权范围**的只读文档与证据交付。未修改任何代码或仓库，未进入 E1–E7，P0/PR/P6 冻结条件全部保持。

## 交付物

| 文件 | 内容 | 关键结论/状态 |
|---|---|---|
| `DSH_INDEPENDENT_REVIEW_HANDOFF.md` | DSH 独立审查交接材料（E0-02）：范围、边界、六项核心审查问题、输入索引、只读复核方式、结论/证据分级约定、基线异常告知 | 交接材料已备；DSH 交付物未到，**BLOCKED / WAITING_FOR_DELIVERY** |
| `DSH_DELIVERABLE_REGISTER.csv` | DSH 七份交付物接收登记表（E0-02） | 7 行空白占位，全部 `WAITING_FOR_DELIVERY`；**不代签、不预判、不预设文件名** |
| `P0_01_ENTRY_BYPASS_EVIDENCE_LEDGER.md` / `.csv` | P0-01 全部 OPEN_APP 入口与旁路证据台账（E0-03） | **47 行**（既有 38 + 新增 9：CrashSentinel 5 个直调点、stage4/5 4 个入口调用点），全部 `FAIL`；P0-01 **OPEN**；动态 `NOT_TESTED`；DSH 独立复核 `BLOCKED` |
| `P0_02_GIT_SIGNING_ASSET_LEDGER.md` / `.csv` | P0-02 历史 Git 对象及签名资产证据台账（E0-04） | **19 行**，仅 Git 元数据、未读密钥内容；legacy ref 保持含 `signing/appbridge-release.p12`（blob `3507a4f7...`，2702 B）的 commit 可达；远端 `fafbad82`/`40b2ddd` 本地缺失、无 remote → **BLOCKED**；差异来源 **UNKNOWN**；P0-02 **OPEN** |
| `PR_ADMISSION_MATRIX.md` / `.csv` | PR #1/#2/#3 准入矩阵（E0-05） | 22 条判据；**PR #1 HOLD（等待独立审查）**；**PR #2/#3 禁止合并**；不批准任何合并；合并后复验 `NOT_TESTED` |
| `GATE_LEDGER.md` | 工程阶段门禁、未验证能力、阻塞项与基线异常（E0-06） | G0 **FAIL（未满足）**；G1–G6 **BLOCKED**；E1–E7 **未授权**；旧 P6 暂停、新 P6（E6）未开始 |
| `GATE_BLOCKER_MATRIX.csv` | 8 个阶段门禁 + BLK-01..25（33 行） | BLOCKED 17、FAIL 4、NOT_TESTED 2、UNKNOWN 2（主标签） |
| `UNVERIFIED_CAPABILITIES.csv` | 19 项未验证/未测试/阻塞能力 | 全部不得以 JVM/构建成功冒充通过；证据等级逐项标注 |
| `E0_EVIDENCE_SNAPSHOT.json` | 只读扫描与 Git 元数据快照 | 含外部并发观测说明；`secret_content_read_or_printed=false` |
| `EXECUTION_RECORD.md` | 执行记录、未完成项、阻塞原因、合规声明 | 含正式仓库外部并发写入异常时间线 |
| `DELIVERY_MANIFEST.csv` | 新增文件清单与 SHA-256 | 由最终文件生成 |
| `SHA256SUMS.txt` | 本目录全部新增文件（不含本清单自身）的 SHA-256 | 生成后校验全 OK |

## 当前状态（全部维持）

- **DSH 七份独立审查交付物未到**：保持等待，不代签、不预判、不申请工程阶段放行。
- **P0-01 OPEN / FAIL**；**P0-02 OPEN / FAIL**。
- **PR #1 HOLD**（等待独立审查）；**PR #2/#3 禁止合并**。
- **旧 P6 暂停**；E1–E7 未授权、不得启动；WorkBuddy 继续暂停正式代码修改。
- E0 未修改正式仓库；但观测到**外部并发写入异常**（reflog 显示 01:33–01:39 外部在 `work/core-v0.2` 上 cherry-pick/commit `7a9fc0da...`；01:40:54 `refs/heads/main` 仍 `e5c46de77...`，工作树有 2 M + 9 untracked）。详见 `EXECUTION_RECORD.md` 第 5 节与 `P0_02_GIT_SIGNING_ASSET_LEDGER.md` 第 5 节；请用户/Muse/DSH 查明，本 E0 不清理/不回退/不归因；后续审查应固定 `refs/heads/main=e5c46de77...` 的 commit 对象。

## 校验方式

```bash
cd /home/user/Doubao/chats/38461911638377730/MG4X-MASTER-ENGINEERING-002/next/E0
sha256sum -c SHA256SUMS.txt
```

> 本目录为只读证据/文档交付，不构成代码修改授权、PR 合并批准、P0 关闭、独立审查结论、P6 恢复或发布/上车许可。