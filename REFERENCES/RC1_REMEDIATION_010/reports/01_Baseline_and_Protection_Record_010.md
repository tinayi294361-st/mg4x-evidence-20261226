# 010 基线与保护记录

- 记录时间：2026-12-26（UTC+8）
- 记录位置：`RC1_REMEDIATION_010/logs/01_baseline.log`
- 结论：**PASS（基线保护）**

## 1. 固定基线复核

| 对象 | 复核值 | 状态 |
|---|---|---|
| RC1 tag | `v2.0.0-rc1` → `c591455aeb0f6362a4360c93101017e9e83bb735` | PASS（未修改） |
| RC1 APK | `bf2c7fe9db3b6d8e4a67f8967f8c59612029534a8b51b3f9b625b1692dd4f1e6` | PASS（未修改） |
| 005 | `d2d496c62e7e53bcc60aa769e40d3b454fa8e366` | PASS（未修改） |
| 006 | `d834abc3911d11b6b1ef07b07285720f7cc302ba` | PASS（未修改） |
| 007 | `86073c09401e4bbe814446228aab24a7a438d6fa` | PASS（未修改） |
| 008 | `2912dd9859d7df395e2cdb593101e3c922fc46c5` | PASS（未修改） |
| 009 | `8bf1158940279ab49d2ab1c9afd22c3c95bbeeae` | PASS（未修改） |
| 009 证据包 | `RC1_REMEDIATION_009_Evidence.zip` SHA-256 `cd93de0bc560a1b6234b32b2fa841a5bf090b17a333493ffcba6d87965578e46` | PASS（与用户复核值一致） |
| 009 工作树 | `/home/user/.../MG4X-NavVoice-Lab-wt/remediation009` | PASS（clean，未修改） |

## 2. 010 独立分支与工作树

| 分支 | HEAD | 工作树 | 状态 |
|---|---|---|---|
| `feature/rc1-remediation-010` | `8bf1158940279ab49d2ab1c9afd22c3c95bbeeae`（与 009 相同，未新增提交） | `MG4X-NavVoice-Lab-wt/remediation010` | clean；未修改生产代码 |
| `feature/rc1-remediation-010-code-residuals` | `bb222b80bbc76429efd1296d6597e374cfde423f`（`53997a0` + `bb222b8`） | `MG4X-NavVoice-Lab-wt/remediation010-code-residuals` | clean；仅代码残余修复与测试，未合并 |

- 010 工作目录：`/home/user/Doubao/chats/38461947471314178/RC1_REMEDIATION_010/`
  - `reports/`：010 报告
  - `logs/`：基线、测试、代码审查日志
  - `evidence/`：独立审查包、测试输出、证据清单
  - `tools/`：只读调查/整理工具（如有）
  - `patches/`：010 代码残余补丁
- 未修改任何 005–009 分支，未合并任何修复分支，未生成 RC4，未发布 APK。

## 3. 原代码 / 009 代码独立对照包（用户“导入原代码跟代码”）

位置：`/home/user/Doubao/chats/38461947471314178/MG4X_RC1_vs_009_code/`

| 路径 | 内容 | 校验 |
|---|---|---|
| `rc1_original/` | `git archive v2.0.0-rc1` 导出（249 文件） | 见 `SHA256SUMS_RC1_009.txt` |
| `remediation_009/` | `git archive 8bf1158...` 导出（289 文件） | 见 `SHA256SUMS_RC1_009.txt` |
| `diff_RC1_to_009.patch` | RC1 → 009 `--binary` diff，578,998B | SHA-256 `46edff2a8092fa718217d2c7898da02772ad405e24e79a8af0fb9b817e005c23` |
| `history/MG4X_RC1_005_009.bundle` | 保留 RC1 tag + 005–009 历史的 Git bundle，93,019,180B | SHA-256 `fcc2cc92cee150c8de92fde0913be6dcdf25a12cb9b2a15940353d4368bf6fff`；`git bundle verify` 通过 |
| `SHA256SUMS_RC1_009.txt` | 540 个包内文件哈希清单（两棵树 538 文件 + diff + bundle） | SHA-256 `a0ad7f5e02e1afbef2c38f17fa457de422e6b9ff27523200481988e44543e54b` |
| `README.md` | 对照包说明 | SHA-256 `e8eceb50d5d681264062729931004d195ebbe3ef8fc706dd46c421bbdde521d5` |

- 对照包由 `git archive`/`git diff`/`git bundle` 只读生成；未修改仓库分支、未改工作树、未包含未提交文件或任何现场/测试私钥。
- 对 `SHA256SUMS_RC1_009.txt` 可用 `cd MG4X_RC1_vs_009_code && sha256sum -c SHA256SUMS_RC1_009.txt` 复核（清单不包含 README 与清单自身）。
- 010 代码残余补丁：`RC1_REMEDIATION_010/patches/010_code_residuals.patch`（71,594B，SHA-256 `e2846d853a9b672b011b39b092311da05d069a4027b986e4e73a2ea9ed102c85`）。

## 4. 010 禁止操作复核

本阶段实际执行范围均为只读 Git/文件操作、独立目录写入、Linux VM 单元测试、文档整理与证据打包；**未执行**：

- Windows 现场目录、`proxy_server.py`、`store_rules.json`、ACL、计划任务、服务、进程的任何写操作；
- SSH 配置修改、公钥撤销、muse 节点隔离/删除、Tailscale 修改；
- 私钥读取、导出、复制、内容哈希、删除、替换、轮换或 TLS 配置修改；
- 生产 HSM/KMS 接入、生产 WORM 写入、生产签名密钥配置；
- APK 发布、RC4 生成、RC2/RC3 测试、ARM64 测试、MG4X 8155P 实车测试或车辆控制。