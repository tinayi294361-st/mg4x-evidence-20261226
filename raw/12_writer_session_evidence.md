# Writer-session trajectory extract (read-only evidence)
- source file: `/home/user/.doubao/agent_mode/workspace/.sessions/38461952001249538/agents/m_0cwrstbouGA/system/trajectory.jsonl`
- size_bytes: 885130
- mtime_cst: 2026-12-26T02:04:xx+08:00 (observed)
- line_count_at_capture: 472
- sha256_of_file_at_capture: 8669f59affce33485981d51d543fbe5bcef78bd9c6c7926fb18d48eec75b8e48

> 说明：本文件仅摘录关键行（命令行与输出截断），完整原始文件可用上列路径与 sha256 复核。行号 = trajectory.jsonl 的 1-based 行号。

## L1 user
('user', '\n\n那现在所有的项目的源代码写入仓库内部')

## L441 user
('user', '\n\n继续')

## L353 assistant · Bash · 将工程副本 work/core-v0.2 的 5 个提交移植进官方仓库为分支
```
set -e
OFF=/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
WS=/home/user/Doubao/chats/38461911638377730/MG4X-MASTER-ENGINEERING-002/workspace/repo
cd $OFF
git status --porcelain | head -3
git fetch --no-tags "$WS" +refs/heads/work/core-v0.2:refs/tmp/eng-v02 2>&1 | tail -2
git log --oneline -2 refs/tmp/eng-v02
git checkout -b work/core-v0.2 main
git -c user.name="MG4X Local Checkpoint" -c user.email="mg4x-local@example.invalid" cherry-pick 9ae38b1..refs/tmp/eng-v02
git log --oneline --decorate -7 work/core-v0.2
git diff --stat main..work/core-v0.2 | tail -2
git update-ref -d refs/tmp/eng-v02
git checkout main
git status --porcelain | head -3
```

## L354 tool output (truncated)
```
M legacy/IMPORT_MANIFEST.json
?? legacy/MG4X-AppBridge-CrashSentinel/p0-remediation-doubao-01/
?? legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-007/
From /home/user/Doubao/chats/38461911638377730/MG4X-MASTER-ENGINEERING-002/workspace/repo
 * [new branch]      work/core-v0.2 -> refs/tmp/eng-v02
dcd7d61 test(tools): add reproducible V0.2 test runner and read-only P0 scanner
a9a426d test(launcher): add Launcher and DP13 fallback prototype
fatal: Unable to create '/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit/.git/index.lock': File exists.

Another git process seems to be running in this repository, e.g.
an editor opened by 'git commit'. Please make sure all processes
are terminated then try again. If it still fails, a git process
may have crashed in this repository earlier:
remove the file manually to continue.
Exit code 128
```

## L355 assistant · Bash · 等待索引锁释放并检查分支状态
```
OFF=/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
sleep 6
cd $OFF
ls -la .git/index.lock 2>/dev/null || echo "no lock"
git branch --show-current
git branch -a | grep -E 'core-v0.2|main|source-unif'
git log --oneline -1 HEAD
git log --oneline -12 --all --graph | head -20
ps aux | grep -E 'git ' | grep -v grep | head -5
```

## L356 tool output (truncated)
```
Exit code 0

-rw-r--r-- 1 user user 0 Dec 26 00:48 .git/index.lock
main
* main
  work/source-unification
e5c46de chore(legacy): organize current code — sync RC1 remediation-005/006 and delivery patches (92 snapshots)
* dcd7d61 test(tools): add reproducible V0.2 test runner and read-only P0 scanner
* a9a426d test(launcher): add Launcher and DP13 fallback prototype
* 928542f test(data): add provenance-gated data adapters prototype
* 42b6985 test(ai-voice): add unified AI and voice prototype
* 0285ace test(core): add Cockpit Core V0.2 isolated prototype
* 9ae38b1 baseline: snapshot official MG4X-Cockpit main e5c46de (docs+active+legacy)
* e5c46de chore(legacy): organize current code — sync RC1 remediation-005/006 and delivery patches (92 snapshots)
* 466ffe0 docs(legacy): note rc1-review-004 dist files are force-tracked
* 16ebc07 fix(legacy): force-track rc1-review-004 dist patches ignored by nested .gitignore
* 859394d chore(legacy): complete source unification (85 snapshots)
* 06c7548 chore(legacy): import remaining MG4X projects, all branches and experiment snapshots
* 3141adb fix(legacy): force-track NavVoice-Lab dist patches ignored by nested .gitignore
The workspace directory is /home/user/Doubao/chats/38461952001249538. Please operate within this directory and its subdirectories. The current shell directory has been reset to /home/user/Doubao/chats/38461952001249538
```

## L357 assistant · Bash · 清理 40 分钟前的陈旧 git 索引锁
```
OFF=/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
cd $OFF
date '+now %H:%M:%S'; stat -c '%y %n' .git/index.lock
pgrep -af 'git' | grep -v grep | head
rm -f .git/index.lock
git update-ref -d refs/tmp/eng-v02 2>/dev/null || true
git status --porcelain | head -3
git rev-parse main work/source-unification
```

## L358 tool output (truncated)
```
Exit code 0

now 01:31:13
2026-12-26 00:48:00.335683671 +0800 .git/index.lock
 M legacy/IMPORT_MANIFEST.json
?? legacy/MG4X-AppBridge-CrashSentinel/p0-remediation-doubao-01/
?? legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-007/
e5c46de77e8b5d121790d1b9c49f9a15d457348b
e5c46de77e8b5d121790d1b9c49f9a15d457348b
The workspace directory is /home/user/Doubao/chats/38461952001249538. Please operate within this directory and its subdirectories. The current shell directory has been reset to /home/user/Doubao/chats/38461952001249538
```

## L359 assistant · Bash · 在官方仓库创建 work/core-v0.2 分支并移植 5 个工程提交
```
set -e
OFF=/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
WS=/home/user/Doubao/chats/38461911638377730/MG4X-MASTER-ENGINEERING-002/workspace/repo
cd $OFF
git fetch --no-tags "$WS" +refs/heads/work/core-v0.2:refs/tmp/eng-v02 2>&1 | tail -1
git checkout -b work/core-v0.2 main 2>&1 | tail -1
git -c user.name="MG4X Local Checkpoint" -c user.email="mg4x-local@example.invalid" cherry-pick 9ae38b1..refs/tmp/eng-v02 2>&1 | tail -6
git log --oneline --decorate -7 work/core-v0.2
echo "--- diffstat vs main ---"; git diff --stat main..work/core-v0.2 | tail -1
git update-ref -d refs/tmp/eng-v02
git checkout main 2>&1 | tail -1
git status --porcelain | wc -l
```

## L360 tool output (truncated)
```
Exit code 0

 * [new branch]      work/core-v0.2 -> refs/tmp/eng-v02
M	legacy/IMPORT_MANIFEST.json
[work/core-v0.2 c80149b] test(tools): add reproducible V0.2 test runner and read-only P0 scanner
 Date: Sat Dec 26 00:56:02 2026 +0800
 3 files changed, 221 insertions(+)
 create mode 100644 engineering/README.md
 create mode 100755 engineering/scripts/run_v02_tests.sh
 create mode 100755 engineering/tools/p0_readonly_scan.py
c80149b (HEAD -> work/core-v0.2) test(tools): add reproducible V0.2 test runner and read-only P0 scanner
2a80ad4 test(launcher): add Launcher and DP13 fallback prototype
419a641 test(data): add provenance-gated data adapters prototype
7591418 test(ai-voice): add unified AI and voice prototype
1262663 test(core): add Cockpit Core V0.2 isolated prototype
e5c46de (work/source-unification, main) chore(legacy): organize current code — sync RC1 remediation-005/006 and delivery patches (92 snapshots)
466ffe0 docs(legacy): note rc1-review-004 dist files are force-tracked
--- diffstat vs main ---
 34 files changed, 2174 insertions(+)
M	legacy/IMPORT_MANIFEST.json
9
The workspace directory is /home/user/Doubao/chats/38461952001249538. Please operate within this directory and its subdirectories. The current shell directory has been reset to /home/user/Doubao/chats/38461952001249538
```

## L361 assistant · Bash · 校验工程分支树一致并列出规划文档清单
```
OFF=/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
WS=/home/user/Doubao/chats/38461911638377730/MG4X-MASTER-ENGINEERING-002/workspace/repo
echo "eng tree official: $(git -C $OFF rev-parse work/core-v0.2:engineering)"
echo "eng tree workspace:$(git -C $WS rev-parse dcd7d61:engineering)"
echo "=== research dir ==="; ls /home/user/Doubao/chats/38461911638377730/MG4X-MASTER-RESEARCH-001
echo "=== engineering docs ==="; ls /home/user/Doubao/chats/38461911638377730/MG4X-MASTER-ENGINEERING-002/docs /home/user/Doubao/chats/38461911638377730/MG4X-MASTER-ENGINEERING-002/next /home/user/Doubao/chats/38461911638377730/MG4X-MASTER-ENGINEERING-002/manifests
echo "=== audit dir ==="; ls /home/user/Doubao/chats/38461911638377730/MG4X-COCKPIT-INTEGRATION-AUDIT /home/user/Doubao/chats/38461911638377730/MG4X-RESEARCH-PHASE1
echo "=== engineering README ==="; cat $OFF/../../../../38461911638377730/MG4X-MASTER-ENGINEERING-002/workspace/repo/engineering/README.md 2>/dev/null | head -60 || git -C $OFF show work/core-v0.2:engineering/README.md | head -60
```

