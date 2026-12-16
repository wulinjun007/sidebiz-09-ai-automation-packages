# -*- coding: utf-8 -*-
import json, html, base64, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from _content import REPOS, EXCLUDED
from _sections import S, RISKS, MODELS, EXTRA
E = html.escape
BT = chr(96)
C = dict(paper="#0f3b2d", paper2="#1a5240", ink="#eef1e4", green="#072619", green2="#e9a35a", red="#ff8a66", muted="#a3c2b1", rule="#c98439", ok="#b5e57c", yellow="#d4893b")

repos = []
for i, r in enumerate(REPOS):
    name, sha, date, stars, lic, fit, collab, track, maint, status, mech, borrow, where, ev, cmd, ctrl = r
    repos.append(dict(name=name, sha=sha, date=date, stars=stars, lic=lic, fit=fit, collab=collab, track=track, maint=maint,
                      score=fit+collab+track+maint, status=status, mech=mech, borrow=borrow, where=where, ev=ev, cmd=cmd, ctrl=ctrl))
repos.sort(key=lambda x: (-x["score"], -x["stars"]))
for i, r in enumerate(repos, 1): r["rank"] = i
(ROOT/"samples"/"ranked-repos.json").write_text(json.dumps(repos, ensure_ascii=False, indent=1), encoding="utf-8")

def wrap(t, n):
    import re
    toks = re.findall(r'[A-Za-z0-9_.\-/+:()]+ ?|.', t)
    out, cur, w = [], "", 0.0
    for tk in toks:
        tw = sum(0.56 if ord(c) < 128 else 1 for c in tk)
        if w + tw > n and cur:
            out.append(cur.rstrip()); cur, w = "", 0.0
        cur += tk; w += tw
    if cur: out.append(cur.rstrip())
    return out

def repo_svg(r):
    lanes = [x.split("：", 1)[-1] for x in r["where"].split(" / ")]
    heads = ["客户端", "推理", "交接", "存储"]
    st_col = C["ok"] if r["status"] == "实测通过" else (C["red"] if r["status"] == "实测受限" else C["muted"])
    g = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 300" role="img" aria-label="{E(r["name"])} 结构图" font-family="PingFang SC,Noto Sans SC,Microsoft YaHei,sans-serif">',
         f'<rect width="720" height="300" fill="{C["paper"]}"/>',
         f'<rect x="0" y="0" width="720" height="44" fill="{C["green"]}"/>',
         f'<text x="18" y="28" fill="#eef1e4" font-size="15" font-weight="600">#{r["rank"]:02d}  {E(r["name"])}</text>',
         f'<text x="702" y="28" fill="#e9a35a" font-size="12" text-anchor="end" font-family="IBM Plex Mono,ui-monospace,monospace">{r["sha"]} · {r["date"]}</text>']
    for k in range(4):
        x = 18 + k * 176
        g.append(f'<rect x="{x}" y="62" width="156" height="104" fill="#134a39" stroke="{C["rule"]}" rx="4"/>')
        g.append(f'<text x="{x+10}" y="82" fill="{C["green"]}" font-size="12" font-weight="700">{heads[k]}</text>')
        for j, ln in enumerate(wrap(lanes[k] if k < len(lanes) else "—", 11)[:4]):
            g.append(f'<text x="{x+10}" y="{102+j*17}" fill="{C["ink"]}" font-size="12">{E(ln)}</text>')
        if k < 3:
            g.append(f'<path d="M{x+158} 114 l14 0 m-5 -5 l5 5 l-5 5" stroke="{C["ink"]}" fill="none" stroke-width="1.4"/>')
    cx = 18
    for c in r["ctrl"]:
        w = 14 + len(c) * 7.2
        g.append(f'<rect x="{cx}" y="182" width="{w:.0f}" height="22" fill="none" stroke="{C["green2"]}"/>')
        g.append(f'<text x="{cx+7}" y="197" fill="{C["green2"]}" font-size="12" font-family="IBM Plex Mono,ui-monospace,monospace">{E(c)}</text>')
        cx += w + 8
    bars = [("适配", r["fit"], 40), ("协同", r["collab"], 30), ("追踪", r["track"], 20), ("维护", r["maint"], 10)]
    bx = 18
    for lab, v, mx in bars:
        g.append(f'<text x="{bx}" y="232" fill="{C["muted"]}" font-size="11">{lab} {v}/{mx}</text>')
        g.append(f'<rect x="{bx}" y="240" width="120" height="8" fill="{C["paper2"]}"/><rect x="{bx}" y="240" width="{120*v/mx:.0f}" height="8" fill="{C["green2"]}"/>')
        bx += 140
    g.append(f'<text x="590" y="250" fill="{C["ink"]}" font-size="26" font-weight="700" font-family="IBM Plex Mono,ui-monospace,monospace">{r["score"]}</text>')
    g.append(f'<rect x="560" y="262" width="142" height="26" fill="none" stroke="{st_col}" stroke-width="2" transform="rotate(-3 631 275)"/>')
    g.append(f'<text x="631" y="280" fill="{st_col}" font-size="13" font-weight="700" text-anchor="middle" transform="rotate(-3 631 275)">{E(r["status"])}</text>')
    g.append(f'<text x="18" y="282" fill="{C["muted"]}" font-size="11">★{r["stars"]} · {E(r["lic"])}</text>')
    g.append('</svg>')
    return "\n".join(g)

