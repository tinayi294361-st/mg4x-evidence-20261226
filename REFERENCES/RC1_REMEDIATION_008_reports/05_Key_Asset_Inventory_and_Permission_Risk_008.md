# E. 密钥资产清单与权限风险报告

- 审计时间：2026-12-26 00:27–00:33（UTC+8）；仅元数据/ACL/脚本引用审计。
- 对象：`C:\Users\29436\MG4-APK-Injector\certs\keys`、`C:\Users\29436\MG4-APK-Injector\pki` 及现场相关脚本。
- 证据：`29_certs_metadata.txt`、`30_acl_evidence.json`、`01_field_top_metadata.json`、`02_core_hashes.txt`、`34_proxy_server_field_snapshot.py`（现场旧版源码，只读）。完整路径：`RC1_REMEDIATION_008/evidence/windows_readonly/snapshot_20261226_002707/`。
- **执行红线遵守情况**：未打开/读取 `.key.pem`、`_secrets.json`、`_recovery.json` 的内容；未计算其 SHA-256；未导出、复制、删除、替换、轮换；未修改证书/TLS 配置。以下用途来自文件名与 `certs\recover_keys.py`、`certs\sign_leaf.py`、`proxy_server.py` 的源码注释/常量（仅阅读脚本文本），**不代表独立验证过密钥内容、有效性或当前是否被实际使用**。

## 1. 资产清单

> 共同 ACL（继承）：`YI\29436:(F)`、`BUILTIN\Administrators:(F)`、`NT AUTHORITY\SYSTEM:(F)`、`YI\CodexSandboxUsers:(M)`（成员 `YI\CodexSandboxOffline`、`YI\CodexSandboxOnline`）、未知 SID `S-1-5-21-1747393165-3851474344-2974873486-1957477849:(M)`；Owner `BUILTIN\Administrators`；`AreAccessRulesProtected=False`。