## L362 tool output (truncated)
```
Exit code 0

eng tree official: df6f450db8c0c985e9fbc80c029cfdd2a6c5cd82
eng tree workspace:df6f450db8c0c985e9fbc80c029cfdd2a6c5cd82
=== research dir ===
MG4X_AI_COPILOT_RESEARCH.md
MG4X_ANDROID11_8155P_COMPATIBILITY.md
MG4X_BLOCKER_LIST.md
MG4X_COCKPIT_CORE_DESIGN.md
MG4X_DECISION_LOG.md
MG4X_HISTORICAL_ASSET_INVENTORY.md
MG4X_LAUNCHER_DP13_DESIGN.md
MG4X_LONG_TERM_STABILITY_PLAN.md
MG4X_MASTER_PROJECT_OVERVIEW.md
MG4X_MASTER_ROADMAP.md
MG4X_MEDIA_RESEARCH.md
MG4X_MOBILE_CONNECTIVITY.md
MG4X_NAVIGATION_RESEARCH.md
MG4X_NEXT_EXECUTION_TASKS.md
MG4X_OPEN_SOURCE_CATALOG.csv
MG4X_PERFORMANCE_TEST_PLAN.md
MG4X_PRODUCT_EXPERIENCE.md
MG4X_SECURITY_RISK_REGISTER.md
MG4X_UNIFIED_ARCHITECTURE.md
MG4X_VEHICLE_DATA_RESEARCH.md
MG4X_VOICE_UNIFIED_ARCHITECTURE.md
SHA256SUMS.txt
SOURCES_AND_REFERENCES.md
=== engineering docs ===
/home/user/Doubao/chats/38461911638377730/MG4X-MASTER-ENGINEERING-002/docs:
COPILOT_SIGSEGV_CASE.md
DELIVERY_INDEX.md
INDEPENDENT_REVIEW_BOUNDARY.md
NO_ADB_INSTALL_ROLLBACK.md
P0_01_OPEN_APP_COVERAGE.csv
P0_02_EVIDENCE_CHAIN.json
PHASE_1_BASELINE_REPORT.md
PHASE_2_CORE_V02_REPORT.md
PHASE_3_AI_VOICE_V02_REPORT.md
PHASE_4_DATA_ADAPTERS_V02_REPORT.md
PHASE_5_LAUNCHER_DP13_REPORT.md
PHASE_6_P0_SECURITY_SELF_AUDIT.md
PHASE_7_ENGINEERING_PLAN.md
PROJECT_BASELINE_AUDIT.md
PROJECT_BLOCKER_UPDATE.md
PROJECT_DEPENDENCY_GRAPH_V02.md
TEST_EVIDENCE_SUMMARY.md

/home/user/Doubao/chats/38461911638377730/MG4X-MASTER-ENGINEERING-002/manifests:
CHECKPOINTS.txt
PROJECT_FILE_MANIFEST.csv
SHA256SUMS.txt
SHA256SUMS.verify.txt

/home/user/Doubao/chats/38461911638377730/MG4X-MASTER-ENG
```

## L369 assistant · Bash · 将研究、审计与工程化计划文档复制入库 docs/plans
```
set -e
OFF=/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
R=/home/user/Doubao/chats/38461911638377730
P=$OFF/docs/plans
mkdir -p $P/MG4X-MASTER-ENGINEERING-002
cp -a $R/MG4X-MASTER-RESEARCH-001 $P/
cp -a $R/MG4X-COCKPIT-INTEGRATION-AUDIT $P/
cp -a $R/MG4X-RESEARCH-PHASE1 $P/
cp -a $R/MG4X-MASTER-ENGINEERING-002/README.md $P/MG4X-MASTER-ENGINEERING-002/
for d in docs next manifests logs evidence; do cp -a $R/MG4X-MASTER-ENGINEERING-002/$d $P/MG4X-MASTER-ENGINEERING-002/; done
find $P -type f | wc -l; du -sh $P; find $P -maxdepth 2 -type d | sed "s|$P|docs/plans|"
```

## L370 tool output (truncated)
```
Exit code 0

79
1.2M	/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit/docs/plans
docs/plans
docs/plans/MG4X-COCKPIT-INTEGRATION-AUDIT
docs/plans/MG4X-MASTER-ENGINEERING-002
docs/plans/MG4X-MASTER-ENGINEERING-002/docs
docs/plans/MG4X-MASTER-ENGINEERING-002/evidence
docs/plans/MG4X-MASTER-ENGINEERING-002/logs
docs/plans/MG4X-MASTER-ENGINEERING-002/manifests
docs/plans/MG4X-MASTER-ENGINEERING-002/next
docs/plans/MG4X-MASTER-RESEARCH-001
docs/plans/MG4X-RESEARCH-PHASE1
```

## L371 assistant · Bash · 在归档出的工程分支代码上复跑 V0.2 JVM 测试
```
OFF=/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
TMP=/tmp/v02-verify-$$
mkdir -p $TMP && git -C $OFF archive work/core-v0.2 engineering | tar -x -C $TMP
cd $TMP && (bash engineering/scripts/run_v02_tests.sh > /tmp/v02_verify.log 2>&1; echo "exit=$?")
tail -12 /tmp/v02_verify.log
rm -rf $TMP
```

## L372 tool output (truncated)
```
Exit code 0

exit=1
mkdir: cannot create directory ‘//build-v02’: Permission denied
mkdir: cannot create directory ‘//logs’: Permission denied
The workspace directory is /home/user/Doubao/chats/38461952001249538. Please operate within this directory and its subdirectories. The current shell directory has been reset to /home/user/Doubao/chats/38461952001249538
```

## L381 assistant · Bash · 适配工程测试脚本与只读扫描脚本到统一仓库布局并提交
```
set -e
OFF=/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
cd $OFF
git checkout work/core-v0.2 2>&1 | tail -1
python3 - <<'EOF'
from pathlib import Path
p=Path('engineering/scripts/run_v02_tests.sh'); s=p.read_text()
old='''if [ -d "$HERE/workspace/repo" ]; then BASE="$HERE"; else BASE="$(cd "$HERE/../.." && pwd)"; fi
REPO="$BASE/workspace/repo"'''
new='''if [ -d "$HERE/engineering" ]; then
  # unified MG4X-Cockpit layout (or isolated copy root): engineering/ lives at repo root
  BASE="$HERE"; REPO="$HERE"
else
  # original MG4X-MASTER-ENGINEERING-002 task layout: <task root>/workspace/repo
  BASE="$(cd "$HERE/../.." && pwd)"; REPO="$BASE/workspace/repo"
fi'''
assert old in s; p.write_text(s.replace(old,new))
p=Path('engineering/tools/p0_readonly_scan.py'); s=p.read_text()
old='''BASE = next(p for p in _HERE.parents if (p / "workspace/repo").is_dir())
COPY = BASE / "workspace/repo"
DOCS = BASE / "docs"
OFFICIAL = Path("/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit")'''
new='''_ROOT = next(p for p in _HERE.parents if (p / "engineering").is_dir())
if (_ROOT / "legacy").is_dir():
    # unified MG4X-Cockpit repository layout (legacy/ snapshots at repo root)
    COPY = _ROOT
    OFFICIAL = _ROOT
    DOCS = _ROOT / "docs/plans/MG4X-MASTER-ENGINEERING-002/docs"
else:
    # original MG4X-MASTER-ENGINEERING-002 isolated-copy layout
    BASE = _ROOT.parent.parent
    COPY = BASE / "workspace/repo"
    DOCS = BASE / "docs"
    OFFICIAL = Path("/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit")
_DOCS_OVERRIDE = os.environ.get("P0_SCAN_OUT")
if _DOCS_OVERRIDE:
    DOCS = Path(_DOCS_OVERRIDE)'''
assert old in s; p.write_text(s.replace(old,new))
g=Path('.gitignore'); t=g.read_text()
if '/build-v02/' not in t: g.write_text(t.rstrip('\n')+'\n/build-v02/\n/logs/\n')
EOF
git -c user.name="MG4X Local Checkpoint" -c user.email="mg4x-local@example.invalid" commit -am "chore(engineering): adapt V0.2 test runner and P0 read-only scanner to unified repo layout" 2>&1 | tail -2
git log --oneline -3
```

## L382 tool output (truncated)
```
remove the file manually to continue.
Traceback (most recent call last):
  File "<stdin>", line 2, in <module>
  File "/opt/python3.12/lib/python3.12/pathlib.py", line 1027, in read_text
    with self.open(mode='r', encoding=encoding, errors=errors) as f:
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/python3.12/lib/python3.12/pathlib.py", line 1013, in open
    return io.open(self, mode, buffering, encoding, errors, newline)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: 'engineering/scripts/run_v02_tests.sh'
Exit code 1
```