for r in repos:
    (ROOT/"diagrams"/f"repo-{r['rank']:02d}.svg").write_text(repo_svg(r), encoding="utf-8")

NODES = {"in":(20,150,"触发|表单·飞书·定时"),"parse":(170,150,"统一字段|脱敏"),"gen":(320,150,"remote LLM|分类·摘要"),
         "val":(500,150,"解析|字段校验"),"gate":(660,150,"interrupt|人工审批"),"out":(820,150,"输出|多维表格·通知"),
         "local":(320,40,"fallback|本地规则"),"regen":(500,270,"只重做|被退回的一条")}
EDGES = [("in","parse","n t r"),("parse","gen","n t r"),("gen","val","n r"),("val","gate","n t r"),("gate","out","n t r"),
         ("gen","local","t"),("local","val","t"),("gate","regen","r"),("regen","val","r")]
def branch_svg(inline=False):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 340" role="img" aria-label="正常执行/模型超时/人工退回 三分支总图" class="branch-svg" font-family="PingFang SC,Noto Sans SC,sans-serif">',
         f'<rect width="960" height="340" fill="{C["paper"]}"/>']
    for a, b, cls in EDGES:
        x1, y1, _ = NODES[a]; x2, y2, _ = NODES[b]
        o.append(f'<line class="e {cls}" data-a="{a}" data-b="{b}" x1="{x1+120 if x2>x1 else x1+60}" y1="{y1+20 if x2>x1 else (y1 if y2<y1 else y1+40)}" x2="{x2 if x2>x1 else x2+60}" y2="{y2+20 if x2>x1 else (y2+40 if y2<y1 else y2)}" stroke="{C["rule"]}" stroke-width="2.5"/>')
    for k, (x, y, t) in NODES.items():
        o.append(f'<g class="nd" data-n="{k}"><rect x="{x}" y="{y}" width="120" height="40" rx="5" fill="#134a39" stroke="{C["rule"]}" stroke-width="1.6"/>')
        for j, ln in enumerate((t.split("|") if "|" in t else wrap(t, 9))[:2]):
            o.append(f'<text x="{x+60}" y="{y+17+j*15}" text-anchor="middle" font-size="12" fill="{C["ink"]}">{E(ln)}</text>')
        o.append('</g>')
    o.append(f'<text x="20" y="325" font-size="12" fill="{C["muted"]}">白＝正常执行 · 橙＝模型超时 · 虚线＝人工退回 ｜ 依据：n8n t1/t1b 与 n8n-mcp t2 本机实测；退回重做机制参照方向 06 LangGraph 实测</text></svg>')
    return "\n".join(o)
(ROOT/"diagrams"/"branch-flows.svg").write_text(branch_svg(), encoding="utf-8")

