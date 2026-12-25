# F. TLS 私钥资产清单与权限风险报告

- 生成时间：2026-12-26（UTC+8）
- 调查边界：**仅元数据/ACL/公开代码引用审计**。未读取、导出、复制、删除、替换或轮换任何私钥；未运行 `openssl` 私钥内容检查；未计算任何私钥/秘密文件 SHA-256；未修改 TLS 配置。
- 证据：`46_secret_assets_metadata.json`（41 条文件元数据）、`04_acl_records.json`、`47_secret_backup_filename_search.json`、`52_icacls_admin_authorized_keys.txt`、`51_proxy_server_static_scan.txt`、`55_proxy_server_snapshot.py`、`evidence/analysis/secret_asset_inventory_009.json`。
- 公钥证书文件（`pki\chain.pem`）也未读取内容；仅元数据/ACL。`_secrets.json`、`_recovery.json` 未读取内容。

## 1. 资产总览

| 指标 | 数量 | 说明 |
|---|---:|---|
| 私钥文件（`.key.pem`） | **9** | 1 个活跃 TLS 叶子私钥 `pki\leaf.key.pem` + 8 个 `certs\keys\EM_*__aaa.key.pem` |
| 秘密/恢复 JSON | **2** | `_secrets.json`（1,307B）、`_recovery.json`（5,682B） |
| 公共证书链 | 1 | `pki\chain.pem`（5,143B，非私钥） |
| 资产记录总数 | **12** | KEY-009-001..012 |
| 风险分级 | P0=1；P1（次级 P2）=10；P2=1 | 见下表 |
| 私钥内容读取/哈希 | **0** | `NOT_COMPUTED_POLICY` |
| 密钥处置/轮换 | **未执行** | 按要求禁止 |

**统一 ACL（`FIELD` = `C:\Users\29436\MG4-APK-Injector`）**：
- `FIELD`、`FIELD\certs`、`FIELD\certs\keys`、`FIELD\pki`、`FIELD\pki\leaf.key.pem`、`FIELD\pki\chain.pem`（owner `BUILTIN\Administrators`，继承开启）：
  - `YI\CodexSandboxUsers`：`Modify, Synchronize`（inherited）
  - 未知 SID `S-1-5-21-1747393165-3851474344-2974873486-1957477849`：`Modify, Synchronize`（inherited）
  - `BUILTIN\Administrators`：`FullControl`
  - `NT AUTHORITY\SYSTEM`：`FullControl`
  - `YI\29436`：`FullControl`
- 8 个 `certs\keys\*.key.pem` 单文件 ACL 未逐文件单独查询；按目录 `certs\keys` 的继承 ACL 记录（`04_acl_records.json` 捕获目录级 ACL）。
- 所有文件 Owner 均为 `BUILTIN\Administrators`，继承未禁用；**Owner 不是实际写入/使用主体**。

## 2. 资产清单（KEY-009-001..012）