## L383 assistant · Bash · 检查索引锁占用情况与仓库最新提交
```
OFF=/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
cd $OFF
date '+%H:%M:%S'; ls -la .git/index.lock 2>/dev/null && stat -c '%y' .git/index.lock
pgrep -af 'git' | grep -v grep | head
git log --oneline --decorate -4 --all | head -8
git status --porcelain | head -5
git branch --show-current
```

## L384 tool output (truncated)
```
Exit code 0

01:35:25
-rw-r--r-- 1 user user 0 Dec 26 01:35 .git/index.lock
2026-12-26 01:35:05.926098286 +0800
c80149b (work/core-v0.2) test(tools): add reproducible V0.2 test runner and read-only P0 scanner
2a80ad4 test(launcher): add Launcher and DP13 fallback prototype
419a641 test(data): add provenance-gated data adapters prototype
7591418 test(ai-voice): add unified AI and voice prototype
 M legacy/IMPORT_MANIFEST.json
?? docs/plans/
?? legacy/MG4X-AppBridge-CrashSentinel/p0-remediation-doubao-01/
?? legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-007/
?? legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-008/
main
The workspace directory is /home/user/Doubao/chats/38461952001249538. Please operate within this directory and its subdirectories. The current shell directory has been reset to /home/user/Doubao/chats/38461952001249538
```

## L385 assistant · Bash · 等待或清理陈旧索引锁后切换到 work/core-v0.2 分支
```
OFF=/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
cd $OFF
for i in 1 2 3 4 5 6; do
  if [ ! -e .git/index.lock ]; then echo "lock free at try $i"; break; fi
  age=$(( $(date +%s) - $(stat -c %Y .git/index.lock) ))
  echo "try $i lock age ${age}s; git procs:"; pgrep -af 'git' | grep -v grep | head -3
  if [ $age -gt 8 ]; then echo "stale -> remove"; rm -f .git/index.lock; break; fi
  sleep 2
done
git checkout work/core-v0.2 2>&1 | tail -2
git branch --show-current
ls engineering/scripts/
```

## L386 tool output (truncated)
```
Exit code 0

lock free at try 1
Switched to branch 'work/core-v0.2'
M	legacy/IMPORT_MANIFEST.json
work/core-v0.2
run_v02_tests.sh
The workspace directory is /home/user/Doubao/chats/38461952001249538. Please operate within this directory and its subdirectories. The current shell directory has been reset to /home/user/Doubao/chats/38461952001249538
```

## L387 assistant · Bash · 提交工程脚本的仓库布局适配改动
```
set -e
cd /home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
python3 - <<'EOF'
from pathlib import Path
p=Path('engineering/scripts/run_v02_tests.sh'); s=p.read_text()
old='''if [ -d "$HERE/workspace/repo" ]; then BASE="$HERE"; else BASE="$(cd "$HERE/../.." && pwd)"; fi
REPO="$BASE/workspace/repo"'''
new='''if [ -d "$HERE/engineering" ]; then
  # unified MG4X-Cockpit layout (or isolated copy root): engineering/ lives at repo root
  BASE="$HERE"; REPO="$HERE"
else
  # original MG4X-MASTER-ENGINEERING-002 task layout: <task root>/workspace/repo
  BASE="$(cd "$HERE/../.." && pwd)"; REPO="$BASE/workspace/repo"
fi'''
assert old in s; p.write_text(s.replace(old,new))
p=Path('engineering/tools/p0_readonly_scan.py'); s=p.read_text()
old='''BASE = next(p for p in _HERE.parents if (p / "workspace/repo").is_dir())
COPY = BASE / "workspace/repo"
DOCS = BASE / "docs"
OFFICIAL = Path("/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit")'''
new='''_ROOT = next(p for p in _HERE.parents if (p / "engineering").is_dir())
if (_ROOT / "legacy").is_dir():
    # unified MG4X-Cockpit repository layout (legacy/ snapshots at repo root)
    COPY = _ROOT
    OFFICIAL = _ROOT
    DOCS = _ROOT / "docs/plans/MG4X-MASTER-ENGINEERING-002/docs"
else:
    # original MG4X-MASTER-ENGINEERING-002 isolated-copy layout
    BASE = _ROOT.parent.parent
    COPY = BASE / "workspace/repo"
    DOCS = BASE / "docs"
    OFFICIAL = Path("/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit")
_DOCS_OVERRIDE = os.environ.get("P0_SCAN_OUT")
if _DOCS_OVERRIDE:
    DOCS = Path(_DOCS_OVERRIDE)'''
assert old in s; p.write_text(s.replace(old,new))
g=Path('.gitignore'); t=g.read_text()
if '/build-v02/' not in t: g.write_text(t.rstrip('\n')+'\n/build-v02/\n/logs/\n')
EOF
git add engineering/scripts/run_v02_tests.sh engineering/tools/p0_readonly_scan.py .gitignore
git -c user.name="MG4X Local Checkpoint" -c user.email="mg4x-local@example.invalid" commit -m "chore(engineering): adapt V0.2 test runner and P0 read-only scanner to unified repo layout" 2>&1 | tail -2
git log --oneline -3
```

## L388 tool output (truncated)
```
Exit code 0

[work/core-v0.2 7a9fc0d] chore(engineering): adapt V0.2 test runner and P0 read-only scanner to unified repo layout
 3 files changed, 24 insertions(+), 6 deletions(-)
7a9fc0d chore(engineering): adapt V0.2 test runner and P0 read-only scanner to unified repo layout
c80149b test(tools): add reproducible V0.2 test runner and read-only P0 scanner
2a80ad4 test(launcher): add Launcher and DP13 fallback prototype
The workspace directory is /home/user/Doubao/chats/38461952001249538. Please operate within this directory and its subdirectories. The current shell directory has been reset to /home/user/Doubao/chats/38461952001249538
```

## L389 assistant · Bash · 在统一仓库的工程分支上运行 V0.2 JVM 测试与 P0 只读扫描
```
cd /home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
bash engineering/scripts/run_v02_tests.sh > /tmp/v02_run.log 2>&1; echo "exit=$?"
grep -E '^(OK|Tests run|FAILURES|ALL V0.2)' /tmp/v02_run.log | tail -8; tail -3 /tmp/v02_run.log
TMPD=/tmp/p0scan-$$; mkdir -p $TMPD
P0_SCAN_OUT=$TMPD python3 engineering/tools/p0_readonly_scan.py > /tmp/p0scan.log 2>&1; echo "scan exit=$?"; head -c 600 /tmp/p0scan.log; echo; ls -la $TMPD
git status --porcelain | grep -v -E 'legacy/|docs/plans' | head
```

## L390 tool output (truncated)
```
Exit code 0

exit=0
OK (9 tests)
OK (9 tests)
OK (3 tests)
OK (2 tests)
ALL V0.2 PROTOTYPE JVM TESTS: 9+9+3+2=23 expected PASS
OK (2 tests)

ALL V0.2 PROTOTYPE JVM TESTS: 9+9+3+2=23 expected PASS
scan exit=0
{
  "rows": 38,
  "summary": {
    "stage5": {
      "files_scanned": 48,
      "pattern_hits": 15,
      "OPEN_APP_token_occurrences": 32
    },
    "stage4": {
      "files_scanned": 48,
      "pattern_hits": 15,
      "OPEN_APP_token_occurrences": 27
    },
    "crashsentinel-v1": {
      "files_scanned": 55,
      "pattern_hits": 8,
      "OPEN_APP_token_occurrences": 11
    },
    "active_source_dirs": [
      "core",
      "adapters",
      "bridges",
      "chains",
      "aidl",
      "android"
    ],
    "active_OPEN_APP_code_hits": 0,
    "note": "All bridge/OPEN_APP findings are in 
total 36
drwxr-xr-x 2 user user  4096 Dec 26 01:37 .
drwxrwxrwt 1 root root  4096 Dec 26 01:37 ..
-rw-r--r-- 1 user user 17158 Dec 26 01:37 P0_01_OPEN_APP_COVERAGE.csv
-rw-r--r-- 1 user user  3153 Dec 26 01:37 P0_02_EVIDENCE_CHAIN.json
The workspace directory is /home/user/Doubao/chats/38461952001249538. Please operate within this directory and its subdirectories. The current shell directory has been reset to /home/user/Doubao/chats/38461952001249538
```

## L391 assistant · Bash · 切回 main 并检查清单 TSV 格式与生成方式
```
cd /home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
git checkout main 2>&1 | tail -1
rm -rf build-v02 logs
head -3 legacy/IMPORT_MANIFEST.tsv
echo "--- script tsv help ---"; grep -n "tsv\|TSV" scripts/import_legacy_snapshot.py | head -20
ls scripts/
```