def score_chart():
    h = 26 * len(repos) + 30
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {h}" role="img" aria-label="20 个项目加权得分" font-family="PingFang SC,Noto Sans SC,sans-serif">']
    cols = ["#eef1e4", "#d4893b", "#7fb89a", "#ff8a66"]
    for i, r in enumerate(repos):
        y = 10 + i * 26
        o.append(f'<text x="250" y="{y+14}" text-anchor="end" font-size="12" fill="{C["ink"]}" font-family="IBM Plex Mono,ui-monospace,monospace">{r["rank"]:02d} {E(r["name"])}</text>')
        x = 260
        for v, col in zip([r["fit"], r["collab"], r["track"], r["maint"]], cols):
            w = v * 5.6
            o.append(f'<rect x="{x:.1f}" y="{y+2}" width="{w:.1f}" height="16" fill="{col}"/>'); x += w
        o.append(f'<text x="{x+8:.1f}" y="{y+15}" font-size="12" fill="{C["ink"]}" font-weight="700">{r["score"]}</text>')
        sc = C["red"] if r["status"]=="实测受限" else (C["ok"] if r["status"]=="实测通过" else C["muted"])
        o.append(f'<text x="890" y="{y+15}" text-anchor="end" font-size="11" fill="{sc}">{E(r["status"])}</text>')
    y = 10 + len(repos) * 26
    for j, (lab, col) in enumerate(zip(["业务适配", "本地远程协同", "运行追踪恢复", "维护许可"], cols)):
        o.append(f'<rect x="{260+j*120}" y="{y+4}" width="10" height="10" fill="{col}"/><text x="{274+j*120}" y="{y+13}" font-size="11" fill="{C["muted"]}">{lab}</text>')
    o.append('</svg>')
    return "\n".join(o)

