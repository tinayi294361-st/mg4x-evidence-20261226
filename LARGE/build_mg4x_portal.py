#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a single self-contained HTML portal containing:
- MG4X 全项目总览
- MG4X-REPO-INTEGRITY-INCIDENT-001 全部 9 份交付物（Markdown / CSV）+ 执行记录 + README
- 全部 raw 原始证据
Also emits a consolidated Markdown full-text bundle.
"""
import csv, html, os, re, datetime
import markdown
from bs4 import BeautifulSoup

BASE = "/home/user/Doubao/chats/38461992454509314"
EV = os.path.join(BASE, "MG4X-REPO-INTEGRITY-INCIDENT-001")
OUT_HTML = os.path.join(BASE, "MG4X_统一证据总览_20261226.html")
OUT_MD = os.path.join(BASE, "MG4X_统一证据全文_20261226.md")

def esc(s): return html.escape(s, quote=False)

def md2html(text):
    return markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists", "attr_list"])

def polish(fragment_html):
    soup = BeautifulSoup(fragment_html, "html.parser")
    for t in soup.find_all("table"):
        if t.parent and "tw" in (t.parent.get("class") or []):
            continue
        w = soup.new_tag("div"); w["class"] = "tw"
        t.insert_before(w); w.append(t.extract())
    for a in soup.find_all("a", href=True):
        if a["href"].startswith("http"):
            a["target"] = "_blank"; a["rel"] = "noopener noreferrer"
    return str(soup)

def section(id_, num, title, subtitle, md_text, extra_class=""):
    body = polish(md2html(md_text))
    badge = f'<span class="num">{num}</span>' if num else ''
    return f'''
<section id="{id_}" class="sec {extra_class}">
  <div class="sec-head">
    <div class="sec-title">{badge}<h2>{esc(title)}</h2><a class="anchor" href="#{id_}" aria-label="链接">#</a></div>
    <p class="sec-sub">{esc(subtitle)}</p>
  </div>
  <div class="md">{body}</div>
</section>'''

def read(p): return open(p, encoding="utf-8").read()

def section_with_sub(id_, num, title, subtitle, p):
    return section(id_, num, title, subtitle, read(p))

def build_csv_tables():
    # ---- Worktree inventory (curated) ----
    rows = list(csv.DictReader(open(os.path.join(EV, "WORKTREE_CHANGE_INVENTORY.csv"), encoding="utf-8")))
    inv_html = ['<div class="tw"><table class="tbl tbl-sm" id="tbl-worktree"><thead><tr>'
                '<th>ID</th><th>类型</th><th>路径</th><th class="r">文件数</th><th class="r">字节</th>'
                '<th>SHA-256（前 16 位）</th><th>观察窗口内状态</th><th>01:50:58 处置</th><th>后续（wave2 / ae7369dc）</th>'
                '</tr></thead><tbody>']
    for r in rows:
        sh = (r["sha256_ref_state"] or "")
        sh_disp = (sh[:16] + "…") if len(sh) > 20 and re.fullmatch(r"[0-9a-f]+", sh) else (sh or "—")
        sh_title = f' title="{esc(sh)}"' if sh else ''
        inv_html.append(
            '<tr>'
            f'<td><code>{esc(r["record_id"])}</code></td>'
            f'<td>{esc(r["category"])}</td>'
            f'<td class="path">{esc(r["path"])}</td>'
            f'<td class="r">{esc(r["file_count"])}</td>'
            f'<td class="r">{esc(r["size_bytes_ref_state"])}</td>'
            f'<td><code{sh_title}>{esc(sh_disp)}</code></td>'
            f'<td class="small">{esc(r["observed_state"])}</td>'
            f'<td class="small">{esc(r["resolution_at_015058"])}</td>'
            f'<td class="small">{esc(r["status_at_0210_after_wave2"])}</td>'
            '</tr>')
    inv_html.append('</tbody></table></div>')
    inv_full = esc(read(os.path.join(EV, "WORKTREE_CHANGE_INVENTORY.csv")))
    inv_details = f'''<details class="fold"><summary>查看完整 CSV 原文（19 列 × 17 行，含 blob 前后、diff 行数、mtime、置信度、notes）</summary><pre class="raw">{inv_full}</pre></details>'''

    # ---- Untracked files (full 1243 rows) ----
    rows = list(csv.DictReader(open(os.path.join(EV, "UNTRACKED_FILE_SHA256.csv"), encoding="utf-8")))
    ut_html = ['<div class="toolbar">'
               '<input id="utSearch" type="search" placeholder="筛选 1,243 个文件：输入路径 / SHA-256 / blob / UT-编号…" autocomplete="off">'
               '<span id="utCount" class="muted">显示 1243 / 1243</span>'
               '<button type="button" id="utOnlyBad" class="btn">只看异常（match = NO）</button>'
               '<button type="button" id="utReset" class="btn ghost">重置</button>'
               '</div>']
    ut_html.append('<div class="tw"><table class="tbl tbl-xs" id="tbl-untracked"><thead><tr>'
                   '<th>条目</th><th>相对路径</th><th>类型</th><th class="r">字节</th><th>SHA-256</th>'
                   '<th>git blob OID</th><th>工作树一致</th><th>mtime (CST)</th><th>并入 3470727c</th>'
                   '</tr></thead><tbody>')
    for r in rows:
        match = r["worktree_sha256_match"].strip()
        bad = "NO" if match.upper().startswith("NO") else ""
        cls = ' class="badrow"' if bad else ''
        ut_html.append(
            f'<tr{cls} data-bad="{bad}" data-s="{esc((r["entry_id"]+" "+r["relative_path"]+" "+r["sha256"]+" "+r["git_blob_oid"]).lower())}">'
            f'<td><code>{esc(r["entry_id"])}</code></td>'
            f'<td class="path">{esc(r["relative_path"])}</td>'
            f'<td class="small">{esc(r["file_type"])}</td>'
            f'<td class="r">{esc(r["size_bytes"])}</td>'
            f'<td><code class="hash">{esc(r["sha256"])}</code></td>'
            f'<td><code>{esc(r["git_blob_oid"])}</code></td>'
            f'<td>{"<span class=tag-warn>NO</span>" if bad else "YES"}</td>'
            f'<td class="small">{esc(r["worktree_mtime_cst"])}</td>'
            f'<td class="small">{esc(r["committed_in_3470727c"])}</td>'
            '</tr>')
    ut_html.append('</tbody></table></div>')
    return "".join(inv_html), inv_details, "".join(ut_html)

RAW_DESC = {
 "00_capture_meta.txt": "取证起始元数据（01:51:46；HEAD=3470727c、git 2.34.1）",
 "01_all_refs_0154.txt": "全部本地 refs（49 条，~01:51 首采）",
 "02_reflog_HEAD_raw.txt": ".git/logs/HEAD 原文（含 01:33–01:39 的 checkout / cherry-pick / commit）",
 "03_commit_7a9fc0da_forensics.txt": "7a9fc0da 对象、父提交、祖先检查、diff stat",
 "04_worktree_status_0155.txt": "01:52:07 工作树状态（干净，HEAD=3470727c）",
 "05_commit_3470727c_forensics.txt": "3470727c 对象、6 个修改文件的 blob 与 numstat",
 "06_7a9fc0da_patch_and_chain.txt": "7a9fc0da 完整 patch + 5 个 cherry-pick 列表 + e5c46de..7a9fc0da 合计",
 "07_recheck_0205_state.txt": "02:00–02:03 复核：refs、reflog、mtime、status、count-objects、fsck",
 "08_wave2_state_0205.txt": "02:05:49 第二轮写入现场（8 M + 6 ??）",
 "09_untracked_aggregates.json": "9 个未跟踪条目聚合（文件数/字节/聚合 SHA-256）",
 "10_wave2_untracked_files_sha256.csv": "第二轮 6 个未跟踪目录逐文件 SHA-256",
 "11_wave2_inventory.txt": "第二轮现场 8 M 文件 sha256/大小 + 6 个目录聚合",
 "12_writer_session_evidence.md": "写者会话 38461952001249538 轨迹摘录（L1–L466，命令+输出）",
 "13_e0_observation_extract.md": "E0 观测摘录（01:40:48 / 01:40:54 / 01:45:15）",
 "14_final_state_0213.txt": "02:13:51 最终状态：50 refs、worktree list、ae7369dc、numstat",
 "15_writer_session_tail_L467_484.md": "写者轨迹尾部（post-cutoff：ae7369dc 落盘、voice-013 在途）",
 "16_post_cutoff_state_0217.txt": "02:17:54–02:21:35 post-cutoff 状态：074f58e0、status 0、2 worktrees",
}

def build_raw_section():
    rawdir = os.path.join(EV, "raw")
    names = sorted(os.listdir(rawdir))
    total = sum(os.path.getsize(os.path.join(rawdir, n)) for n in names)
    parts = [f'<div class="toolbar"><button type="button" class="btn" id="rawOpenAll">展开全部</button>'
             f'<button type="button" class="btn ghost" id="rawCloseAll">收起全部</button>'
             f'<span class="muted">{len(names)} 个文件 · {total:,} 字节 · 原文逐字保存</span></div>']
    for n in names:
        p = os.path.join(rawdir, n)
        txt = read(p)
        desc = RAW_DESC.get(n, "")
        parts.append(
            f'<details class="fold rawf" id="raw-{esc(n[:2])}"><summary><span class="mono">{esc(n)}</span>'
            f'<span class="muted"> · {os.path.getsize(p):,} B · {esc(desc)}</span></summary>'
            f'<pre class="raw">{esc(txt)}</pre></details>')
    return "".join(parts), len(names), total

CSS = r'''
:root{
 --bg:#070a0f; --bg2:#0b1017; --panel:#0f1622; --panel2:#131c2b; --line:#223047; --line2:#2e405c;
 --txt:#dfe9f5; --muted:#8ea3ba; --dim:#65798f;
 --accent:#2fe3b4; --accent2:#57b6ff; --amber:#f6b64a; --red:#ff6470; --green:#3bd68b; --purple:#b18cff;
 --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth; scroll-padding-top:16px}
body{margin:0; background:
  radial-gradient(1100px 500px at 85% -10%, rgba(47,227,180,.10), transparent 60%),
  radial-gradient(900px 500px at 10% 0%, rgba(87,182,255,.08), transparent 55%),
  var(--bg);
 color:var(--txt); font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif;
 font-size:15px; line-height:1.68; -webkit-font-smoothing:antialiased}
a{color:var(--accent2); text-decoration:none} a:hover{text-decoration:underline}
code,kbd,pre,.mono{font-family:var(--mono)}
code{background:#162132; border:1px solid #24344c; border-radius:5px; padding:0 5px; font-size:.88em; color:#bfe7ff; word-break:break-word}
pre{margin:0}
pre.raw{background:#0a1019; border:1px solid var(--line); border-radius:10px; padding:14px 16px; overflow-x:auto; font-size:12.5px; line-height:1.55; color:#c9d8ea; white-space:pre-wrap; word-break:break-word; max-height:640px; overflow-y:auto}
/* layout */
.side{position:fixed; left:0; top:0; bottom:0; width:272px; background:linear-gradient(180deg,#0b1119,#080c12); border-right:1px solid var(--line); padding:20px 14px 28px; overflow-y:auto; z-index:50}
.brand{display:flex; align-items:center; gap:10px; padding:2px 8px 14px; border-bottom:1px solid var(--line); margin-bottom:12px}
.logo{width:34px;height:34px;border-radius:9px;background:linear-gradient(135deg,#2fe3b4,#2a8cff);display:flex;align-items:center;justify-content:center;font-weight:800;color:#04121a;font-size:13px}
.brand b{display:block; font-size:14px; letter-spacing:.3px}
.brand small{color:var(--muted); font-size:11px}
.nav{list-style:none; margin:0; padding:0}
.nav li{margin:1px 0}
.nav a{display:flex; align-items:flex-start; gap:8px; padding:6px 9px; border-radius:7px; color:#b6c7da; font-size:13px; line-height:1.35}
.nav a:hover{background:#121c2b; color:#fff; text-decoration:none}
.nav a.active{background:rgba(47,227,180,.12); color:var(--accent); box-shadow:inset 2px 0 0 var(--accent)}
.nav .n{flex:0 0 18px; height:18px; border-radius:5px; background:#1a2740; color:#9fb5cd; font-size:11px; display:inline-flex; align-items:center; justify-content:center; margin-top:1px}
.nav .n.hl{background:rgba(47,227,180,.2); color:var(--accent)}
.nav .grp{margin:14px 9px 4px; font-size:10.5px; letter-spacing:1.4px; color:var(--dim); text-transform:uppercase}
.side-foot{margin-top:16px; padding:10px 9px 0; border-top:1px solid var(--line); font-size:11px; color:var(--dim); line-height:1.6}
main{margin-left:272px; padding:34px 42px 90px; max-width:1500px}
.hero{background:linear-gradient(160deg,rgba(20,32,48,.9),rgba(11,17,26,.92)); border:1px solid var(--line); border-radius:18px; padding:30px 32px 26px; position:relative; overflow:hidden}
.hero::after{content:""; position:absolute; right:-120px; top:-140px; width:420px; height:420px; border-radius:50%; background:radial-gradient(circle, rgba(47,227,180,.16), transparent 65%); pointer-events:none}
.eyebrow{font-size:12px; letter-spacing:2px; text-transform:uppercase; color:var(--accent); font-weight:700}
.hero h1{margin:8px 0 10px; font-size:34px; line-height:1.25; letter-spacing:.3px}
.lede{color:#bcd0e4; max-width:980px; font-size:15.5px; margin:0 0 14px}
.chips{display:flex; flex-wrap:wrap; gap:8px; margin:14px 0 4px}
.chip{font-size:12px; color:#a9bfd6; background:#101a29; border:1px solid var(--line); border-radius:999px; padding:3px 11px}
.chip b{color:#e8f2ff}
.chip.ok{border-color:rgba(59,214,139,.4); color:#9df0c4}
.chip.warn{border-color:rgba(246,182,74,.45); color:#ffd892}
.chip.bad{border-color:rgba(255,100,112,.45); color:#ffb3ba}
.verdict-grid{display:grid; grid-template-columns:repeat(3, minmax(0,1fr)); gap:12px; margin:20px 0 6px}
.vcard{background:#0d1420; border:1px solid var(--line); border-radius:12px; padding:13px 14px 12px; position:relative}
.vcard .k{font-size:12px; color:var(--muted); letter-spacing:.4px}
.vcard .v{font-size:21px; font-weight:800; letter-spacing:.8px; margin:2px 0 5px}
.vcard .d{font-size:12px; color:#93a9c0; line-height:1.55}
.vcard.pass{border-color:rgba(59,214,139,.45)} .vcard.pass .v{color:var(--green)}
.vcard.fail{border-color:rgba(255,100,112,.45)} .vcard.fail .v{color:var(--red)}
.vcard.conf{border-color:rgba(87,182,255,.45)} .vcard.conf .v{color:var(--accent2)}
.vcard.unk{border-color:rgba(246,182,74,.45)} .vcard.unk .v{color:var(--amber)}
.vcard.no{border-color:rgba(255,100,112,.45)} .vcard.no .v{color:var(--red)}
.callout{margin:16px 0 0; border:1px solid rgba(246,182,74,.4); background:rgba(246,182,74,.07); color:#ffe1a8; border-radius:10px; padding:11px 14px; font-size:13px}
.callout b{color:#ffcf78}
.stats{display:grid; grid-template-columns:repeat(6,minmax(0,1fr)); gap:10px; margin-top:16px}
.stat{background:#0b1220; border:1px solid var(--line); border-radius:10px; padding:10px 12px}
.stat .v{font-size:20px; font-weight:800; color:#eaf5ff}
.stat .k{font-size:11px; color:var(--muted)}
/* sections */
.sec{margin-top:38px; background:rgba(13,19,29,.72); border:1px solid var(--line); border-radius:16px; padding:26px 30px 24px; scroll-margin-top:14px}
.sec-head{margin-bottom:8px}
.sec-title{display:flex; align-items:center; gap:10px}
.sec-title h2{margin:0; font-size:22px; letter-spacing:.2px}
.num{width:28px;height:28px;border-radius:8px;background:rgba(47,227,180,.14);border:1px solid rgba(47,227,180,.4);color:var(--accent);font-weight:800;font-size:14px;display:inline-flex;align-items:center;justify-content:center;flex:0 0 auto}
.anchor{color:var(--dim); font-size:16px; margin-left:4px; opacity:.6}
.anchor:hover{color:var(--accent); text-decoration:none; opacity:1}
.sec-sub{margin:4px 0 0; color:var(--muted); font-size:13px}
/* rendered markdown */
.md{color:#d5e2f0; font-size:14.5px}
.md h1{font-size:25px; margin:6px 0 12px; border-bottom:1px solid var(--line); padding-bottom:8px}
.md h2{font-size:19px; margin:26px 0 10px; padding-left:10px; border-left:3px solid var(--accent); color:#eef7ff}
.md h3{font-size:16px; margin:20px 0 8px; color:#e3eefb}
.md h4{font-size:14.5px; margin:16px 0 6px; color:#cfe0f2}
.md p{margin:8px 0}
.md ul,.md ol{padding-left:22px; margin:8px 0}
.md li{margin:4px 0}
.md blockquote{margin:12px 0; padding:9px 14px; border-left:3px solid var(--amber); background:rgba(246,182,74,.07); color:#f3dfb6; border-radius:0 8px 8px 0}
.md blockquote p{margin:4px 0}
.md hr{border:0; border-top:1px solid var(--line); margin:22px 0}
.md strong{color:#f2f9ff}
.md code{white-space:pre-wrap; word-break:break-word}
.md pre{background:#0a1019; border:1px solid var(--line); border-radius:10px; padding:12px 14px; overflow-x:auto; font-size:12.5px; line-height:1.55; color:#c9d8ea; margin:10px 0}
.md pre code{background:none; border:0; padding:0; color:inherit; font-size:inherit}
.tw{overflow-x:auto; margin:10px 0 14px; border:1px solid var(--line); border-radius:10px; background:#0b111b}
.tbl{border-collapse:collapse; width:100%; font-size:13px}
.tbl th{position:sticky; top:0; background:#111b2b; color:#a9c4de; text-align:left; font-weight:600; font-size:12px; letter-spacing:.3px; padding:8px 10px; border-bottom:1px solid var(--line2); white-space:nowrap}
.tbl td{padding:7px 10px; border-bottom:1px solid #172334; vertical-align:top; color:#cfddeb}
.tbl tr:last-child td{border-bottom:0}
.tbl tr:hover td{background:rgba(87,182,255,.045)}
.tbl .r{text-align:right; font-variant-numeric:tabular-nums}
.tbl .small{font-size:12px; color:#a5b9cf}
.tbl .path{font-family:var(--mono); font-size:12px; word-break:break-all}
.tbl-sm{font-size:12.5px; min-width:1180px}
.tbl-xs{font-size:11.8px; min-width:1320px}
.tbl-xs td{padding:5px 8px}
.md table{border-collapse:collapse; width:100%; font-size:13px}
.md th{background:#111b2b; color:#a9c4de; text-align:left; padding:8px 10px; border-bottom:1px solid var(--line2); white-space:nowrap}
.md td{padding:7px 10px; border-bottom:1px solid #172334; vertical-align:top}
.md tr:last-child td{border-bottom:0}
code.hash{font-size:10.8px; word-break:break-all; color:#a9d7f7}
.tag-warn{color:#ffd08a; font-weight:700}
.badrow td{background:rgba(246,182,74,.06)}
.toolbar{display:flex; align-items:center; flex-wrap:wrap; gap:10px; margin:12px 0 10px}
.toolbar input[type=search]{flex:1 1 320px; min-width:240px; background:#0a111c; border:1px solid var(--line2); color:#e6f0fb; border-radius:9px; padding:9px 12px; font-size:13px; outline:none}
.toolbar input[type=search]:focus{border-color:var(--accent); box-shadow:0 0 0 3px rgba(47,227,180,.12)}
.btn{cursor:pointer; background:#14233a; color:#cfe3f8; border:1px solid var(--line2); border-radius:8px; padding:8px 12px; font-size:12.5px}
.btn:hover{border-color:var(--accent); color:#fff}
.btn.ghost{background:transparent}
.muted{color:var(--muted); font-size:12.5px}
.fold{margin:9px 0; border:1px solid var(--line); border-radius:10px; background:#0b111a; overflow:hidden}
.fold>summary{cursor:pointer; padding:10px 14px; font-size:13px; color:#cfe0f3; list-style:none; display:flex; flex-wrap:wrap; gap:6px; align-items:baseline}
.fold>summary::-webkit-details-marker{display:none}
.fold>summary::before{content:"▸"; color:var(--accent); margin-right:2px; transition:transform .15s}
.fold[open]>summary::before{transform:rotate(90deg)}
.fold>summary:hover{background:#101a2a}
.fold>pre.raw{border:0; border-top:1px solid var(--line); border-radius:0; max-height:560px}
.footer{margin-top:44px; color:var(--dim); font-size:12px; text-align:center; line-height:1.8}
.toplink{position:fixed; right:22px; bottom:22px; width:42px; height:42px; border-radius:50%; background:#14243a; border:1px solid var(--line2); color:#d7e9fb; display:flex; align-items:center; justify-content:center; font-size:18px; z-index:60}
.toplink:hover{border-color:var(--accent); color:var(--accent); text-decoration:none}
.mobile-toc{display:none}
@media (max-width:1180px){
 .stats{grid-template-columns:repeat(3,minmax(0,1fr))}
 .verdict-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media (max-width:980px){
 .side{display:none}
 main{margin-left:0; padding:18px 14px 70px}
 .mobile-toc{display:block; position:sticky; top:0; z-index:55; background:rgba(8,12,18,.96); border-bottom:1px solid var(--line); padding:10px 14px; margin:-18px -14px 14px}
 .mobile-toc summary{cursor:pointer; font-size:13px; color:var(--accent); font-weight:700}
 .hero{padding:22px 18px}
 .hero h1{font-size:26px}
 .sec{padding:18px 14px; border-radius:12px}
 .verdict-grid{grid-template-columns:1fr 1fr}
}
@media print{.side,.toplink,.toolbar{display:none} main{margin:0} .sec{break-inside:auto}}
'''

JS = r'''
(function(){
  // active nav highlight
  var links = Array.prototype.slice.call(document.querySelectorAll('.nav a[href^="#"]'));
  var map = {};
  links.forEach(function(a){ var id=a.getAttribute('href').slice(1); var el=document.getElementById(id); if(el) map[id]=a; });
  if('IntersectionObserver' in window){
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(en){
        if(en.isIntersecting && map[en.target.id]){
          links.forEach(function(l){l.classList.remove('active')});
          map[en.target.id].classList.add('active');
        }
      });
    }, {rootMargin:'-20% 0px -70% 0px', threshold:0.01});
    Object.keys(map).forEach(function(id){ io.observe(document.getElementById(id)); });
  }
  // raw fold buttons
  var openAll=document.getElementById('rawOpenAll'), closeAll=document.getElementById('rawCloseAll');
  if(openAll) openAll.addEventListener('click', function(){ document.querySelectorAll('details.rawf').forEach(function(d){d.open=true;}); });
  if(closeAll) closeAll.addEventListener('click', function(){ document.querySelectorAll('details.rawf').forEach(function(d){d.open=false;}); });
  // untracked search
  var inp=document.getElementById('utSearch'), cnt=document.getElementById('utCount');
  var rows = Array.prototype.slice.call(document.querySelectorAll('#tbl-untracked tbody tr'));
  var onlyBad=false;
  function apply(){
    var q=(inp && inp.value || '').trim().toLowerCase();
    var shown=0;
    rows.forEach(function(tr){
      var ok=true;
      if(q && tr.getAttribute('data-s').indexOf(q)===-1) ok=false;
      if(onlyBad && tr.getAttribute('data-bad')!=='NO') ok=false;
      tr.style.display = ok ? '' : 'none';
      if(ok) shown++;
    });
    if(cnt) cnt.textContent = '显示 ' + shown.toLocaleString() + ' / ' + rows.length.toLocaleString();
  }
  if(inp) inp.addEventListener('input', apply);
  var b1=document.getElementById('utOnlyBad'), b2=document.getElementById('utReset');
  if(b1) b1.addEventListener('click', function(){ onlyBad=!onlyBad; b1.classList.toggle('ghost', !onlyBad); apply(); });
  if(b2) b2.addEventListener('click', function(){ onlyBad=false; if(inp) inp.value=''; if(b1) b1.classList.add('ghost'); apply(); });
  // mobile toc links close details
  document.querySelectorAll('.mobile-toc a').forEach(function(a){ a.addEventListener('click', function(){ var d=a.closest('details'); if(d) d.open=false; }); });
})();
'''

def main():
    ov = read(os.path.join(BASE, "MG4X_全项目总览_20261226.md"))
    inv_tbl, inv_details, ut_tbl = build_csv_tables()
    raw_html, n_raw, raw_bytes = build_raw_section()
    sha_text = read(os.path.join(EV, "SHA256SUMS.txt"))

    secs = []
    secs.append(section_with_sub("exec-summary", "①", "INCIDENT_EXECUTIVE_SUMMARY.md — 事件执行摘要", "六项最终判定 · 任务书陈述 vs 仓库现场 · 时间线 · 未跟踪条目汇总", os.path.join(EV, "INCIDENT_EXECUTIVE_SUMMARY.md")))
    secs.append(section_with_sub("git-refs", "②", "GIT_REF_AND_REFLOG_EVIDENCE.md — Git 引用与 reflog 证据", "50 条 refs 全表 · 与基线相比的引用漂移 · .git/logs/HEAD 原文 · fsck", os.path.join(EV, "GIT_REF_AND_REFLOG_EVIDENCE.md")))
    secs.append(section_with_sub("commit-7a", "③", "COMMIT_7A9FC0DA_FORENSIC_REPORT.md — 7a9fc0da 取证报告", "对象本体 · 5 个 cherry-pick 父链 · 祖先关系 · 变更清单 · 与写者会话对账", os.path.join(EV, "COMMIT_7A9FC0DA_FORENSIC_REPORT.md")))
    secs.append(section_with_sub("source-trace", "⑥", "EXECUTION_SOURCE_TRACE.md — 变更来源追踪", "会话 38461952001249538 逐条命令—输出 · CONFIRMED / 推测 / UNKNOWN · 不归责声明", os.path.join(EV, "EXECUTION_SOURCE_TRACE.md")))
    secs.append(section_with_sub("baseline", "⑦", "MAIN_BASELINE_INTEGRITY_REPORT.md — main 基线完整性报告", "e5c46de → 3470727c → ae7369dc → 074f58e0 · 是否适合作为基线", os.path.join(EV, "MAIN_BASELINE_INTEGRITY_REPORT.md")))
    secs.append(section_with_sub("unknowns", "⑧", "UNKNOWN_AND_UNRESOLVED_ITEMS.md — 未解事项与未知清单", "U-01…U-10 · 已知证据 · 影响 · 关闭条件", os.path.join(EV, "UNKNOWN_AND_UNRESOLVED_ITEMS.md")))

    csv4 = f'''
<section id="csv-worktree" class="sec">
  <div class="sec-head">
    <div class="sec-title"><span class="num">④</span><h2>WORKTREE_CHANGE_INVENTORY.csv — 工作树变更清单</h2><a class="anchor" href="#csv-worktree">#</a></div>
    <p class="sec-sub">17 行：WT-01…WT-08（.gitignore 澄清 + 2 个 01:40 现场修改 + 4 个后窗修改 + 1 个新文件） · UT-01…UT-09（9 个未跟踪条目）</p>
  </div>
  {inv_tbl}
  {inv_details}
</section>'''

    csv5 = f'''
<section id="csv-untracked" class="sec">
  <div class="sec-head">
    <div class="sec-title"><span class="num">⑤</span><h2>UNTRACKED_FILE_SHA256.csv — 未跟踪文件逐文件 SHA-256</h2><a class="anchor" href="#csv-untracked">#</a></div>
    <p class="sec-sub">1,243 行（9 个未跟踪目录 / 14,480,722 字节）· 含 mode、类型、大小、SHA-256、git blob OID、工作树比对、mtime、是否并入 3470727c。唯一 <code>worktree_sha256_match=NO</code> 的是 <code>docs/plans/README.md</code>（wave2 时被改）</p>
  </div>
  {ut_tbl}
</section>'''

    raw_sec = f'''
<section id="raw" class="sec">
  <div class="sec-head">
    <div class="sec-title"><span class="num">RAW</span><h2>raw/ — 原始采集证据（{n_raw} 个文件 · {raw_bytes:,} 字节）</h2><a class="anchor" href="#raw">#</a></div>
    <p class="sec-sub">只读命令输出逐字保存；<code>raw/00–14</code> 为主窗口（cutoff 02:14），<code>raw/15–16</code> 为 post-cutoff 追加（02:17:54 第 4 个提交 <code>074f58e0</code>）</p>
  </div>
  {raw_html}
</section>'''

    exec_rec = section_with_sub("exec-record", "LOG", "EXECUTION_RECORD.md — 调查执行记录（含自我披露）", "时间线 · 只读保证 · 文件清单 · 01:35 index.lock 可能的自身来源 · 停止声明", os.path.join(EV, "EXECUTION_RECORD.md"))
    readme = section_with_sub("readme", "IDX", "README.md — 证据目录说明", "一句话结论 · 目录结构 · 复核方法（sha256sum -c / GIT_OPTIONAL_LOCKS=0）", os.path.join(EV, "README.md"))
    sha_sec = f'''
<section id="sha256sums" class="sec">
  <div class="sec-head">
    <div class="sec-title"><span class="num">⑨</span><h2>SHA256SUMS.txt — 证据完整性清单</h2><a class="anchor" href="#sha256sums">#</a></div>
    <p class="sec-sub">对证据目录 27 个文件（9 份交付物 + README + EXECUTION_RECORD + raw/00–16）逐文件 SHA-256；已在生成时执行 <code>sha256sum -c</code> → CHECK_OK</p>
  </div>
  <pre class="raw">{esc(sha_text)}</pre>
</section>'''

    overview_sec = section("overview", "NAV", "MG4X 全项目总览（2026-12-26 01:40 UTC+8 快照）",
                           "统一导航基线：16 个项目条目 · 92 源码快照 · 状态与门禁 · 文件地图 · 阅读入口 · 给 Muse / GPT",
                           ov)

    nav = [
        ("grp", "速览"),
        ("verdict", "◆", "判定与速览", True),
        ("grp", "文档（网页直读）"),
        ("overview", "N", "MG4X 全项目总览", True),
        ("exec-summary", "1", "① 事件执行摘要"),
        ("git-refs", "2", "② Git 引用与 reflog"),
        ("commit-7a", "3", "③ 7a9fc0da 取证"),
        ("source-trace", "6", "⑥ 变更来源追踪"),
        ("baseline", "7", "⑦ main 基线完整性"),
        ("unknowns", "8", "⑧ 未解与未知清单"),
        ("grp", "数据表"),
        ("csv-worktree", "4", "④ 工作树变更清单 CSV"),
        ("csv-untracked", "5", "⑤ 未跟踪文件 SHA-256"),
        ("grp", "证据与记录"),
        ("raw", "R", "raw/ 原始证据（17 文件）"),
        ("exec-record", "L", "执行记录（含自我披露）"),
        ("readme", "I", "README · 复核方法"),
        ("sha256sums", "9", "⑨ SHA256SUMS.txt"),
    ]
    nav_html = []
    for item in nav:
        if item[0] == "grp":
            nav_html.append(f'<li class="grp">{esc(item[1])}</li>')
        else:
            id_, n, label = item[0], item[1], item[2]
            hl = " hl" if len(item) > 3 and item[3] else ""
            nav_html.append(f'<li><a href="#{id_}"><span class="n{hl}">{esc(n)}</span><span>{esc(label)}</span></a></li>')

    body = f'''
<a class="toplink" href="#verdict" title="回到顶部">↑</a>
<aside class="side">
  <div class="brand"><div class="logo">MG4X</div><div><b>统一证据总览</b><small>2026-12-26 · 只读调查 + 导航基线</small></div></div>
  <ul class="nav">{''.join(nav_html)}</ul>
  <div class="side-foot">单页自包含 · 服务端直出 HTML<br>ChatGPT / GPT 打开本页 URL 即可直读全文<br>被调查仓库：MG4X-Cockpit</div>
</aside>
<main>
  <details class="mobile-toc"><summary>☰ 目录（点击展开）</summary><ul class="nav">{''.join(nav_html)}</ul></details>

  <section id="verdict" class="hero">
    <div class="eyebrow">MG4X-REPO-INTEGRITY-INCIDENT-001 · 只读取证 · 统一导航</div>
    <h1>MG4X 证据总览与全项目导航</h1>
    <p class="lede">本页把上一轮《MG4X 全项目总览》（2026-12-26 01:40 UTC+8 快照）与最高优先级只读调查 <b>MG4X-REPO-INTEGRITY-INCIDENT-001</b> 的 9 份交付物、执行记录与全部 raw 原始证据放在同一张单页自包含 HTML 里：<b>ChatGPT / GPT 只要打开本页 URL，即可直接读到全部正文、表格与原始证据，无需下载附件。</b></p>
    <div class="chips">
      <span class="chip">证据 cutoff <b>2026-12-26 02:14 +08</b></span>
      <span class="chip warn">post-cutoff 追加 <b>02:17:54 → 074f58e0</b></span>
      <span class="chip">仓库 <b>MG4X-Cockpit</b>（无 remote）</span>
      <span class="chip bad">本调查不构成任何工程实施授权</span>
    </div>
    <div class="verdict-grid">
      <div class="vcard pass"><div class="k">Git 引用完整性</div><div class="v">PASS</div><div class="d">50 条 refs 全可解析；fsck --connectivity-only exit 0；无历史改写；但有 4 个引用漂移/新增</div></div>
      <div class="vcard fail"><div class="k">main 基线完整性</div><div class="v">FAIL</div><div class="d">e5c46de → 3470727c → ae7369dc → 074f58e0（+3 fast-forward）；任务书基线已非 main，但对象完好、仍是祖先</div></div>
      <div class="vcard fail"><div class="k">工作树完整性</div><div class="v">FAIL</div><div class="d">2 M + 9 ?? → 被 3470727c 收编 → 8 M + 6 ?? → 被 ae7369dc 收编 → 3 M + 2 ?? → 被 074f58e0 收编；反复漂移</div></div>
      <div class="vcard conf"><div class="k">操作来源</div><div class="v">CONFIRMED</div><div class="d">写入来自会话 38461952001249538（m_0cwrstbouGA）的逐条命令+输出；work/launcher-v2-round2 来自 38461970002679042</div></div>
      <div class="vcard unk"><div class="k">无法解释的写入</div><div class="v">UNKNOWN</div><div class="d">U-01 00:48 index.lock 来源不明；U-02 01:35 锁不能排除本调查早期只读 status 副作用；E0 观测细节未对齐</div></div>
      <div class="vcard no"><div class="k">适合继续工程开发</div><div class="v">NO</div><div class="d">冻结门禁 + 基线漂移 + 持续并发写入；仅适合只读审查，且必须用完整 SHA 锚定</div></div>
    </div>
    <div class="callout"><b>交付时已不是 cutoff 状态：</b>02:17:54 写者会话又落盘第 4 个提交 <code>074f58e047bf6a78107ae27e39a9352bf2206147</code>（106 快照，voice-013），<code>main</code> 与 <code>work/source-unification</code> 已指向它；02:21:35 时 <code>status</code> 干净。任何引用前先 <code>GIT_OPTIONAL_LOCKS=0 git rev-parse main</code> 重新核对。</div>
    <div class="stats">
      <div class="stat"><div class="v">50</div><div class="k">本地 refs（9 heads + 41 legacy）</div></div>
      <div class="stat"><div class="v">+3</div><div class="k">main 相对 e5c46de 的提交（含 post-cutoff）</div></div>
      <div class="stat"><div class="v">1,243</div><div class="k">未跟踪文件（9 目录）</div></div>
      <div class="stat"><div class="v">14,480,722</div><div class="k">未跟踪文件字节</div></div>
      <div class="stat"><div class="v">17</div><div class="k">raw 证据文件（00–16）</div></div>
      <div class="stat"><div class="v">9</div><div class="k">规定交付物 + SHA256SUMS</div></div>
    </div>
    <div class="callout" style="border-color:rgba(87,182,255,.4);background:rgba(87,182,255,.07);color:#cbe4ff"><b>冻结条件（照录，未改动）：</b>P0-01 FAIL / OPEN；P0-02 FAIL / OPEN；PR #1 HOLD；PR #2/#3 禁止合并；G0 FAIL；P6 暂停；E1–E7 未授权。DSH 七份独立审查交付物仍须单独完成，本调查不能代替。调查已停止，等待用户审核。</div>
  </section>

  {overview_sec}
  {''.join(secs[:5])}
  {csv4}
  {csv5}
  {secs[5]}
  {raw_sec}
  {exec_rec}
  {readme}
  {sha_sec}

  <div class="footer">
    MG4X-REPO-INTEGRITY-INCIDENT-001 · 只读取证交付 · 证据目录 <code>/home/user/Doubao/chats/38461992454509314/MG4X-REPO-INTEGRITY-INCIDENT-001/</code><br>
    页面生成：2026-12-26（UTC+8）· 单页自包含 HTML · 共 {len(secs)+4} 个内容区
  </div>
</main>'''

    page = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MG4X 统一证据总览 · 全项目总览 + REPO-INTEGRITY-INCIDENT-001（2026-12-26）</title>
<meta name="description" content="MG4X 全项目总览与 MG4X-REPO-INTEGRITY-INCIDENT-001 只读取证全部交付物、原始证据与六项判定（2026-12-26）。">
<style>{CSS}</style>
</head>
<body>
{body}
<script>{JS}</script>
</body>
</html>'''
    open(OUT_HTML, "w", encoding="utf-8").write(page)
    print("HTML written:", OUT_HTML, len(page.encode("utf-8")), "bytes")

    # ---------- consolidated markdown ----------
    parts = []
    parts.append("# MG4X 统一证据全文（GPT 可读纯文本合集）\n\n> 生成时间：2026-12-26（UTC+8）。本文件合并：《MG4X 全项目总览》（2026-12-26 01:40 快照）与只读调查 MG4X-REPO-INTEGRITY-INCIDENT-001 的 9 份交付物（含 SHA256SUMS）、执行记录、README 及 raw/00–16 原始证据。网页版直读：见同批交付的 HTML 页面。\n")
    parts.append("\n---\n\n# 第一部分 · MG4X 全项目总览（2026-12-26 01:40 快照）\n\n" + ov)
    order = [
        ("第二部分 · MG4X-REPO-INTEGRITY-INCIDENT-001 交付物", None),
        ("INCIDENT_EXECUTIVE_SUMMARY.md", os.path.join(EV, "INCIDENT_EXECUTIVE_SUMMARY.md")),
        ("GIT_REF_AND_REFLOG_EVIDENCE.md", os.path.join(EV, "GIT_REF_AND_REFLOG_EVIDENCE.md")),
        ("COMMIT_7A9FC0DA_FORENSIC_REPORT.md", os.path.join(EV, "COMMIT_7A9FC0DA_FORENSIC_REPORT.md")),
        ("EXECUTION_SOURCE_TRACE.md", os.path.join(EV, "EXECUTION_SOURCE_TRACE.md")),
        ("MAIN_BASELINE_INTEGRITY_REPORT.md", os.path.join(EV, "MAIN_BASELINE_INTEGRITY_REPORT.md")),
        ("UNKNOWN_AND_UNRESOLVED_ITEMS.md", os.path.join(EV, "UNKNOWN_AND_UNRESOLVED_ITEMS.md")),
        ("WORKTREE_CHANGE_INVENTORY.csv", os.path.join(EV, "WORKTREE_CHANGE_INVENTORY.csv")),
        ("UNTRACKED_FILE_SHA256.csv", os.path.join(EV, "UNTRACKED_FILE_SHA256.csv")),
        ("SHA256SUMS.txt", os.path.join(EV, "SHA256SUMS.txt")),
        ("README.md", os.path.join(EV, "README.md")),
        ("EXECUTION_RECORD.md", os.path.join(EV, "EXECUTION_RECORD.md")),
    ]
    for title, p in order:
        if p is None:
            parts.append(f"\n---\n\n# {title}\n")
        else:
            t = read(p)
            if p.endswith(".csv") or p.endswith(".txt"):
                parts.append(f"\n---\n\n## {title}\n\n```text\n{t}\n```\n")
            else:
                parts.append(f"\n---\n\n<!-- file: {title} -->\n\n{t}\n")
    parts.append("\n---\n\n# 第三部分 · raw/ 原始证据（00–16）\n")
    for n in sorted(os.listdir(os.path.join(EV, "raw"))):
        t = read(os.path.join(EV, "raw", n))
        parts.append(f"\n## raw/{n}\n\n```text\n{t}\n```\n")
    open(OUT_MD, "w", encoding="utf-8").write("".join(parts))
    print("MD written:", OUT_MD, os.path.getsize(OUT_MD))

if __name__ == "__main__":
    main()