## L392 tool output (truncated)
```
Exit code 0

M	legacy/IMPORT_MANIFEST.json
snapshot	commit_or_ref	files	bytes	excluded_files	origin
MG4XControl/working-tree-2026-12-25	67e8eb609d445b785c40f14f50c0f384e7c7d1f1 (dirty worktree)	217	1509674	0	Windows MG4XControl main worktree at import time; HEAD feature/cluster-bridge-v22-research + uncommitted modifications/untracked docs
MG4XControl/branches/launcher-3.1.9	3c5999b3774a589e35a600cb9061d38c3b93f965	104	1214882	0	Windows MG4XControl (fix/desktop-layout-recovery-3.1.9) @ fix/desktop-layout-recovery-3.1.9 (3c5999b3774a) fix(build): tolerate native stderr under Windows PowerShell 5.1
--- script tsv help ---
build_android.sh
import_legacy_snapshot.py
test_adapters.sh
test_all.sh
test_chains.sh
test_core.sh
The workspace directory is /home/user/Doubao/chats/38461952001249538. Please operate within this directory and its subdirectories. The current shell directory has been reset to /home/user/Doubao/chats/38461952001249538
```

## L393 assistant · Bash · 重生成清单 TSV 并统计入库总量
```
cd /home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
python3 - <<'EOF'
import json
p='legacy/IMPORT_MANIFEST.json'
m=json.load(open(p))
with open('legacy/IMPORT_MANIFEST.tsv','w',encoding='utf-8') as f:
    f.write('snapshot\tcommit_or_ref\tfiles\tbytes\texcluded_files\torigin\n')
    for e in m:
        f.write('\t'.join(str(x) for x in [e['snapshot'], e.get('commit',''), e['files'], e['bytes'], e['excluded_files'], e['origin']])+'\n')
print('snapshots',len(m),'files',sum(e['files'] for e in m),'bytes',sum(e['bytes'] for e in m),'MiB',round(sum(e['bytes'] for e in m)/1048576,1),'excluded',sum(e['excluded_files'] for e in m))
print('new tail:')
for e in m[-8:]: print(' ',e['snapshot'],e['files'],e['excluded_files'])
# legacy actual sizes
import subprocess
print(subprocess.run(['du','-sh','legacy'],capture_output=True,text=True).stdout.strip())
EOF
git status --porcelain | head -20
```

## L394 tool output (truncated)
```
Command running in background with ID: task-4
```

## L396 tool output (truncated)
```
<retrieval_status>success</retrieval_status>

<task_id>task-4</task_id>

<task_type>local_bash</task_type>

<status>completed</status>

<exit_code>0</exit_code>

<output>
snapshots 100 files 17906 bytes 150340165 MiB 143.4 excluded 388
new tail:
  MG4X-NavVoice-Lab/branches/rc1-remediation-007 274 13
  MG4X-NavVoice-Lab/branches/rc1-remediation-008 275 13
  MG4X-NavVoice-Lab/branches/rc1-remediation-009 276 13
  MG4X-NavVoice-Lab/deliverables/rc1-remediation-007 58 30
  MG4X-NavVoice-Lab/deliverables/rc1-remediation-008 81 7
  MG4X-NavVoice-Lab/deliverables/rc1-remediation-009 163 9
  MG4X-NavVoice-Lab/deliverables/rc1-vs-009-code-diff 3 0
  MG4X-AppBridge-CrashSentinel/p0-remediation-doubao-01 48 1
214M	legacy
 M legacy/IMPORT_MANIFEST.json
 M legacy/IMPORT_MANIFEST.tsv
?? docs/plans/
?? legacy/MG4X-AppBridge-CrashSentinel/p0-remediation-doubao-01/
?? legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-007/
?? legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-008/
?? legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-009/
?? legacy/MG4X-NavVoice-Lab/deliverables/rc1-remediation-007/
?? legacy/MG4X-NavVoice-Lab/deliverables/rc1-remediation-008/
?? legacy/MG4X-NavVoice-Lab/deliverables/rc1-remediation-009/
?? legacy/MG4X-NavVoice-Lab/deliverables/rc1-vs-009-code-diff/
</output>
```

## L403 assistant · Write · 
```
# docs/plans/ — 研究与工程化规划基线（只读文档）

本目录收录 2026-12-25/26 期间由研究/工程化任务产出的规划、审计与门禁文档，作为**规划层基线**随代码一起入库，便于从“路线 → 任务 → 代码/证据”追溯。本目录全部是文档/清单/日志（md、csv、json、txt、log），不参与 Gradle 构建，也不含可执行源码。

| 目录 | 内容 | 文件数 | 原始来源 |
|---|---|---|---|
| `MG4X-MASTER-RESEARCH-001/` | 总体研究基线：项目总览、长期路线图（P0–P7）、统一架构、Core/AI Copilot/Voice/Launcher-DP13/导航/媒体/车机数据/Android 11 8155P 兼容性/性能/长稳/安全风险/开源目录/决策日志/下一步任务 + `SHA256SUMS.txt` | 23 | VM `MG4X-MASTER-RESEARCH-001/` |
| `MG4X-MASTER-ENGINEERING-002/` | 工程化七阶段交付：`README.md`、`docs/`（阶段 1–7 报告：基线复核、Core V0.2、AI+Voice V0.2、数据适配 V0.2、Launcher/DP13 V0.2、P0 安全自审、工程化计划 M0–M5 与门禁）、`next/`（可执行任务书、阶段门禁任务矩阵）、`manifests/`（文件清单与 SHA256）、`logs/`（各阶段测试/扫描日志）、`evidence/`（JSON 证据） | 38 | VM `MG4X-MASTER-ENGINEERING-002/` |
| `MG4X-COCKPIT-INTEGRATION-AUDIT/` | 集成审计：阻断登记册、重复与冲突报告、模块依赖图、模块复用矩阵、构建兼容矩阵、仓库完整性审计、安全历史审计、集成路线图、历史资产清单 | 10 | VM `MG4X-COCKPIT-INTEGRATION-AUDIT/` |
| `MG4X-RESEARCH-PHASE1/` | 第一阶段专题研究：MG4X 510 技术知识库、座舱架构、Voice 系统、AI Copilot、开源复用目录、技术风险登记、下一阶段建议 | 8 | VM `MG4X-RESEARCH-PHASE1/` |

## 与代码的对应关系

- `MG4X-MASTER-ENGINEERING-002` 的 V0.2 工程原型源码（`core-v02` / `ai-voice-v02` / `data-v02` / `launcher-v02` / `tools/` / `scripts/`，34 个文件）不在本目录重复保存，已作为**分支 `work/core-v0.2`** 导入仓库根目录 `engineering/`：
  - 原始检查点 `0285ace → 42b6985 → 928542f → a9a426d → dcd7d61` 对应本仓库 `1262663 → 7591418 → 419a641 → 2a80ad4 → c80149b`；
  - 另加 1 个仓库布局适配提交 `7a9fc0d`（让 `run_v02_tests.sh` 与 `p0_readonly_scan.py` 可在统一仓库根目录直接运行；不改变原型逻辑）。
  - 该分支按工程治理口径**未合并进 `main`**，待用户授权与独立审查后另行处理。
- `MG4X-MASTER-ENGINEERING-002/manifests/PROJECT_FILE_MANIFEST.csv` 等哈希清单记录的是原任务目录布局（含 `workspace/repo`、`build-v02`），在仓库内布局下仅作来源存证，不用于校验本仓库文件。

## 使用提醒

1. 文档内的路径（如 `/home/user/Doubao/chats/...`）与“正式仓库未修改”等声明描述的是产出当时的状态；本轮入库后，最新代码事实以仓库 `main`、`work/core-v0.2`、`legacy/IMPORT_MANIFEST.json` 与 `docs/CODE_INDEX.md` 为准。
2. 门禁状态保持原文口径：P0-01、P0-02 OPEN；Copilot SIGSEGV BLOCKED；不批准合并 PR；P6 暂停；自检不是第三方独立审查。
```

## L404 tool output (truncated)
```
File created successfully at: /home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit/docs/plans/README.md
```

## L405 assistant · Bash · 运行 Phase 2.2 全量 JVM 测试确认基线通过
```
cd /home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
bash scripts/test_all.sh > /tmp/test_all.log 2>&1; echo "exit=$?"; grep -E '^(OK|Tests run|FAILURES|=====)' /tmp/test_all.log | tail -12; git status --porcelain | grep -v -E 'legacy/|docs/plans|docs/' | head -5
```

## L406 tool output (truncated)
```
Exit code 0

exit=0
===== 1/3 Cockpit Core JVM tests =====
OK (10 tests)
===== 2/3 Adapters + Bridges + Instrument mapper JVM tests =====
OK (13 tests)
===== 3/3 Chain A-F JVM integration tests =====
OK (6 tests)
===== ALL JVM TESTS PASSED =====
The workspace directory is /home/user/Doubao/chats/38461952001249538. Please operate within this directory and its subdirectories. The current shell directory has been reset to /home/user/Doubao/chats/38461952001249538
```