> 目录均为 `C:\Users\29436\MG4-APK-Injector\` 下相对路径；mtime 均为 `2026-11-10 08:05:20.000`；size 取 `46_secret_assets_metadata.json`。

| 资产编号 | 路径 | 类型 | 大小(B) | 所属目录 | 用途/所属服务 | 活跃私钥 | 备份/恢复依赖 | 权限/暴露风险 | 建议处置 |
|---|---|---|---:|---|---|---|---|---|---|---|
| KEY-009-001 | `pki\leaf.key.pem` | PEM private key（未读） | 1,708 | `pki` | **活跃 TLS 私钥**：`proxy_server.py:35 KEY_PATH`；服务 `MG4APKProxy` / python PID 43988，监听 `192.168.137.1:443` | **YES**（服务启动加载；未验证内容） | `UNKNOWN`（同目录 `_recovery.json`；47 非递归无命中；全盘 NOT_TESTED） | **P0**：明文私钥 + 宽 Modify ACL（Sandbox/未知 SID）；可被读/替换 → TLS 身份滥用/中间人 | 后续授权：收窄 ACL 到专用服务账户/SYSTEM/Admin；迁移 DPAPI/CNG/HSM 保护；按流程重签证书并审计副本；本阶段不动 |
| KEY-009-002 | `certs\keys\EM_DV_TLS_CA___G3B__aaa.key.pem` | PEM private key（未读） | 306 | `certs\keys` | UNKNOWN（命名似 DV TLS CA G3B 测试/弱密钥材料；现场 `proxy_server.py` 未引用；`certs\sign_leaf.py`/`recover_keys.py` 同目录，内容未读） | UNKNOWN（非当前 proxy TLS） | UNKNOWN（`_recovery.json` 5682B 未读；47 无命中；全盘 NOT_TESTED） | P1（次级 P2）：明文 + 宽 Modify ACL + 用途/责任人/生命周期未确认 | 纳入资产责任人确认；确认是否仅测试夹具；后续授权收窄 ACL/隔离保管；不读取/不轮换/不删除 |
| KEY-009-003 | `certs\keys\EM_DV_TLS_CA___G3C__aaa.key.pem` | 同上 | 306 | `certs\keys` | UNKNOWN | UNKNOWN | UNKNOWN | P1（次级 P2） | 同上 |
| KEY-009-004 | `certs\keys\EM_EV_TLS_CA___G3B__aaa.key.pem` | 同上 | 306 | `certs\keys` | UNKNOWN | UNKNOWN | UNKNOWN | P1（次级 P2） | 同上 |
| KEY-009-005 | `certs\keys\EM_EV_TLS_CA___G3C__aaa.key.pem` | 同上 | 306 | `certs\keys` | UNKNOWN | UNKNOWN | UNKNOWN | P1（次级 P2） | 同上 |
| KEY-009-006 | `certs\keys\EM_OV_CS_CA___G3B__aaa.key.pem` | 同上 | 306 | `certs\keys` | UNKNOWN | UNKNOWN | UNKNOWN | P1（次级 P2） | 同上 |
| KEY-009-007 | `certs\keys\EM_OV_CS_CA___G3C__aaa.key.pem` | 同上 | 306 | `certs\keys` | UNKNOWN | UNKNOWN | UNKNOWN | P1（次级 P2） | 同上 |
| KEY-009-008 | `certs\keys\EM_OV_TLS_CA___G3B__aaa.key.pem` | 同上 | 306 | `certs\keys` | UNKNOWN | UNKNOWN | UNKNOWN | P1（次级 P2） | 同上 |
| KEY-009-009 | `certs\keys\EM_OV_TLS_CA___G3C__aaa.key.pem` | 同上 | 306 | `certs\keys` | UNKNOWN | UNKNOWN | UNKNOWN | P1（次级 P2） | 同上 |
| KEY-009-010 | `certs\keys\_secrets.json` | JSON 秘密容器（未读） | 1,307 | `certs\keys` | UNKNOWN（文件名提示含秘密；未读；无服务/仓库/CI 引用发现） | N/A | UNKNOWN | P1（次级 P2）：宽 Modify ACL，秘密用途/责任人未确认 | 后续授权受控脱敏审查 + 收窄 ACL；本阶段不读/不复制/不删除 |
| KEY-009-011 | `certs\keys\_recovery.json` | JSON 恢复/元数据（未读） | 5,682 | `certs\keys` | UNKNOWN（文件名提示恢复材料；无服务/仓库/CI 引用；与 `recover_keys.py`/`sign_leaf.py` 同目录但内容未读） | N/A | UNKNOWN（可能参与恢复；未读） | P1（次级 P2）：宽 Modify ACL，可能含恢复/密钥元数据，责任主体未确认 | 纳入恢复流程审查；后续授权确认内容/责任人并收窄 ACL；本阶段不读/不改 |
| KEY-009-012 | `pki\chain.pem` | PEM 公共证书链（未读；非私钥） | 5,143 | `pki` | 活跃 TLS 链：`proxy_server.py:34 CHAIN_PATH` | N/A（公钥证书链） | UNKNOWN | P2：本身不泄露私钥，但宽 ACL 可被改写破坏/替换身份链 | 纳入 ACL 收窄与完整性监控；后续授权读取公共证书做有效期/主体核验 |

**字段补充说明**：
- **所属目录**：001、012 为 `pki`；002–011 为 `certs\keys`（都在 `FIELD` 内）。
- **代码/CI 引用位置**：现场 `proxy_server.py:34-35`（`CHAIN_PATH`/`KEY_PATH`）；仓库 `release-pipeline/injector/proxy_server.py:34-35` 同引用；`certs\sign_leaf.py`/`recover_keys.py`/`e2e_patch_test.py` 仅按文件名存在（元数据），**未读取内容**，具体引用关系 UNKNOWN。仓库 grep 未发现 `_secrets.json`、`_recovery.json`、`certs/keys`、`EM_*` 引用；CI 未发现引用。
- **所属服务**：KEY-009-001（TLS 私钥）与 KEY-009-012（链）由 `MG4APKProxy` 当前运行实例加载；其余资产服务归属 **UNKNOWN**。
- **活跃证书对应私钥**：仅 KEY-009-001 可确认被当前 `proxy_server.py` 通过 `KEY_PATH` 加载；未读取内容/未做证书匹配。
- **暴露风险**：P0 = 可能直接影响当前服务安全；P1 = 不必要广泛访问/共享权限或用途不明生命周期缺失（本表 8 个 CA key + 2 JSON 兼具两者，标 P1 次级 P2）；P2 = 用途不明/缺生命周期/非私钥链文件。
- **备份副本**：`47_secret_backup_filename_search.json` 仅在 `Documents`/`Desktop`/`Downloads`/用户根做**非递归文件名**搜索，hits=[]；未做全盘递归、注册表密码存储、卷影/回收站、云备份、其他机器检索 → **全盘备份不可排除，NOT_TESTED**。`_recovery.json` 的性质未读，**不能据此断定备份已存在或不存在**。
- **私钥内容哈希**：按 009 明确禁止，所有私钥/秘密文件 `sha256=NOT_COMPUTED_POLICY`；未把公钥文件公开哈希混入私钥资产。

## 3. 风险分析与优先级

| 风险 | 说明 | 级别 | 状态 |
|---|---|---|---|
| 活跃 TLS 叶子私钥明文存盘且宽 ACL | `pki\leaf.key.pem` 1,708B，`CodexSandboxUsers` 与未知 SID 具有 Modify；可读取/替换；当前服务运行中 | **P0** | FAIL（风险开放） |
| 8 个 CA/中间私钥明文存盘 | `certs\keys` 8 个 `.key.pem` 各 306B；用途/信任主体/消费者未确认；宽 ACL | **P1（次级 P2）** | FAIL（风险开放） |
| `_secrets.json` / `_recovery.json` 位于宽 ACL | 文件名敏感但未读内容；用途/责任人/备份策略 UNKNOWN | **P1（次级 P2）** | FAIL / UNKNOWN |
| 私钥无生命周期/备份管理记录证据 | 未见密钥创建/轮换/撤销/备份责任人记录；备份检索范围有限 | **P1** | NOT_TESTED / UNKNOWN |
| 继承 ACL 扩大 | `FIELD` 根继承 `CodexSandboxUsers` 和未知 SID Modify，新文件可能自动继承 | **P0（与现场治理合并）** | FAIL |
| 未改 TLS 配置/未轮换 | 本阶段禁止；TLS 配置与密钥状态保持现场原样 | 保护 | PASS（未操作） |

## 4. 依赖关系与利用面（静态分析）

- 当前 `proxy_server.py` 读取 `pki\chain.pem` 与 `pki\leaf.key.pem` 作为 HTTPS 服务端证书/私钥（:`34-35`，`ssl.SSLContext.load_cert_chain` 语义；未执行）。
- 由于旧注入器不校验发布授权且服务对 `192.168.137.1:443` 与 Tailscale 侧暴露，能改写 `leaf.key.pem`/`chain.pem` 的主体可在重启后替换 TLS 身份；能读取者可获取服务私钥材料 → 中间人/伪造服务风险。
- `certs\keys` 的 8 个 key 未被当前 proxy 引用；同目录存在 `sign_leaf.py`、`recover_keys.py`、`e2e_patch_test.py`、`chains.zip`、inter/root PEM 等 41 项元数据文件，**未读脚本内容**，因此不能断言它们只用于测试；用途保持 **UNKNOWN**。
- 仓库/CI 无硬编码引用，意味着 CI 可能未配置生产签名密钥（与 H 报告 NOT_CONFIGURED 一致）；这并不降低现场明文密钥暴露风险。

## 5. 处置建议（仅 009 设计，不执行）

1. **P0 立即隔离方案（需下一阶段明确授权）**：
   - 先做现场只读完整备份审批与密钥资产封存方案（不复制私钥到未授权位置）。
   - 收窄 `FIELD`、`pki`、`certs\keys` ACL：禁用继承或重设受控继承；移除 `CodexSandboxUsers`、未知 SID；仅服务专用账户/SYSTEM/Administrators 访问；运行账户对私钥只读，发布账户与运行账户分离。
   - 将私钥迁移至 DPAPI/CNG/OS 证书存储或外部 HSM/KMS；服务改用受控凭据存储；随后按证书生命周期重签叶子证书（仅在授权后）。
2. **P1 资产治理**：
   - 由密钥管理员确认 8 个 `.key.pem`、`_secrets.json`、`_recovery.json` 的用途、所属 CA/信任主体、消费者、备份/恢复流程；建立资产编号-责任人-生命周期台账。
   - 若确认是历史测试/弱密钥材料，按流程撤销/销毁并留痕；若仍被其他系统使用，纳入正式 KMS/HSM 托管。
   - 完成全盘、卷影、注册表、云盘、其他主机的备份副本检索（授权后）。
3. **持续控制**：
   - 对私钥/证书路径启用文件完整性监控与 OS 审计（4663）；发布门在 TLS/密钥哈希缺失、ACL 扩大、未授权访问时 fail-closed。
   - 本阶段不做任何删除/替换/轮换/TLS 修改；009 结束保持“已盘点、风险开放”。

## 6. 结论

- **资产清单与权限审计：PASS**（12 项记录完整，无内容读取/无哈希/无导出）。
- **明文密钥风险治理：FAIL**（活跃叶子私钥及 8 个 CA 私钥/2 个秘密 JSON 仍处宽 Modify ACL；未处置属授权边界，不是遗漏）。
- **备份/责任人/用途：UNKNOWN / NOT_TESTED**（仅限已执行的非递归文件名搜索与元数据）。
- **密钥资产治理评级：C**（清单完成、处置未执行；与 008 持平，不提升）。