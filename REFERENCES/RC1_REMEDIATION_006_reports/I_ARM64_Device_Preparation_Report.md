# I. ARM64 设备准备报告（006）

**总状态：BLOCKED（无真实 ARM64 Android 设备；按任务要求不得用 x86 模拟器/JVM 测试替代，当前未进行 MG4X 车机安装/8155P 实车测试/车辆控制）**  
**本阶段仅完成真实设备测试方案准备（方案设计 PASS）；真实设备运行 NOT_TESTED / BLOCKED。**

## I-1 准入条件 8 项现状

| # | 准入条件 | 当前状态 | 证据 / 原因 |
|---:|---|---|---|
| 1 | 代码审查通过 | **BLOCKED**（外部独立审查 NOT_SIGNED；006 内部只读复核完成） | D 报告；不能以内部复核替代外部审查 |
| 2 | JVM 测试通过 | **PASS** | 223/223，0 fail/0 skip（`logs/20_junit_all_006.log`）；治理测试 VM 14/14+22/22、Windows 14/14+22/22 |
| 3 | Android 构建通过 | **PASS** | Gradle 8.2 `assembleRelease` BUILD SUCCESSFUL（`logs/30_ci_006_test_pipeline.log`） |
| 4 | 16KB 对齐与签名验证通过 | **PASS（仅临时测试证书，SIMULATED）** | 4 个 `.so` ELF + ZIP 16KB 对齐、签名后保持、`apksigner verify` rc=0（`evidence/ci_006_report.json`）；非生产签名 |
| 5 | 正式签名治理完成 | **BLOCKED / NOT_CONFIGURED** | 生产信任根 NOT_CONFIGURED、无 HSM/KMS 签名器或凭据；production CI 退出 3；E/G |
| 6 | 真实 ARM64 Android 设备准备完成 | **BLOCKED** | 无真实 ARM64 设备；仅 Linux/Windows x86_64 主机与历史 x86 模拟器，不替代真机 |
| 7 | 真实 Sherpa native 运行验证完成 | **BLOCKED / NOT_TESTED** | 无设备、无 native 运行日志；JVM FakeBackend 不证明 native 释放/加载 |
| 8 | ASR/TTS/AudioFocus 真实语音闭环通过 | **BLOCKED / NOT_TESTED** | 无真实麦克风/音频焦点/设备运行环境 |

## I-2 设备准备方案

### I-2-1 设备要求（当前型号待定，须准入前登记实际值）

因当前没有可用真实 ARM64 设备，**不得编造型号**；采购/借用后必须在测试记录中填写：

- 设备型号 / 厂商 / 构建指纹：`ro.product.model`、`ro.product.brand`、`ro.build.fingerprint`、`ro.build.display.id`；
- Android 版本 / API：`ro.build.version.release`、`ro.build.version.sdk`（建议 Android 11+，minSdk 26；如验证 16KB 页面设备需 Android 15+ 或厂商支持 16KB 的 ROM，单独登记）；
- ABI：`ro.product.cpu.abilist`、`ro.product.cpu.abilist64`、`ro.product.cpu.abi` 必须含 `arm64-v8a`；记录 `ro.dalvik.vm.native.bridge`、`ro.enable.native.bridge.exec`（须为空/0，禁止翻译层 ABI）；
- 系统安全限制：SELinux 状态、是否 userdebug/eng、是否被 MDM/企业策略限制安装未知来源、开发者选项/USB 调试可用性、安装未知 APK 权限、电池优化/后台限制、存储加密、是否有 root、Google/厂商隐藏 API 限制；
- 硬件：可用麦克风/扬声器/耳机（用于 AudioFocus 与 TTS 路由）；至少 2GB 可用存储（APK ~59MB + 模型/测试音频/日志）；设备可长期供电并自动锁屏可禁用以支持 6 小时稳定性；
- 网络：用于安装/拉日志的 ADB 通道（USB 或受控 Wi-Fi ADB）；不要求车辆网络/8155P；禁止在 MG4X 车机安装或做车辆控制。

### I-2-2 ASR / TTS / AudioFocus 真实语音闭环测试步骤