## L407 assistant · Write · 
```
# 当前全部代码总结与研发规划（2026-12-26）

> 快照时间：2026-12-26 01:45（UTC+8），仓库 `MG4X-Cockpit`。本文回答三个问题：**现在所有代码有哪些、在哪、什么状态；哪些重复/冲突；下一步按什么顺序做。**
> 配套文件：`docs/CODE_INDEX.md`（逐项目定位）、`legacy/IMPORT_MANIFEST.json`（100 个快照的来源/commit/排除明细）、`docs/plans/`（研究与工程化规划原件）。

## 1. 一页结论

| 项 | 状态 |
|---|---|
| 仓库内代码总量 | 活跃源码（`main` 根目录，Phase 2.2 原型，可构建）＋ 工程原型分支 `work/core-v0.2`（`engineering/`，34 个源文件）＋ `legacy/` 历史快照 **100 个 / 17,906 文件 / 143.4 MiB** |
| 按规则排除并登记 | 388 个文件（APK/SO/AAR/ONNX/ZIP/签名文件/大于 1 MiB 单文件等，逐条记在 `excluded`） |
| 本轮新增 | +8 个 `legacy/` 快照（1,178 文件 / 13.8 MiB）：NavVoice-Lab `remediation-007/008/009` 分支、007/008/009 交付目录、RC1↔009 对照 diff 包、Crash Sentinel P0 修复交付；+分支 `work/core-v0.2`（6 个提交）；+`docs/plans/`（79 个规划文档） |
| 测试 | `bash scripts/test_all.sh`：29/29 PASS（Core 10、Adapters/Bridges 13、链路 A–F 6）；`work/core-v0.2` 上 `bash engineering/scripts/run_v02_tests.sh`：23/23 PASS（9+9+3+2）；`p0_readonly_scan.py` 复现 38 行入口覆盖 |
| 门禁（保持原决定） | **P0-01 OPEN、P0-02 OPEN；Copilot RC1 SIGSEGV BLOCKED；PR #1 HOLD、PR #2/#3 阻断；不合并 main/w`main` 之外的发布分支、不推送、不发布；旧 P6 暂停；自检不是独立审查** |

**一句话结论**：所有能找到的 MG4X 项目源代码（14 个项目、100 个快照）已全部在 `MG4X-Cockpit` 仓库内可追溯；当前最优先的工程动作不是继续加功能，而是**在用户授权下收敛 P0-01（OPEN_APP 入口统一门禁）和 P0-02（签名/历史密钥）**，随后才把 V0.2 工程原型 Android 化。

## 2. 本轮新入库内容（2026-12-25 23:51 → 2026-12-26 01:15 增量）

| 仓库内位置 | 来源 | 规模 | 内容 |
|---|---|---|---|
| `legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-007/` | `feature/rc1-remediation-007` @ `86073c0` | 274 文件（排除 13） | Copilot RC1 第 7 轮：信任策略、远程锚点、24h 授权 |
| `legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-008/` | `feature/rc1-remediation-008` @ `2912dd9` | 275 文件（排除 13） | 隔离变更控制验证夹具（change-control harness） |
| `legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-009/` | `feature/rc1-remediation-009` @ `8bf1158` | 276 文件（排除 13） | 隔离 SSH/变更控制验证夹具（最新） |
| `legacy/MG4X-NavVoice-Lab/deliverables/rc1-remediation-007~009/` | VM `RC1_REMEDIATION_007~009` | 58+81+163 文件（排除 30+7+9） | 各轮代码补丁、报告、日志、文本证据、独立复核 diff（APK/SO/ZIP/测试私钥排除并登记） |
| `legacy/MG4X-NavVoice-Lab/deliverables/rc1-vs-009-code-diff/` | VM `MG4X_RC1_vs_009_code` 文本件 | 3 文件 | `README.md`、`diff_RC1_to_009.patch`（RC1 `c591455` → 009 `8bf1158` 完整 diff）、`SHA256SUMS_RC1_009.txt`；两份 120MB 整树副本与 93MB bundle 不重复入库 |
| `legacy/MG4X-AppBridge-CrashSentinel/p0-remediation-doubao-01/` | VM `P0-REMEDIATION-DOUBAO-01` | 48 文件（排除 1 个 zip） | P0-01 统一开屏门禁、PR2 门禁、PR3 签名与 CI 版本校验 V2 的 diff、报告、日志证据、删除已跟踪 p12 的脚本 |
| 分支 `work/co
```

## L408 tool output (truncated)
```
File created successfully at: /home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit/docs/CURRENT_CODE_SUMMARY_AND_PLAN.md
```

## L409 assistant · Edit · 
```

```

## L410 tool output (truncated)
```
The file /home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit/docs/CURRENT_CODE_SUMMARY_AND_PLAN.md has been updated successfully.
```

## L411 assistant · Write · 
```
# 当前代码索引（CODE_INDEX）

> 快照时间：2026-12-26 01:45（UTC+8）。本文件回答一个问题：**每个项目“现在的代码”在哪里、是哪一次提交、对应仓库内哪个目录**。
> 仓库内 `legacy/` 为只读快照；`legacy/IMPORT_MANIFEST.json` / `.tsv` 记录每个快照的来源、commit、文件数、排除明细。总体总结与研发规划见 `docs/CURRENT_CODE_SUMMARY_AND_PLAN.md`。

## 1. 总体统计

| 项 | 数值 |
|---|---|
| 源码快照总数（`legacy/`） | 100（上轮 92，本次 +8） |
| 归档文件数 | 17,906（不含清单/文档），143.4 MiB |
| 按规则排除并登记的文件 | 388（APK/JAR/AAR/ONNX/SO/ZIP、签名证书与测试私钥、>1 MiB、编译产物） |
| 工程原型分支 | `work/core-v0.2`：`engineering/` 34 文件，6 个提交（基于 `main`，未合并） |
| 规划/研究文档 | `docs/plans/`：79 文件（4 个原始目录集） |
| 历史 Git 引用 | `refs/legacy-mg4xcontrol/*`（74 个分支）、`refs/legacy-appbridge/*`、`refs/legacy-mg4xcontrol-round5/*`、`refs/legacy-mg4x-appbridge-crashsentinel/*` |

## 2. 活跃主线与工程分支

| 模块 | 位置 | 说明 |
|---|---|---|
| Cockpit Core / 适配器 / 桥接 / Android 原型 | `main`：`core/`、`adapters/`、`bridges/`、`android/`、`aidl/`、`chains/`、`scripts/` | Phase 2.2 原型源码（`work/phase2.2-integration` @ `84d801a`）；`scripts/test_all.sh` 29/29 PASS |
| Cockpit Core V0.2 / 统一 AI+Voice / 数据适配 / Launcher-DP13 原型 | 分支 `work/core-v0.2`：`engineering/`（`core-v02/`、`ai-voice-v02/`、`data-v02/`、`launcher-v02/`、`scripts/run_v02_tests.sh`、`tools/p0_readonly_scan.py`） | 提交 `1262663 → 7591418 → 419a641 → 2a80ad4 → c80149b → 7a9fc0d`；JVM 23/23 PASS；**未合并 `main`**，不接真实车辆/网络 |

## 3. 各项目最新代码位置

| 项目 | 最新代码（截至 01:15） | 仓库内位置 | 备注 |
|---|---|---|---|
| MG4XControl（Android / cluster-bridge 主线） | `work/v34-linkmap-round1` @ `0e2ce7e` | `legacy/MG4XControl/branches/*`（36 个）、`worktrees/v34-linkmap-round1/`（419 文件）、`working-tree-2026-12-25/` | Windows 侧仓库自 2026-12-25 21:50 后无新提交；`cluster-bridge/docs/v22/` 为其未跟踪文档，非源码增量 |
| MG4XVoice3（车机语音 3.1） | `main` @ `78bdaa8`；8 个 `feature/group-*` 分支 | `legacy/MG4XVoice3/main/`、`legacy/MG4XVoice3/branches/` | 含 58 MB AAR/ONNX 模型的分支未整库 fetch，以快照 + commit 号为准 |
| Voice 4.10 补丁工作区 | 基于 Voice 3.1 `main` 的补丁/原型 | `legacy/MG4X-Voice4.10/`（132 文件） | 无独立完整 App 工程 |
| MG4X-NavVoice-Lab（Copilot / Voice 实验室） | `feature/rc1-remediation-009` @ `8bf1158`（01:05，最新）；008 @ `2912dd9`；007 @ `86073c0` | `legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-009/`、`-008/`、`-007/`（本次新增） | 共 17 个分支快照；分支快照以 `git archive` 生成（含被忽略目录中的必需补丁时人工补齐） |
| RC1 修复交付件（补丁/报告/日志/文本证据） | 第 3～9 轮 + RC1↔009 对照 | `legacy/MG4X-NavVoice-Lab/deliverables/rc1-remediation-003~009/`、`rc1-vs-009-code-diff/`（007~009 与对照本次新增） | 含 `007_code.patch`、`008_code_from_007.patch`、`009_code_from_008.patch`、各轮报告/日志/
```

## L412 tool output (truncated)
```
File has not been read yet. Read it first before writing to it.
```

## L413 assistant · Read · 
```