def render_blocks(blocks, md=False):
    out = []
    for b in blocks:
        t = b[0]
        if t == "h3": out.append(f"### {b[1]}" if md else f"<h3>{E(b[1])}</h3>")
        elif t == "p": out.append(b[1] if md else f"<p>{E(b[1])}</p>")
        elif t == "note": out.append(f"> {b[1]}" if md else f'<p class="note">{E(b[1])}</p>')
        elif t in ("ul", "ol"):
            if md: out.append("\n".join((f"{i+1}. " if t == "ol" else "- ") + x for i, x in enumerate(b[1])))
            else: out.append(f"<{t}>" + "".join(f"<li>{E(x)}</li>" for x in b[1]) + f"</{t}>")
        elif t == "table":
            hd, rows = b[1], b[2]
            if md:
                out.append("| " + " | ".join(hd) + " |\n|" + "---|" * len(hd) + "\n" + "\n".join("| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows))
            else:
                out.append('<div class="tw"><table class="ledger"><thead><tr><th class="n">#</th>' + "".join(f"<th>{E(h)}</th>" for h in hd) + "</tr></thead><tbody>" +
                           "".join(f'<tr><td class="n">{i+1:02d}</td>' + "".join(f"<td>{E(str(c))}</td>" for c in r) + "</tr>" for i, r in enumerate(rows)) + "</tbody></table></div>")
        md and out.append("")
    return "\n".join(out)




for key, fn in [("hero", "hero-pcb.jpg"), ("desk", "desk-flow-sm.jpg"), ("hmi", "cockpit-flow-sm.jpg")]:
    b = base64.b64encode((ROOT/"assets"/fn).read_bytes()).decode()
    (ROOT/f"assets-data-{key}.js").write_text("window.IMG=window.IMG||{};window.IMG['" + key + "']='data:image/jpeg;base64," + b + "';", encoding="utf-8")
FULL = json.loads((ROOT/"samples"/"full-shas.json").read_text(encoding="utf-8"))
T1 = json.loads((ROOT/"trials"/"t1_out.json").read_text(encoding="utf-8"))
T1B = json.loads((ROOT/"trials"/"t1b_out.json").read_text(encoding="utf-8"))
T2 = json.loads((ROOT/"trials"/"t2_out.json").read_text(encoding="utf-8"))

UNIFIED = dict(
  task="输入：一句业务需求（例如「表单来的咨询自动分类，记进飞书多维表格，拿不准的让我确认」）。处理：本地生成器出 n8n 骨架，校验器检查，演示数据执行；远程模型负责分类和摘要，超时走本地规则；人工审批可退回单条。输出：工作流 JSON、配置清单、演示记录。",
  deliver=["n8n 工作流 JSON（只含占位符，不含凭据）","配置清单：客户需自备的账号、权限、回调地址","演示执行记录：自动、兜底、人工三条路线","售后边界说明"],
  passc=["校验器 0 错误，对照组必须报错","演示数据执行成功，每条样例进入预期分支","远程模型超时 → 本地规则兜底，流程不中断","人工退回 → 只重做这一条，其余结果保留"])

rounds_path = ROOT/"iterations"/"rounds.json"
ROUNDS = json.loads(rounds_path.read_text(encoding="utf-8")) if rounds_path.exists() else []

VERIFY = [
 ("h3","这个网站的价值"),
 ("ul",["把方向 09 从「接单搭流程」改写成「3 个固定范围、带故障处理的套餐」，并给出 7 天验证方法。",
        "提供一个在线配置器：勾选即生成 n8n 骨架、配置清单和报价草稿，可以直接当作商品详情页的演示。",
        "生成器、校验和演示执行都在本机跑过，结果文件公开在 trials/。",
        "为 HMI 作品集提供「超时降级 + 人工接管」的服务设计案例。"]),
 ("h3","有效性怎么验证"),
 ("table",["要验证什么","指标","数据从哪里来","当前状态"],[
  ["骨架能被 n8n 接受","import:workflow 成功；校验 0 错误","trials/t2_out.json；n8n import 日志","已实测"],
  ["三条路线真的能走通","3 条样例进入自动 / 兜底 / 人工","trials/t1_out.json","已实测"],
  ["重试真的生效","整节点失败重试 3 次后走错误输出","trials/t1b_out.json","已实测"],
  ["飞书事件安全","验签通过才分发，篡改即拒绝","trials/t3_out.json","本地实测；真实 API 未调用"],
  ["客户环境能跑","在客户自己的 n8n 和飞书应用里跑通","首单交付记录","未开始"],
  ["有人愿意付费","7 天咨询 / 成交 / 每单调试时长","平台后台（本人查看）","未上架"]]),
 ("h3","必要性怎么判断"),
 ("ul",["已知证据：闲鱼「阿布AI智能体」全店卖出 1,289（全店累计，不是单品），n8n 定制挂牌 ¥68（挂牌价不等于成交价）；媒体个案企业定制起价 800 元、首月 4 单 3,200 元。",
        "未知：真实客单价、调试与售后耗时、需求持续性。",
        "止损线（建议值）：7 天咨询 <2，或单次调试 >3 小时。成功线（建议值）：咨询 ≥5 且成交 ≥1。以上都是建议值，不是已验证的市场数据。"]),
 ("h3","凭据与数据合规"),
 ("ul",["生成的 JSON 只含 <YOUR_...> 占位符；配置器在页面本地运行，不上传任何输入。",
        "交付时客户自己在 n8n 凭据里填写密钥；卖家不索要、不保存账号密码，不代管服务器。",
        "流程只保留需要的字段（「统一字段与脱敏」节点），测试只用假数据。",
        "不做境外模型账号代注册、API 中转或转售；n8n 采用 Sustainable Use License，按客户自用部署交付，不把 n8n 本身包装成托管服务出售。"]),
 ("h3","证据口径"),
 ("ul",["GitHub 数据取自 2026-12-17 04:33–04:40（上海时间）的查询，Stars 会变化。",
        "月成本 = 月运行次数 × AI 节点数 × 每次 token ÷ 1000 × 单价；单价默认 0.004 元 / 千 token 只是示例值，请按所用模型的官方价格填写。",
        "交付工时、定价、倍数都是建议值或推断，已在原处标注。"])
]

def H(s):
    return f'<header class="sh"><span class="no">{s["no"]}</span><div><h2>{E(s["title"])}</h2><p class="lead">{E(s["lead"])}</p></div></header>'
def stcls(s): return {"实测通过": "ok", "实测受限": "lim"}.get(s, "doc")

def page():
    sec = {s["id"]: s for s in S}
    gh = sec["github"]
    rows = "".join(f'<tr class="{"hot" if r["rank"]<=3 else ""}"><td class="n">{r["rank"]:02d}</td><td><a href="#r{r["rank"]:02d}">{E(r["name"])}</a><br><span class="small">★{r["stars"]} · {E(r["lic"])}</span></td><td class="mono">{r["sha"]}<br><span class="small">{r["date"]}</span></td><td class="mono b">{r["score"]}</td><td><span class="st st-{stcls(r["status"])}">{E(r["status"])}</span></td><td>{E(r["mech"])}</td></tr>' for r in repos)
    cards = "".join(f'<article class="card" id="r{r["rank"]:02d}"><object data="diagrams/repo-{r["rank"]:02d}.svg" type="image/svg+xml" aria-label="{E(r["name"])} 结构图"></object><dl><dt>仓库</dt><dd><a href="https://github.com/{r["name"]}">github.com/{E(r["name"])}</a> · <a href="https://github.com/{r["name"]}/commit/{FULL.get(r["name"], r["sha"])}">commit {r["sha"]}</a></dd><dt>核心机制</dt><dd>{E(r["mech"])}</dd><dt>可借用</dt><dd>{E(r["borrow"])}</dd><dt>位置与调度</dt><dd>{E(r["where"])}</dd><dt>证据</dt><dd>{E(r["ev"])}</dd><dt>试跑指令</dt><dd><code>{E(r["cmd"])}</code></dd></dl></article>' for r in repos)
    excl = "、".join(f"{k}（{v}）" for k, v in EXCLUDED.items())
    gh_html = H(gh) + f'''
<div class="unified"><h3>统一样题</h3><p>{E(UNIFIED["task"])}</p>
<div class="two"><div><h4>交付物</h4><ul>{"".join(f"<li>{E(x)}</li>" for x in UNIFIED["deliver"])}</ul></div>
<div><h4>通过标准</h4><ol>{"".join(f"<li>{E(x)}</li>" for x in UNIFIED["passc"])}</ol></div></div>
<ul class="small"><li>查询方式：按 n8n、Coze、飞书、开源自动化平台、持久化执行、模型网关六类列候选，再用 repo: 精确核验 Stars、许可证和归档状态。</li><li>候选 25 个，实纳 20 个。排除 5 个：<ul>{"".join(f"<li>{E(k)}：{E(v)}</li>" for k, v in EXCLUDED.items())}</ul></li><li>评分：业务适配 40 + 本地与远程协同 30 + 运行追踪与恢复 20 + 维护与许可 10。非 OSI、附加条件或混合许可证在最后一项扣分。</li></ul></div>
<h3>加权得分</h3><div class="chart">{score_chart()}</div>
<h3>排名总表</h3>
<div class="tw"><table class="ledger dense"><thead><tr><th class="n">#</th><th>项目</th><th>commit</th><th>得分</th><th>状态</th><th>核心机制</th></tr></thead><tbody>{rows}</tbody></table></div>
<h3>三分支总图</h3>
<div class="branch" id="branch"><div class="tabs" role="tablist">
<button class="on" data-b="n" role="tab">正常执行</button><button data-b="t" role="tab">模型超时</button><button data-b="r" role="tab">人工退回</button>
<button class="step" id="stepBtn">逐步播放 ▸</button></div>
<div class="svgwrap">{branch_svg(True)}</div>
<p id="branchNote" class="note"></p></div>
<h3>Top 3 试跑结果</h3>
<div class="tw"><table class="ledger"><thead><tr><th class="n">#</th><th>项目</th><th>做了什么</th><th>结果</th></tr></thead><tbody>
<tr><td class="n">01</td><td>n8n 2.50.14（npm 本地安装，无 Docker）</td><td>import:workflow 导入演示流程和两份骨架；execute --id 用 3 条假数据执行；另做整节点失败的重试对照（t1b）</td><td><span class="st st-ok">实测通过</span> 执行 {T1["ms"]} ms，3 条分别进入自动 / 兜底 / 人工；t1b 重试 3 次用时 {T1B["remote_ms"][0]} ms 后走错误输出。发现：单条数据报错直接进错误输出，不触发节点重试</td></tr>
<tr><td class="n">02</td><td>n8n-mcp {E(T2["version"])}</td><td>stdio JSON-RPC 调用 validate_workflow，校验完整骨架、精简骨架和演示流程；另放一份故意写坏的对照组</td><td><span class="st st-ok">实测通过</span> 3 份 valid，0 错误 0 警告，用时 {T2["ms"]} ms；对照组报 4 个错误（未知节点、悬空连接、表达式括号）</td></tr>
<tr><td class="n">03</td><td>飞书 node-sdk 1.78.0</td><td>用临时生成的测试密钥在本地加密事件，测 challenge、验签分发、篡改签名</td><td><span class="st st-lim">实测受限</span> challenge 正确；正确签名的消息被分发；篡改签名被拒绝。设置 Encrypt Key 后不再比对 Verification Token。真实 API 需要自建应用凭据，未调用</td></tr>
</tbody></table></div>
<p class="note">最值得移植的一项机制：<b>n8n 的 onError=continueErrorOutput + retryOnFail</b>。每个外部调用节点自带「重试 → 仍失败走第二个出口」，兜底和人工分支直接连在这个出口上，不用另写错误工作流。注意：它只对整节点失败生效，单条数据的错误需要在节点内自己判断。</p>
<h3>逐项图解与试跑指令</h3><div class="cards">{cards}</div>
'''
    risks_html = H(dict(no="07", title="20 项风险：方向 09 × HMI 主线", lead="每一项给出在本方向上的具体做法和可检测信号。")) + '<div class="tw"><table class="ledger dense"><thead><tr><th class="n">#</th><th>风险</th><th>本方向做法</th><th>检测信号</th></tr></thead><tbody>' + "".join(f'<tr><td class="n">{i+1:02d}</td><td class="b">{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td></tr>' for i, (a, b, c) in enumerate(RISKS)) + "</tbody></table></div>"
    models_html = H(dict(no="08", title="20 个思维模型核对", lead="逐项对照网站内容；原清单缺少自动化与数据合规专用的模型，补充 6 个。")) + '<div class="tw"><table class="ledger dense"><thead><tr><th class="n">#</th><th>模型</th><th>在方向 09 的落点</th><th>核对</th></tr></thead><tbody>' + "".join(f'<tr><td class="n">{i+1:02d}</td><td class="b">{E(a)}</td><td>{E(b)}</td><td class="mono">{E(c)}</td></tr>' for i, (a, b, c) in enumerate(MODELS)) + '</tbody></table></div><h3>补充模型</h3><div class="tw"><table class="ledger"><thead><tr><th class="n">+</th><th>模型</th><th>怎么用</th></tr></thead><tbody>' + "".join(f'<tr><td class="n">+{i+1}</td><td class="b">{E(a)}</td><td>{E(b)}</td></tr>' for i, (a, b) in enumerate(EXTRA)) + "</tbody></table></div>"
    rounds_html = H(dict(no="09", title="去 AI 味：5 轮迭代记录", lead="每轮写发现、改动和检查结果。检查由脚本或截图完成，原始记录见 iterations/ROUND_LOG.md。")) + '<ol class="rounds">' + "".join(f'<li><b>R{x["r"]} · {E(x["title"])}</b><p>发现：{E(x["found"])}</p><p>改动：{E(x["change"])}</p><p class="mono small">检查：{E(x["check"])} → {E(x["result"])}</p></li>' for x in ROUNDS) + "</ol>"
    tool_html = '''<header class="sh"><span class="no">05</span><div><h2>套餐配置器</h2><p class="lead">勾选触发源、处理节点和输出，右侧实时画出流程板，并计算节点数、月调用成本和交付工时，同时检查重试、超时兜底和人工退回是否齐全。生成的 n8n JSON 只含占位符，凭据要你自己在 n8n 里填。全部在浏览器本地计算，不上传。</p></div></header>
<div class="cfg"><div class="cfg-grid"><div class="pick">
<fieldset><legend>触发源</legend><div id="gTrig" class="pads"></div></fieldset>
<fieldset><legend>处理节点</legend><div id="gProc" class="pads"></div></fieldset>
<fieldset><legend>输出</legend><div id="gOut" class="pads"></div></fieldset>
<fieldset><legend>故障处理</legend><div class="pads"><label class="pad"><input type="checkbox" id="oFb" checked><span>超时兜底（本地规则）</span></label><label class="pad"><input type="checkbox" id="oRet" checked><span>人工退回只重做这一条</span></label></div></fieldset>
<fieldset><legend>成本参数</legend>
<label class="num">月运行次数 <b id="runsV" class="mono"></b><input type="range" id="runs" min="50" max="5000" step="50" value="600"></label>
<label class="num">每次调用 token <input type="number" id="tok" value="1500" min="100" step="100"></label>
<label class="num">每千 token 单价（元）<input type="number" id="price" value="0.004" min="0" step="0.001"><span class="small">示例值，按你用的模型官方价填写</span></label>
</fieldset></div>
<div class="board-col"><div class="board" id="board"></div>
<div class="meters" id="meters"></div><ul class="checks" id="checks"></ul>
<div class="outs"><div class="tabs" id="outTabs"><button data-o="json" class="on">n8n JSON</button><button data-o="list">配置清单</button><button data-o="quote">报价草稿</button></div>
<pre id="code" class="code" tabindex="0"></pre><div class="btns"><button id="copy" class="btn ghost">复制</button><button id="dl" class="btn">下载当前内容</button></div>
<p class="small">提示：下载的 JSON 可在 n8n 里「Import from File」。导入后逐个打开标注了凭据的节点，绑定你自己的凭据；Webhook 地址由 n8n 生成。</p></div></div></div></div>'''
    toc = "".join(f'<a href="#{a}">{b}</a>' for a, b in [("tool","05 配置器"),("brief","01 需求"),("salary","02 年薪"),("github","03 GitHub"),("principles","04 七问"),("scale","06 百倍"),("risks","07 风险"),("models","08 模型"),("rounds","09 迭代"),("verify","10 验证")])
    body = [f'''<section id="top" class="hero"><div class="hero-txt"><p class="kicker">SIDEBIZ · 09 · AI AUTOMATION PACKAGES</p>
<h1>自动化流程，<br>坏了<span class="cu">谁来兜</span>？</h1>
<p>小团队找人搭 n8n、Coze 或飞书自动化，最怕两件事：报价说不清，上线后一出错就没人管。这里研究的是：怎样把常见需求做成 <b>3 个固定范围的套餐</b>，每个都自带<b>重试、超时兜底和人工退回</b>，凭据由客户自己填，再用 7 天验证有没有人买。</p>
<ul class="facts"><li><b>3/3</b><span>样例走对分支<br>n8n 本机执行</span></li><li><b>0</b><span>校验错误<br>3 份工作流</span></li><li><b>20</b><span>个 GitHub 项目<br>许可证逐个核查</span></li></ul>
<nav class="toc">{toc}</nav></div>
<figure class="hero-img"><img data-img="hero" alt="哑光绿色电路板，铜色走线连接左侧四个输入焊盘、中间三颗芯片和右侧两个输出接口" width="1280" height="720"><figcaption>示意图（AI 生成）</figcaption></figure></section>''']
    body.append(f'<section id="tool">{tool_html}</section>')
    body.append(f'<section id="brief">{H(sec["brief"])}{render_blocks(sec["brief"]["blocks"])}<figure class="inline-img"><img data-img="desk" alt="书桌上的笔记本电脑显示节点连线图，旁边是打勾的检查清单和电路板杯垫" width="640" height="480"><figcaption>交付时连同检查清单一起给客户（示意图，AI 生成）</figcaption></figure></section>')
    body.append(f'<section id="salary">{H(sec["salary"])}{render_blocks(sec["salary"]["blocks"])}</section>')
    body.append(f'<section id="github">{gh_html}</section>')
    body.append(f'<section id="principles">{H(sec["principles"])}{render_blocks(sec["principles"]["blocks"])}</section>')
    body.append(f'<section id="scale">{H(sec["scale"])}{render_blocks(sec["scale"]["blocks"])}<figure class="inline-img"><img data-img="hmi" alt="黄昏车内中控屏上显示三条分支的抽象流程线，驾驶员的手放在旁边" width="640" height="480"><figcaption>座舱服务同样要处理超时、降级和交给人（示意图，AI 生成）</figcaption></figure></section>')
    body.append(f'<section id="risks">{risks_html}</section>')
    body.append(f'<section id="models">{models_html}</section>')
    body.append(f'<section id="rounds">{rounds_html}</section>')
    body.append(f'<section id="verify" class="verify">{H(dict(no="10", title="价值、有效性与数据验证", lead="本页是全站唯一的验证说明页。"))}{render_blocks(VERIFY)}<p class="small">长文：<a href="report.md">report.md</a> · 数据：<a href="samples/ranked-repos.json">ranked-repos.json</a> · <a href="samples/verified-repos.json">verified-repos.json</a> · 试跑输出：<a href="trials/t1_out.json">t1</a> / <a href="trials/t1b_out.json">t1b</a> / <a href="trials/t2_out.json">t2</a> / <a href="trials/t2b_out.json">t2b</a> / <a href="trials/t3_out.json">t3</a> · 工作流：<a href="samples/workflows/skeleton-full.json">完整骨架</a> / <a href="samples/workflows/t1-demo.json">演示流程</a> · 生成器：<a href="samples/wf-builder.js">wf-builder.js</a> · 迭代：<a href="iterations/ROUND_LOG.md">ROUND_LOG.md</a></p></section>')
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>09 · AI 自动化工作流轻量套餐配置</title>
<meta name="description" content="n8n / Coze / 飞书 AI 自动化轻量套餐：在线配置器生成 n8n 骨架，20 个 GitHub 项目许可证核查，n8n 与 n8n-mcp 本机实测，7 天验证方案。">
<link rel="icon" href="data:,"><link rel="stylesheet" href="styles.css"></head><body>
{"".join(body)}
<footer><span>方向 09 · 2026-12-17 · 证据口径见 #verify</span><a href="#top">回到顶部 ↑</a></footer>
<script src="samples/wf-builder.js"></script><script src="assets-data-hero.js"></script><script src="assets-data-desk.js"></script><script src="assets-data-hmi.js"></script><script src="app.js"></script></body></html>'''
(ROOT/"index.html").write_text(page(), encoding="utf-8")

md = ["# 方向 09｜AI 自动化工作流（n8n / Coze / 飞书）轻量套餐配置 — 完整报告", "", "在线：https://wulinjun007.github.io/sidebiz-09-ai-automation-packages/", ""]
for s in S:
    md.append(f"## {s['no']} {s['title']}"); md.append(s["lead"]); md.append("")
    if s["id"] == "github":
        md.append("### 统一样题"); md.append(UNIFIED["task"]); md.append(""); md.append("**交付物**"); md += [f"- {x}" for x in UNIFIED["deliver"]]
        md.append(""); md.append("**通过标准**"); md += [f"{i+1}. {x}" for i, x in enumerate(UNIFIED["passc"])]
        md.append("\n候选 25 个，排除：" + "；".join(f"{k}（{v}）" for k, v in EXCLUDED.items()) + "。实纳 20 个。\n")
        md.append("| # | 项目 | commit | 日期 | ★ | 许可 | 适配/协同/追踪/维护 | 总分 | 状态 |\n|---|---|---|---|---|---|---|---|---|")
        md += [f"| {r['rank']} | [{r['name']}](https://github.com/{r['name']}) | {r['sha']} | {r['date']} | {r['stars']} | {r['lic']} | {r['fit']}/{r['collab']}/{r['track']}/{r['maint']} | {r['score']} | {r['status']} |" for r in repos]
        md.append(f"\n### Top 3 试跑\n- n8n：实测通过（t1：3 条样例进入自动/兜底/人工，{T1['ms']} ms；t1b：整节点失败重试 3 次 {T1B['remote_ms'][0]} ms 后走错误输出；单条错误不触发重试）\n- n8n-mcp：实测通过（t2：3 份 valid、0 错误；t2b 对照组 4 个错误）\n- 飞书 node-sdk：实测受限（t3：challenge、验签分发、篡改拒绝通过；真实 API 未调用）\n")
        for r in repos:
            md += ["", f"#### #{r['rank']:02d} {r['name']}", f"- 核心机制：{r['mech']}", f"- 可借用：{r['borrow']}", f"- 位置与调度：{r['where']}", f"- 证据：{r['ev']}", f"- 图：diagrams/repo-{r['rank']:02d}.svg", f"- 试跑：{BT}{r['cmd']}{BT}"]
        md.append("\n最值得移植：n8n 的 onError=continueErrorOutput + retryOnFail（只对整节点失败生效）。三分支总图：diagrams/branch-flows.svg。\n")
    else:
        md.append(render_blocks(s["blocks"], md=True)); md.append("")
    if s["id"] == "principles":
        md.append("## 05 网站与配置器"); md.append("套餐配置器：4 类触发、3 类处理、2 类输出可勾选；实时画出流程板，计算节点数、月调用成本（单价为示例值）、交付工时；检查重试、超时兜底、人工退回是否齐全；生成 n8n JSON（仅占位符）、配置清单、报价草稿，可复制下载。视觉：PCB 电路板（哑光阻焊绿 + 铜色走线 + 白色丝印）。部署：gh-pages 分支，无自定义 Actions。\n")
md.append("## 07 20 项风险\n\n| # | 风险 | 做法 | 检测信号 |\n|---|---|---|---|"); md += [f"| {i+1} | {a} | {b} | {c} |" for i, (a, b, c) in enumerate(RISKS)]
md.append("\n## 08 思维模型\n\n| # | 模型 | 落点 | 核对 |\n|---|---|---|---|"); md += [f"| {i+1} | {a} | {b} | {c} |" for i, (a, b, c) in enumerate(MODELS)]
md.append("\n补充："); md += [f"- {a}：{b}" for a, b in EXTRA]
md.append("\n## 09 五轮迭代"); md += [f"- R{x['r']} {x['title']}：{x['change']}（检查：{x['check']} → {x['result']}）" for x in ROUNDS]
md.append("\n## 10 价值、有效性与数据验证\n"); md.append(render_blocks(VERIFY, md=True))
(ROOT/"report.md").write_text("\n".join(md), encoding="utf-8")
print("built", len(repos), (ROOT/"index.html").stat().st_size, (ROOT/"report.md").stat().st_size)