1. **环境登记**：执行 `adb shell getprop` 采集上述属性、`adb shell getconf PAGE_SIZE`、`adb shell dumpsys package com.mg4x.copilot`（安装前后）、`uname -a`；保存设备信息与系统日志。
2. **安装测试包**：使用 006 CI test-only 签名 APK（SHA-256 `599aea06...9362`；仅测试证书）或经独立审查/生产签名的候选 APK；记录 `adb install -r` 返回、`pm list packages`、`dumpsys package` 签名摘要（应等于测试证书 `cfc57314...6308` 或后续生产证书）；禁止使用 RC2/RC3。
3. **启动与权限**：`adb shell am start -n com.mg4x.copilot/...`（以实际 manifest 为准）；检查 Android 13+ `POST_NOTIFICATIONS`/麦克风权限弹窗，必要时用 `adb shell pm grant com.mg4x.copilot android.permission.RECORD_AUDIO` 并记录授权；拒绝权限场景测试应降级/提示而非崩溃；确认 sherpa 模型 assets 已解压到应用私有目录、存储空间充足。
4. **原生加载**：冷启动后 `adb logcat -c`，启动语音会话，抓取 logcat 中 `sherpa`/`onnxruntime`/`AndroidSherpaBackend`/`AbiPolicy` 关键日志；确认加载 `lib/arm64-v8a/libonnxruntime.so`、`libsherpa-onnx-*.so` 成功，无 `UnsatisfiedLinkError`；`adb shell cat /proc/<pid>/maps | grep -E 'onnxruntime|sherpa'` 验证实际映射来自 APK native lib 目录。
5. **ASR**：播放/注入内置 `assets/sherpa/zh14m/test_0.wav` 或真实麦克风中文语音（安静/嘈杂两种）；通过 UI/日志确认部分结果与最终结果、延迟、是否崩溃；校验识别文本非空与请求 ID；测试静音/无语音、网络断开（离线识别应可用）、长语音分段。
6. **TTS**：触发多种文本（中文、数字、长句、特殊字符）朗读；确认音频输出设备（听筒/扬声器/耳机）与播放完成回调；播放中打断/切后台/锁屏测试；记录 TTS 初始化/释放/失败日志。
7. **AudioFocus**：播放音乐/导航模拟音同时触发 TTS；请求/丢失/重新获得音频焦点，验证 duck/pause/resume 行为符合预期；来电/闹钟模拟中断（adb 可模拟通知/媒体按键，实际来电可用另一设备）；确认焦点丢失时不泄漏或重复播放。
8. **生命周期与异常恢复**：冷启动→ASR→TTS→关闭会话→再次打开会话；快速连续 start/stop；ASR 进行中切后台/旋转/杀进程；模型缺失/损坏、麦克风被占用、权限拒绝、ABI 不匹配（若可构造测试包）场景下应 fail-closed 并给出可诊断错误；`adb shell am force-stop` 后重启检查无残留服务/崩溃；重复 20 次会话 init/decode/finish/close 统计 native 内存/线程/fd。
9. **退出与证据**：采集 `logcat -d`、`bugreport`（可选）、`dumpsys media.audio_flinger`/`audio_policy` 摘要、应用崩溃/ANR 日志、截图/录屏（按需）；保存设备属性、APK SHA-256、安装/启动/ASR/TTS/AudioFocus 结果到证据目录。

### I-2-3 native 生命周期与异常恢复测试

- 正常：`AbiPolicy` preflight → 创建 backend → openSession → decode → finish → close → 重复 close 幂等。
- 异常：preflight 拒绝不创建 backend/stream；初始化失败不自动重试、不进入 decode；finish 抛异常仍释放 stream 且保留原始异常；release 与 decode 并发等待 in-flight decode 后只释放一次；release 与 openSession 并发拒绝新 session 且不泄漏流；两实例独立计数/故障隔离；native stream 计数为 0。
- 观察：`/proc/<pid>/status`（VmRSS/Threads）、`/proc/<pid>/fd` 数量、logcat 中 native 错误/abort/signal、应用是否崩溃；若发生 SIGSEGV/SIGABRT 记录 tombstone（`/data/tombstones/` 需权限）与完整 logcat。
- 判定：任何 native crash、stream 计数非零、重复释放、死锁、ANR、权限拒绝后崩溃均为 FAIL；未执行 native 运行为 NOT_TESTED，不得以 JVM FakeBackend 结果替代。

### I-2-4 30 分钟与 6 小时稳定性测试计划

**30 分钟短稳（冒烟+循环）**：
- 预热 1 分钟后循环 30 分钟：每次循环 ASR 一句话/测试 wav → TTS 一句 → AudioFocus 获取/释放 → 静置 2 秒；记录循环次数、成功率、平均/P95 延迟；
- 每 5 分钟采样 `pid`、RSS、线程数、fd 数、电量/温度（`dumpsys battery`/`dumpsys thermalservice`）；持续 logcat 保存；
- 通过标准：0 crash、0 ANR、0 native fatal、ASR/TTS 成功率 100%（不含设备静音等外部原因）、AudioFocus 无卡死、RSS/线程/fd 无单调持续增长（允许正常缓存波动）。

**6 小时长稳（soak）**：
- 同循环但降低占空比（工作 60s / 静置 240s），覆盖至少 2 次息屏/亮屏、1 次切后台/回前台、1 次蓝牙/有线耳机切换（若设备支持）、1 次网络断开/恢复（如 Gateway 参与）；
- 每 15 分钟自动采样上述指标 + logcat 分段归档；每 2 小时执行一次完整 ASR/TTS/AudioFocus 用例；
- 通过标准：0 crash/ANR/native fatal；6 小时末 RSS 相对 1 小时基线增长 < 10%（且无持续线性增长）、fd/线程数不持续增长、电池/温度无异常、所有完整用例通过；失败则保留 tombstone/logcat/指标并阻断准入。

### I-2-5 设备到位后的执行记录模板

| 字段 | 记录 |
|---|---|
| 设备型号/厂商/构建指纹 | 待填（无设备，BLOCKED） |
| Android 版本/API/安全补丁 | 待填 |
| ABI / native bridge / page size | 待填 |
| 系统限制（SELinux/MDM/权限） | 待填 |
| 被测 APK SHA-256 / 签名证书指纹 | 待填（须为受审候选，禁止 RC2/RC3） |
| 安装/启动/权限结果 | 待填 |
| ASR（离线/麦克风/延迟） | 待填 |
| TTS（路由/完成/打断） | 待填 |
| AudioFocus（并发/丢失/恢复/中断） | 待填 |
| native 生命周期/异常恢复 | 待填 |
| 30 分钟结果 | 待填 |
| 6 小时结果 | 待填 |
| 结论与签署 | 待填（真实设备运行负责人/复核人） |

## I-3 结论

- **ARM64 准入：BLOCKED**。第 1 项外部代码审查未签、第 5 项正式签名治理未配置、第 6–8 项无真实设备/Native/语音闭环；按任务要求不得标记第 6–8 项 PASS。
- 本报告仅完成设备要求、安装/权限/麦克风/ASR/TTS/AudioFocus 测试步骤、native 生命周期/异常恢复与 30 分钟/6 小时稳定性计划；不具备真实 ARM64 设备即保持 BLOCKED，等待下一阶段授权与设备接入。