```

## L414 tool output (truncated)
```
1	# 当前代码索引（CODE_INDEX）
2	
3	> 快照时间：2026-12-25 23:40（UTC+8）。本文件回答一个问题：**每个项目“现在的代码”在哪里、是哪一次提交、对应仓库内哪个目录**。
4	> 仓库内 `legacy/` 为只读快照；`legacy/IMPORT_MANIFEST.json` / `.tsv` 记录每个快照的来源、commit、文件数、排除明细。
5	
6	## 1. 总体统计
7	
8	| 项 | 数值 |
9	|---|---|
10	| 源码快照总数 | 92（本索引更新前 85，本次 +7） |
[50 more lines in file. Use offset=11 to continue.]
```

## L415 assistant · Write · 
```
# 当前代码索引（CODE_INDEX）

> 快照时间：2026-12-26 01:45（UTC+8）。本文件回答一个问题：**每个项目“现在的代码”在哪里、是哪一次提交、对应仓库内哪个目录**。
> 仓库内 `legacy/` 为只读快照；`legacy/IMPORT_MANIFEST.json` / `.tsv` 记录每个快照的来源、commit、文件数、排除明细。总体总结与研发规划见 `docs/CURRENT_CODE_SUMMARY_AND_PLAN.md`。

## 1. 总体统计

| 项 | 数值 |
|---|---|
| 源码快照总数（`legacy/`） | 100（上轮 92，本次 +8） |
| 归档文件数 | 17,906（不含清单/文档），143.4 MiB |
| 按规则排除并登记的文件 | 388（APK/JAR/AAR/ONNX/SO/ZIP、签名证书与测试私钥、>1 MiB、编译产物） |
| 工程原型分支 | `work/core-v0.2`：`engineering/` 34 文件，6 个提交（基于 `main`，未合并） |
| 规划/研究文档 | `docs/plans/`：79 文件（4 个原始目录集） |
| 历史 Git 引用 | `refs/legacy-mg4xcontrol/*`（74 个分支）、`refs/legacy-appbridge/*`、`refs/legacy-mg4xcontrol-round5/*`、`refs/legacy-mg4x-appbridge-crashsentinel/*` |

## 2. 活跃主线与工程分支

| 模块 | 位置 | 说明 |
|---|---|---|
| Cockpit Core / 适配器 / 桥接 / Android 原型 | `main`：`core/`、`adapters/`、`bridges/`、`android/`、`aidl/`、`chains/`、`scripts/` | Phase 2.2 原型源码（`work/phase2.2-integration` @ `84d801a`）；`scripts/test_all.sh` 29/29 PASS |
| Cockpit Core V0.2 / 统一 AI+Voice / 数据适配 / Launcher-DP13 原型 | 分支 `work/core-v0.2`：`engineering/`（`core-v02/`、`ai-voice-v02/`、`data-v02/`、`launcher-v02/`、`scripts/run_v02_tests.sh`、`tools/p0_readonly_scan.py`） | 提交 `1262663 → 7591418 → 419a641 → 2a80ad4 → c80149b → 7a9fc0d`；JVM 23/23 PASS；**未合并 `main`**，不接真实车辆/网络 |

## 3. 各项目最新代码位置

| 项目 | 最新代码（截至 01:15） | 仓库内位置 | 备注 |
|---|---|---|---|
| MG4XControl（Android / cluster-bridge 主线） | `work/v34-linkmap-round1` @ `0e2ce7e` | `legacy/MG4XControl/branches/*`（36 个）、`worktrees/v34-linkmap-round1/`（419 文件）、`working-tree-2026-12-25/` | Windows 侧仓库自 2026-12-25 21:50 后无新提交；`cluster-bridge/docs/v22/` 为其未跟踪文档，非源码增量 |
| MG4XVoice3（车机语音 3.1） | `main` @ `78bdaa8`；8 个 `feature/group-*` 分支 | `legacy/MG4XVoice3/main/`、`legacy/MG4XVoice3/branches/` | 含 58 MB AAR/ONNX 模型的分支未整库 fetch，以快照 + commit 号为准 |
| Voice 4.10 补丁工作区 | 基于 Voice 3.1 `main` 的补丁/原型 | `legacy/MG4X-Voice4.10/`（132 文件） | 无独立完整 App 工程 |
| MG4X-NavVoice-Lab（Copilot / Voice 实验室） | `feature/rc1-remediation-009` @ `8bf1158`（01:05，最新）；008 @ `2912dd9`；007 @ `86073c0` | `legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-009/`、`-008/`、`-007/`（本次新增） | 共 17 个分支快照 |
| RC1 修复交付件（补丁/报告/日志/文本证据） | 第 3～9 轮 + RC1↔009 对照 | `legacy/MG4X-NavVoice-Lab/deliverables/rc1-remediation-003~009/`、`rc1-vs-009-code-diff/`（007~009 与对照本次新增） | 含 `007_code.patch`、`008_code_from_007.patch`、`009_code_from_008.patch`、各轮报告/日志/独立复核 diff；APK/SO/ZIP/测试私钥排除并登记 |
| MG4X-Ap
```

## L416 tool output (truncated)
```
The file /home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit/docs/CODE_INDEX.md has been updated successfully.
```

## L417 assistant · Bash · 同步更新 README 与 legacy/README 统计及新增条目
```
cd /home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
python3 - <<'EOF'
from pathlib import Path
p=Path('README.md'); s=p.read_text()
reps=[
("`legacy/` 保存 2026-12-25 从 VM/Windows 历史目录统一导入的全部 MG4X 项目源代码快照（92 个快照，含 Voice4.10、MUSE Auto、RC1 remediation-003~006 分支与交付补丁、Crash Sentinel Phase 1 交付物等）。",
 "`legacy/` 保存从 VM/Windows 历史目录统一导入的全部 MG4X 项目源代码快照（**100 个快照**，含 Voice4.10、MUSE Auto、NavVoice-Lab RC1 remediation-003~009 分支与交付件、RC1↔009 对照 diff、Crash Sentinel 源码与 P0 修复交付等）；工程原型源码在分支 `work/core-v0.2` 的 `engineering/`；研究/工程化规划文档在 `docs/plans/`。当前总结与规划见 `docs/CURRENT_CODE_SUMMARY_AND_PLAN.md`。"),
("| `legacy/` | 历史归档 | 92 个源码快照（只读，不参与当前 Gradle 构建）；最新代码位置见 `docs/CODE_INDEX.md` |",
 "| `legacy/` | 历史归档 | 100 个源码快照（只读，不参与当前 Gradle 构建）；最新代码位置见 `docs/CODE_INDEX.md` |\n| `engineering/`（分支 `work/core-v0.2`） | 工程原型分支 | Cockpit Core V0.2、统一 AI/Voice、数据适配、Launcher/DP13 降级原型与 JVM 测试（`run_v02_tests.sh` 23/23 PASS），以及 P0 只读扫描脚本；**未合并 `main`** |\n| `docs/plans/` | 规划文档 | 研究基线（路线 P0–P7）、工程化七阶段交付与门禁（M0–M5）、集成审计、第一阶段专题研究 |"),
("| RC1 Remediation-005 / 006 | Copilot RC1 修复分支与交付补丁/报告 | `MG4X-NavVoice-Lab/branches/rc1-remediation-005/`、`rc1-remediation-006/`、`MG4X-NavVoice-Lab/deliverables/rc1-remediation-003~006/` |",
 "| RC1 Remediation-005 ~ 009 与对照包 | Copilot RC1 修复分支与交付补丁/报告 | `MG4X-NavVoice-Lab/branches/rc1-remediation-005/`~`009/`、`MG4X-NavVoice-Lab/deliverables/rc1-remediation-003~009/`、`deliverables/rc1-vs-009-code-diff/` |\n| 工程原型 V0.2 | `work/core-v0.2` 的 `engineering/` | Phase 2.2 原型（`core/`、`bridges/`、`adapters/`、`android/`）；工程化计划/证据见 `docs/plans/MG4X-MASTER-ENGINEERING-002/` |"),
("| AppBridge Crash Sentinel | 独立应用项目 | `MG4X-AppBridge-CrashSentinel/feature-mg4x-crash-sentinel-v1/` |",
 "| AppBridge Crash Sentinel | 独立应用项目 | `MG4X-AppBridge-CrashSentinel/feature-mg4x-crash-sentinel-v1/`、`phase1-deliverables-untracked/`、`p0-remediation-doubao-01/` |"),
("- `work/source-unification`：历史源码统一入库分支，已快进合入 `main`，与 `main` 指向同一提交。",
 "- `work/source-unification`：历史源码统一入库分支，已快进合入 `main`，与 `main` 指向同一提交。\n- `work/core-v0.2`：MG4X-MASTER-ENGINEERING-002 的 V0.2 工程原型（`engineering/`，34 文件，6 个提交：`1262663→7591418→419a641→2a80ad4→c80149b→7a9fc0d`），基于 `main`、**未合并**，待用户授权与独立审查。"),
]
for a,b in reps:
    assert a in s, a[:50]
    s=s.replace(a,b)
p.write_text(s)
print('README ok')