| 资产编号 | 路径（相对 `C:\Users\29436\MG4-APK-Injector\`） | 类型/大小/时间戳（仅元数据） | 用途（证据与确定性） | 所属主体/访问权限 | 依赖关系 | 暴露风险 | 建议处置方式（待授权，不在 008 执行） |
|---|---|---|---|---|---|---|---|
| K-01 | `certs\keys\EM_DV_TLS_CA___G3B__aaa.key.pem` | 明文 PEM 私钥；306 B；mtime 2026-11-10 08:05:20；ctime 2026-12-21 20:55:22.093 | eMudhra 中间 CA 弱密钥还原物，供 `sign_leaf.py` 签发 TLS 叶子证书（脚本注释/文件名推断，**未验证内容/有效性**） | Owner Administrators；继承 ACL 如上（含 Sandbox/未知 SID Modify） | `certs\recover_keys.py` → `certs\sign_leaf.py`；运行时代理不直接引用 | **HIGH**：明文 CA 私钥 + 宽 Modify ACL + 外部 SSH 可写 | 授权后由密钥管理员确认有效性→封存/迁移受控密钥库或销毁；先移除 Sandbox/未知 SID 访问，启用审计；若曾暴露则评估 TLS 证书轮换 |
| K-02 | `certs\keys\EM_DV_TLS_CA___G3C__aaa.key.pem` | 同上 | 同上 | 同上 | 同上 | HIGH | 同上 |
| K-03 | `certs\keys\EM_EV_TLS_CA___G3B__aaa.key.pem` | 同上 | 同上 | 同上 | 同上 | HIGH | 同上 |
| K-04 | `certs\keys\EM_EV_TLS_CA___G3C__aaa.key.pem` | 同上 | 同上 | 同上 | 同上 | HIGH | 同上 |
| K-05 | `certs\keys\EM_OV_CS_CA___G3B__aaa.key.pem` | 同上 | 同上 | 同上 | 同上 | HIGH | 同上 |
| K-06 | `certs\keys\EM_OV_CS_CA___G3C__aaa.key.pem` | 同上 | 同上 | 同上 | 同上 | HIGH | 同上 |
| K-07 | `certs\keys\EM_OV_TLS_CA___G3B__aaa.key.pem` | 同上 | 同上；`sign_leaf.py` 注释中声明选用 `EM_OV_TLS_CA___G3C__aaa` 签发叶子（**未实际执行验证**） | 同上 | 同上 | HIGH | 同上 |
| K-08 | `certs\keys\EM_OV_TLS_CA___G3C__aaa.key.pem` | 同上 | 同上；`sign_leaf.py` 注释声明选用的签发中间 CA 私钥 | 同上 | 同上 | HIGH | 同上 |
| K-09 | `certs\keys\_secrets.json` | JSON（内容未读取）；1,307 B；mtime 2026-11-10 08:05:20；ctime 2026-12-21 20:55:22.114 | `recover_keys.py` 常量/注释将其作为还原结果输出文件（含敏感密钥材料，具体字段结构未读取） | 同上 | `certs\recover_keys.py`；可能被 `sign_leaf.py` 读取（脚本引用） | **CRITICAL**：可能明文聚合多个私钥参数 + 宽 ACL | 视同私钥材料封存；授权后迁移到受控保险库或安全销毁；禁止随脚本/目录分发 |
| K-10 | `certs\keys\_recovery.json` | JSON（内容未读取）；5,682 B；mtime 2026-11-10 08:05:20；ctime 2026-12-21 20:55:22.112 | `recover_keys.py` 脚本注释声明记录每个 SPKI 的 `d` 值与命中证书名（仅注释证据，未验证内容） | 同上 | `certs\recover_keys.py` 输出 | **CRITICAL**：若注释属实则直接包含私钥标量 + 证书映射 | 视同私钥材料封存/迁移；授权后评估销毁；限制访问并审计 |
| K-11（新发现） | `pki\leaf.key.pem` | 明文 PEM 私钥；1,708 B；mtime 2026-11-10 08:05:20 | 活跃 HTTPS 注入器 TLS 叶子私钥；`proxy_server.py` 的 `KEY_PATH` 直接引用（源码证据） | Owner Administrators；`pki` 目录与文件继承同宽 ACL（含 Sandbox/未知 SID Modify） | `proxy_server.py`（HTTPS 监听 `192.168.137.1:443`）；`sign_leaf.py` 输出 | **CRITICAL**：当前服务在用明文私钥，能否读/替换影响 TLS 身份；未在 006/007 清单单列 | 授权后先以受控方式收紧 ACL（保留 SYSTEM/Administrators/专用服务身份），再将私钥迁入 DPAPI/受控存储/硬件密钥库；评估重签并轮换 TLS 叶证书；保留审计与回滚 |
| K-12（关联） | `pki\chain.pem` | PEM 证书链（公开证书，非私钥）；5,143 B；mtime 2026-11-10 08:05:20 | `proxy_server.py` 的 `CHAIN_PATH` 引用，与 K-11 配套 | 同上宽 ACL | `proxy_server.py`；`sign_leaf.py` 输出 | HIGH（完整性风险：可被宽 ACL 主体替换造成信任链替换） | 随 K-11 一并收紧 ACL；核对证书链/叶证书指纹；纳入文件完整性基线 |

补充资产说明：
- `certs\keys` 目录本身及 `pki` 目录 ACL 同样继承上述宽权限；保护文件前必须先处理目录继承。
- 8 个 `.key.pem` 文件大小完全一致（306 B）、mtime 完全一致（2026-11-10 08:05:20），ctime 集中在 2026-12-21 20:55:22.093–.110（复制/解包进入现场时间），与“批处理还原后复制到现场”的模式一致，但具体来源主机/生成时间 **UNKNOWN**。

## 2. 用途与依赖确认（仅代码文本证据）

1. `certs\recover_keys.py`（现场脚本，只读）注释/常量表明：用于还原 eMudhra 2025-04-30 KGC 缺陷影响的 8 张弱密钥中间证书的 ECDSA P-384 私钥，输出 `certs\keys\_recovery.json`（每个 SPKI 的 d 值与命中证书名）与 `certs\keys\_secrets.json`，生成 `certs\keys\<CA名>.key.pem`。
2. `certs\sign_leaf.py`（现场脚本，只读）注释/常量表明：读取还原出的中间 CA 私钥签发叶子证书，输出 `pki\chain.pem` 与 `pki\leaf.key.pem`，设计为覆盖车机时钟误差 ±1 年，并选用 `EM_OV_TLS_CA___G3C__aaa`。
3. `proxy_server.py`（旧版，只读快照）第 34–35 行引用 `pki/chain.pem` 与 `pki/leaf.key.pem`，用于 `https://192.168.137.1:443` 的 TLS 上下文；该文件同时在 265 行设置 `ssl.CERT_NONE`（上游 TLS 校验关闭），这是独立的历史安全缺陷。未发现 `proxy_server.py` 直接读取 `certs\keys`。
4. 在 `MG4-APK-Injector`、用户 `Documents`、`Desktop`、`Downloads` 按文件名检索，未发现 `certs\keys` / `pki` 密钥副本；**其他目录、卷影副本、历史备份、云端/压缩包副本未搜索 → UNKNOWN**。
5. `_secrets.json` 与 `_recovery.json` 的字段结构、是否包含同一私钥材料、是否被外部脚本引用均未打开验证；依赖关系仅限已发现脚本与常量引用，**不是全系统/CI 的穷尽证明**。