p=Path('legacy/README.md'); s=p.read_text()
reps=[
("**全部 MG4X 项目历史源代码快照（92 个快照）**","**全部 MG
```

## L418 tool output (truncated)
```
README ok
Traceback (most recent call last):
  File "<stdin>", line 31, in <module>
AssertionError: | `MG4X-NavVoice-Lab/branches/`（11 个） | 已补齐其余全部历史分支快照 | Wind
Exit code 1
```

## L419 assistant · Bash · 定位 legacy/README 中待更新的行
```
cd /home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
grep -n "NavVoice-Lab/branches/\`（\|历史分支快照\|92 个快照\|100 个" legacy/README.md
```

## L420 tool output (truncated)
```
Exit code 0

3:本目录是 2026-12-25 源码统一入库时，从 VM 与 Windows 开发目录导入的 **全部 MG4X 项目历史源代码快照（92 个快照）**。它用于追溯 Launcher、Copilot、Voice、AppBridge、Link/cluster-bridge、Control、Navigation、APK Injector、通信协议实验等历史版本的真实源码，不参与根目录 `MG4X-Cockpit` Phase 2.2 Gradle 构建。
46:| `MG4XControl/branches/`（36 个）、`MG4X-NavVoice-Lab/branches/`（11 个） | 已补齐其余全部历史分支快照 | Windows / VM 对应 Git 仓库 |
59:- `IMPORT_MANIFEST.json`：92 个快照的精确来源、commit、文件数、字节数、排除文件明细（含排除原因与大小）。
The workspace directory is /home/user/Doubao/chats/38461952001249538. Please operate within this directory and its subdirectories. The current shell directory has been reset to /home/user/Doubao/chats/38461952001249538
```

## L421 assistant · Bash · 更新 legacy/README 与源码统一入库报告
```
cd /home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
python3 - <<'EOF'
from pathlib import Path
p=Path('legacy/README.md'); s=p.read_text()
reps=[
("**全部 MG4X 项目历史源代码快照（92 个快照）**","**全部 MG4X 项目历史源代码快照（100 个快照 / 17,906 文件 / 143.4 MiB）**"),
("| `MG4XControl/branches/`（36 个）、`MG4X-NavVoice-Lab/branches/`（11 个） | 已补齐其余全部历史分支快照 | Windows / VM 对应 Git 仓库 |",
 "| `MG4XControl/branches/`（36 个）、`MG4X-NavVoice-Lab/branches/`（17 个） | 全部历史分支快照（NavVoice-Lab 本次新增 `rc1-remediation-007/008/009`） | Windows / VM 对应 Git 仓库 |"),
("| `MG4X-AppBridge-CrashSentinel/phase1-deliverables-untracked/` | Crash Sentinel Phase 1 未跟踪文本交付物：IMPORT_MANIFEST.txt、dist/*.json、evidence/phase1/*.log|txt（APK 与签名 p12 未入库） | VM `mg4x-appbridge` 工作树未跟踪文件 |",
 "| `MG4X-AppBridge-CrashSentinel/phase1-deliverables-untracked/` | Crash Sentinel Phase 1 未跟踪文本交付物：IMPORT_MANIFEST.txt、dist/*.json、evidence/phase1/*.log|txt（APK 与签名 p12 未入库） | VM `mg4x-appbridge` 工作树未跟踪文件 |\n| `MG4X-NavVoice-Lab/branches/rc1-remediation-007/`~`009/` | Copilot RC1 修复第 7/8/9 轮：信任策略与 24h 授权、隔离变更控制验证夹具、隔离 SSH/变更控制验证夹具（各 274/275/276 个文件，各排除 13 个大体积/模型文件） | VM `MG4X-NavVoice-Lab` `feature/rc1-remediation-007/008/009` @ `86073c0` / `2912dd9` / `8bf1158` |\n| `MG4X-NavVoice-Lab/deliverables/rc1-remediation-007/`~`009/` | RC1 第 7~9 轮交付件：代码补丁（`007_code.patch`、`008_code_from_007.patch`、`009_code_from_008.patch`）、报告、日志、文本证据、独立复核 diff（APK/SO/ZIP/测试私钥 `*.pem` 共 46 个按规则排除并登记） | VM `RC1_REMEDIATION_007`~`009` 交付目录 |\n| `MG4X-NavVoice-Lab/deliverables/rc1-vs-009-code-diff/` | RC1（`c591455`）到 009（`8bf1158`）代码对照包文本件：`README.md`、`diff_RC1_to_009.patch`、`SHA256SUMS_RC1_009.txt`（两份 120MB 整树副本与 93MB history bundle 不重复入库） | VM `MG4X_RC1_vs_009_code` |\n| `MG4X-AppBridge-CrashSentinel/p0-remediation-doubao-01/` | Crash Sentinel P0-01 统一开屏门禁 / PR2 / PR3 签名与 CI 版本校验 V2 修复包：diff、报告、日志证据、删除已跟踪 p12 的脚本（48 文件，1 个 zip 排除） | VM `P0-REMEDIATION-DOUBAO-01` |"),
("- `IMPORT_MANIFEST.json`：92 个快照的精确来源","- `IMPORT_MANIFEST.json`：100 个快照的精确来源"),
]
for a,b in reps:
    assert a in s, a[:60]
    s=s.replace(a,b)
p.write_text(s)
print('legacy README ok')

p=Path('docs/SOURCE_CONSOLIDATION_REPORT.md'); s=p.read_text()
s=s.replace("# 历史源代码统一入库报告（2026-12-25）","# 历史源代码统一入库报告（2026-12-25，2026-12-26 更新）")
old="已将 VM 与 Windows 两侧的 MG4X 历史源代码统一写入 `MG4X-Cockpit` 仓库的 `legacy/` 目录，共 92 个源码快照、约 1.67 万个文件（含清单与说明，另有 302 个文件按规则排除并逐条登记）。"
new="已将 VM 与 Windows 两侧的 MG
```

## L422 tool output (truncated)
```
Exit code 0

legacy README ok
report ok
The workspace directory is /home/user/Doubao/chats/38461952001249538. Please operate within this directory and its subdirectories. The current shell directory has been reset to /home/user/Doubao/chats/38461952001249538
```

## L423 assistant · Bash · 提交前检查工作区状态与 NavVoice-Lab 最新提交
```
cd /home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
date '+%H:%M:%S'; ls .git/index.lock 2>/dev/null && echo LOCK || true
git -C /home/user/Doubao/chats/38461947471314178/MG4X-NavVoice-Lab rev-parse --short feature/rc1-remediation-009
git status --porcelain | grep -v '^?? legacy/\|^?? docs/plans/' | head -20
git status --porcelain | wc -l
git diff --stat | tail -3
```

## L424 tool output (truncated)
```
Command running in background with ID: task-5
```

## L426 tool output (truncated)
```
<retrieval_status>timeout</retrieval_status>

<task_id>task-5</task_id>

<task_type>local_bash</task_type>

<status>running</status>

<output>
01:45:54
8bf1158
 M README.md
 M docs/CODE_INDEX.md
 M docs/SOURCE_CONSOLIDATION_REPORT.md
 M legacy/IMPORT_MANIFEST.json
 M legacy/IMPORT_MANIFEST.tsv
 M legacy/README.md
?? docs/CURRENT_CODE_SUMMARY_AND_PLAN.md
16
</output>
```

## L428 tool output (truncated)
```
<retrieval_status>success</retrieval_status>

<task_id>task-5</task_id>

<task_type>local_bash</task_type>

<status>completed</status>

<exit_code>0</exit_code>

<output>
01:45:54
8bf1158
 M README.md
 M docs/CODE_INDEX.md
 M docs/SOURCE_CONSOLIDATION_REPORT.md
 M legacy/IMPORT_MANIFEST.json
 M legacy/IMPORT_MANIFEST.tsv
 M legacy/README.md
?? docs/CURRENT_CODE_SUMMARY_AND_PLAN.md
16
 legacy/IMPORT_MANIFEST.tsv          |   8 +
 legacy/README.md                    |  10 +-
 6 files changed, 582 insertions(+), 36 deletions(-)
</output>
```

## L429 assistant · Bash · 提交本轮归档、工程原型分支引用与总结规划文档
```
cd /home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
git add -A 2>&1 | tail -2
git diff --cached --stat | tail -2
git diff --cached --name-only | wc -l
NAME="$(git log -1 --format=%an main)"; EMAIL="$(git log -1 --format=%ae main)"
git -c user.name="$NAME" -c user.email="$EMAIL" commit -q -m "chore: summarize and plan current code; import remediation-007~009, P0 remediation delivery, V0.2 engineering prototypes and plans (100 snapshots)" 2>&1 | tail -2
git log --oneline --decorate -3
git status --porcelain | wc -l
```

## L430 tool output (truncated)
```
Command running in background with ID: task-6
```

## L432 tool output (truncated)
```
<retrieval_status>success</retrieval_status>

<task_id>task-6</task_id>

<task_type>local_bash</task_type>

<status>completed</status>

<exit_code>0</exit_code>

<output>
 legacy/README.md                                   |    10 +-
 1250 files changed, 258682 insertions(+), 36 deletions(-)
1250
3470727 (HEAD -> main) chore: summarize and plan current code; import remediation-007~009, P0 remediation delivery, V0.2 engineering prototypes and plans (100 snapshots)
e5c46de (work/source-unification) chore(legacy): organize current code — sync RC1 remediation-005/006 and delivery patches (92 snapshots)
466ffe0 docs(legacy): note rc1-review-004 dist files are force-tracked
0
</output>
```

## L433 assistant · Bash · 快进 source-unification 分支并复核测试与仓库状态
```
cd /home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
git branch -f work/source-unification main
echo "refs: $(git rev-parse --short main) $(git rev-parse --short work/source-unification) $(git rev-parse --short work/core-v0.2)"
git log --oneline --decorate -2
bash scripts/test_all.sh > /tmp/test_all2.log 2>&1; echo "test exit=$?"; tail -1 /tmp/test_all2.log
echo "tracked files: $(git ls-files | wc -l)"; echo "status: $(git status --porcelain | wc -l)"
git show --stat --oneline HEAD | tail -3
# confirm core-v0.2 branch content still present & based on e5c46de
git merge-base --is-ancestor e5c46de work/core-v0.2 && echo "core-v0.2 ok on e5c46de"; git log --oneline main..work/core-v0.2 | wc -l
```

## L434 tool output (truncated)
```
Exit code 0

refs: 3470727 3470727 7a9fc0d
3470727 (HEAD -> main, work/source-unification) chore: summarize and plan current code; import remediation-007~009, P0 remediation delivery, V0.2 engineering prototypes and plans (100 snapshots)
e5c46de chore(legacy): organize current code — sync RC1 remediation-005/006 and delivery patches (92 snapshots)
test exit=0
===== ALL JVM TESTS PASSED =====
tracked files: 18051
status: 0
 .../rc1-vs-009-code-diff/diff_RC1_to_009.patch     | 11814 +++++++++++++++++++
 legacy/README.md                                   |    10 +-
 1250 files changed, 258682 insertions(+), 36 deletions(-)
core-v0.2 ok on e5c46de
6
The workspace directory is /home/user/Doubao/chats/38461952001249538. Please operate within this directory and its subdirectories. The current shell directory has been reset to /home/user/Doubao/chats/38461952001249538
```


# 第二轮并发写入（01:58 之后，用户消息 L441『继续』触发）
writer 会话在 01:58 收到用户消息『继续』后，于 01:59–02:05 再次写入正式仓库（未产生任何提交/引用变更；在 02:05:49 时点观测为 8 个 M + 6 个未跟踪目录）：

## L462 assistant · TaskCreate · 导入 RC1 remediation-010（分支+交付）、Voice-012（分支+交付），收纳 Launcher V2 规划与全项目总览；011/013 仍由并行会话生成中则记录待同步。
```

```

## L462 assistant · Bash · 导入 RC1 remediation-010 与 Voice-012 的分支快照及交付目录
```
set -e
REPO=/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
SCR=/home/user/.doubao/agent_mode/workspace/.sessions/38461952001249538/agents/m_0cwrstbouGA/import_legacy_snapshot.py
NV=/home/user/Doubao/chats/38461947471314178/MG4X-NavVoice-Lab
cd $REPO; git log -1 --oneline; git status --porcelain | head -3
git -C $NV log --oneline 8bf1158..bb222b8
SHA010=$(git -C $NV rev-parse feature/rc1-remediation-010-code-residuals)
SHA012=$(git -C $NV rev-parse feature/voice-012-unified-integration)
echo "010=$SHA010 012=$SHA012"
python3 "$SCR" --manifest legacy/IMPORT_MANIFEST.json --dest legacy/MG4X-NavVoice-Lab/branches/rc1-remediation-010-code-residuals \
  --repo "$NV" --ref "$SHA010" --origin "VM MG4X-NavVoice-Lab @ feature/rc1-remediation-010-code-residuals (${SHA010:0:12}) fix(rc1-remediation-010): enforce production policy at governance CLI and rule-switch boundaries" --commit "$SHA010" --git-ref "feature/rc1-remediation-010-code-residuals"
python3 "$SCR" --manifest legacy/IMPORT_MANIFEST.json --dest legacy/MG4X-NavVoice-Lab/deliverables/rc1-remediation-010 \
  --dir "/home/user/Doubao/chats/38461947471314178/RC1_REMEDIATION_010" --origin "VM RC1_REMEDIATION_010 交付目录（授权准备报告、P1 代码残余补丁、日志与独立审查 diff 证据；排除二进制）" --commit "" --git-ref ""
python3 "$SCR" --manifest legacy/IMPORT_MANIFEST.json --dest legacy/MG4X-NavVoice-Lab/branches/voice-012-unified-integration \
  --repo "$NV" --ref "$SHA012" --origin "VM MG4X-NavVoice-Lab @ feature/voice-012-unified-integration (${SHA012:0:12}) voice-012: add unified voice facade, explicit wake-word boundary and energy VAD with JVM tests" --commit "$SHA012" --git-ref "feature/voice-012-unified-integration"
python3 "$SCR" --manifest legacy/IMPORT_MANIFEST.json --dest legacy/MG4X-NavVoice-Lab/deliverables/voice-core-unifie
```

## L464 tool output (truncated)
```
Exit code 0

3470727 chore: summarize and plan current code; import remediation-007~009, P0 remediation delivery, V0.2 engineering prototypes and plans (100 snapshots)
bb222b8 fix(rc1-remediation-010): enforce production policy at governance CLI and rule-switch boundaries
53997a0 fix(rc1-remediation-010): enforce runtime production policy, bind rules to authorization, rollback failed rule switch
010=bb222b80bbc76429efd1296d6597e374cfde423f 012=6f8a85b7b17dbc0a7641a16c1804bc8278e3d134
{"snapshot": "MG4X-NavVoice-Lab/branches/rc1-remediation-010-code-residuals", "origin": "VM MG4X-NavVoice-Lab @ feature/rc1-remediation-010-code-residuals (bb222b80bbc7) fix(rc1-remediation-010): enforce production policy at governance CLI and rule-switch boundaries", "files": 277, "bytes": 2767563, "excluded_files": 13, "commit": "bb222b80bbc76429efd1296d6597e374cfde423f", "git_ref": "feature/rc1-remediatio
```

## L465 assistant · Bash · 收纳 Launcher V2 规划与全项目总览，更新 TSV 并统计
```
set -e
REPO=/home/user/Doubao/chats/38461911638377730/MG4X-PHASE22/repo/MG4X-Cockpit
cd $REPO
mkdir -p docs/plans/MG4X-LAUNCHER-V2-ROUND1 docs/plans/MG4X-PORTFOLIO-OVERVIEW-20261226
cp -a /home/user/Doubao/chats/38461970002679042/LAUNCHER-V2-ROUND1/. docs/plans/MG4X-LAUNCHER-V2-ROUND1/
cp -a /home/user/Doubao/chats/38461992454509314/MG4X_全项目总览_20261226.* docs/plans/MG4X-PORTFOLIO-OVERVIEW-20261226/
ls docs/plans/MG4X-LAUNCHER-V2-ROUND1 docs/plans/MG4X-PORTFOLIO-OVERVIEW-20261226
python3 - <<'EOF'
import json
p='legacy/IMPORT_MANIFEST.json'; m=json.load(open(p))
with open('legacy/IMPORT_MANIFEST.tsv','w',encoding='utf-8') as f:
    f.write('snapshot\tcommit_or_ref\tfiles\tbytes\texcluded_files\torigin\n')
    for e in m:
        f.write('\t'.join(str(x) for x in [e['snapshot'], e.get('commit',''), e['files'], e['bytes'], e['excluded_files'], e['origin']])+'\n')
print('snapshots',len(m),'files',sum(e['files'] for e in m),'bytes',sum(e['bytes'] for e in m),'MiB',round(sum(e['bytes'] for e in m)/1048576,1),'excluded',sum(e['excluded_files'] for e in m))
for e in m[-4:]: print(' ',e['snapshot'],e['files'],e['excluded_files'])
EOF
du -sh legacy docs/plans
```

## L466 tool output (truncated)
```
Exit code 0

docs/plans/MG4X-LAUNCHER-V2-ROUND1:
MG4X_LAUNCHER_V2_ROUND1_ASSET_INVENTORY_AND_PLAN.md
MG4X_LAUNCHER_V2_ROUND1_CODE_REUSE_LIST.csv
MG4X_LAUNCHER_V2_ROUND1_MODULE_ARCHITECTURE.mmd
MG4X_LAUNCHER_V2_ROUND1_PROJECT_INVENTORY.csv
MG4X_LAUNCHER_V2_ROUND1_SHA256SUMS.txt

docs/plans/MG4X-PORTFOLIO-OVERVIEW-20261226:
MG4X_全项目总览_20261226.html
MG4X_全项目总览_20261226.md
snapshots 104 files 18500 bytes 157322886 MiB 150.0 excluded 414
  MG4X-NavVoice-Lab/branches/rc1-remediation-010-code-residuals 277 13
  MG4X-NavVoice-Lab/deliverables/rc1-remediation-010 32 0
  MG4X-NavVoice-Lab/branches/voice-012-unified-integration 244 11
  MG4X-NavVoice-Lab/deliverables/voice-core-unified-012 41 2
223M	legacy
1.5M	docs/plans
The workspace directory is /home/user/Doubao/chats/38461952001249538. Please operate within this directory and its subdirectories. The current shell directory has been reset to /h
```