## 3. 权限与暴露风险

| 风险 | 证据 | 影响 | 状态 |
|---|---|---|---|
| 明文 CA 私钥与私钥恢复材料 | K-01–K-10 均为可读文本文件，非 HSM/DPAPI/加密容器，且未设置单独 ACL | 未授权主体可读取并伪造 TLS 证书链/签名；若材料泄漏可离线恢复 | **OPEN（FAIL）** |
| 活跃 TLS 叶子私钥置于宽 ACL 目录 | K-11 被 `proxy_server.py` 直接使用；`pki` 继承 `CodexSandboxUsers:(M)` 与未知 SID `(M)` | 任意 Sandbox 进程/未知主体可读取或替换当前服务证书/私钥，实施 TLS 中间人或造成服务身份伪造 | **OPEN（FAIL）** |
| 继承未禁用 | `AreAccessRulesProtected=False`，目录/文件均 `Inherited=True` | 单文件收紧会被继承覆盖；需目录级重建 ACL（授权后） | **OPEN** |
| 未解析 SID 拥有 Modify | `S-1-5-21-1747393165-3851474344-2974873486-1957477849` 无法解析名称 | 无法确认归属/是否仍有效；按高风险主体处理 | **OPEN / UNKNOWN** |
| 备份管理缺失 | 未发现副本清单/备份管理记录；现场目录内已有 `_secrets` 与 `_recovery` 两份聚合文件；是否存在其他副本未知 | 处置时可能遗漏副本，无法保证彻底封存/轮换 | **UNKNOWN** |
| 与现场外部写路径叠加 | SSH 会话以 `29436`（FullControl）修改规则/APK，Sandbox 组另有 Modify；无文件访问审计（Security 4663/4656 未采集） | 无法证明密钥此前未被读取/复制；也无法阻止后续替换 | **FAIL / 日志覆盖不足** |
| 密钥来源/有效性未验证 | 本轮禁止读取密钥内容；仅脚本注释声明为弱密钥还原物 | 不能断言这些密钥是否仍然有效、是否已用于实际签名、是否已被吊销；需授权管理员在受控环境验证 | **NOT_TESTED** |

## 4. 建议处置路线（仅设计，008 不执行）

按授权顺序（对应 J 报告 P1）：

1. **立即保护（只读封存）**：由授权密钥管理员在独立工位/受控主机上对 K-01–K-12 做完整性封存与清单（记录路径、大小、ACL、哈希、证书链指纹；哈希计算由密钥管理员在受控环境执行，不在 008 执行）。
2. **权限收敛**：先备份 ACL/证书使用说明，再由管理员禁用继承并为现场目录、`certs`、`certs\keys`、`pki` 重建最小权限 ACL：移除 `CodexSandboxUsers` 与未知 SID；仅保留 `SYSTEM`、`Administrators` 与专用服务身份（若必须本地运行）。同步限制 `MG4APKProxy` 的写权限与交互式登录。
3. **访问路径阻断**：限制/撤销 `muse` 节点对 29436 的 SSH 公钥访问及 Tailscale ACL 现场可达性（需单独授权），避免处置后被外部会话再次覆盖。
4. **存储迁移/轮换评估**：将 K-11/K-12 迁移到受控密钥存储（DPAPI/受保护密钥库或硬件），并在确认旧证书暴露范围后由管理员评估重签/轮换 TLS 叶证书与相关 CA 材料；不将还原出的中间 CA 密钥用于任何新的生产签名。
5. **历史暴露调查**：在启用安全日志/EDR 后回溯密钥目录访问记录；当前日志缺失，历史是否被读取为 **UNKNOWN**。
6. **销毁/留档决策**：仅由授权密钥管理员在双人复核下决定保留封存或安全销毁，并留存审计记录；008 不删除、不替换。

**E 项结论：密钥资产元数据/ACL 清单与依赖审计 **PASS**（仅元数据，未读取内容）；用途确认 **PARTIAL（脚本引用证据，未验证内容）**；明文密钥 + 宽 ACL 治理 **FAIL / OPEN（高风险）**；处置、轮换、删除均 **NOT_TESTED（按要求未执行）**；未发现副本的备份覆盖范围 **UNKNOWN**。**