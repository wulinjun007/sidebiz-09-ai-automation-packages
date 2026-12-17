#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the static site: index.html + design-references.html.

Data sources kept in-repo: samples/ranked-repos.json, samples/full-shas.json,
trials/*.json, iterations/rounds.json, design-repos.json.
Run: python3 build_site.py
"""
from pathlib import Path
import html
import json

ROOT = Path(__file__).resolve().parent
E = html.escape


def esc(value):
    return html.escape(str(value), quote=True)


def fmt_stars(n):
    if n >= 1000:
        return f"{n / 1000:.1f}k"
    return str(n)


def status_cls(status):
    return {"实测通过": "ok", "实测受限": "lim"}.get(status, "doc")


def icon(name, size=16, cls="icon"):
    paths = {
        "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
        "arrow-up-right": '<path d="M7 17 17 7M8 7h9v9"/>',
        "check": '<path d="M20 6 9 17l-5-5"/>',
        "play": '<path d="M8 5v14l11-7Z"/>',
        "replay": '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/>',
        "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
        "copy": '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>',
        "download": '<path d="M12 3v12M7 10l5 5 5-5M4 21h16"/>',
        "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
        "close": '<path d="M6 6l12 12M18 6 6 18"/>',
        "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
        "shield": '<path d="M12 3 4.5 6v5.5c0 4.4 3 7.8 7.5 9.5 4.5-1.7 7.5-5.1 7.5-9.5V6Z"/><path d="m9 12 2 2 4-4"/>',
        "refresh": '<path d="M20 11a8 8 0 0 0-14.9-3M4 4v4h4"/><path d="M4 13a8 8 0 0 0 14.9 3M20 20v-4h-4"/>',
        "branch": '<circle cx="6" cy="5" r="2"/><circle cx="6" cy="19" r="2"/><circle cx="18" cy="9" r="2"/><path d="M6 7v10M6 15c0-3 12-1 12-4"/>',
        "undo": '<path d="M9 7 4 12l5 5"/><path d="M4 12h10a6 6 0 0 1 0 12h-2"/>',
        "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
        "key": '<circle cx="8" cy="15" r="4"/><path d="m11 12 9-9M16 7l2 2M19 4l2 2"/>',
        "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18 14 14 0 0 1 0-18Z"/>',
        "spark": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M18 6l-2.5 2.5M8.5 15.5 6 18"/>',
        "layers": '<path d="m12 3 9 5-9 5-9-5Z"/><path d="m3 13 9 5 9-5"/>',
        "code": '<path d="m8 8-4 4 4 4M16 8l4 4-4 4M14 5l-4 14"/>',
        "alert": '<path d="M12 4 2.5 20h19Z"/><path d="M12 10v4M12 17h.01"/>',
    }
    return (
        f'<svg class="{cls}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" '
        f'aria-hidden="true">{paths[name]}</svg>'
    )


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
REPOS = json.loads((ROOT / "samples/ranked-repos.json").read_text(encoding="utf-8"))
FULL_SHAS = json.loads((ROOT / "samples/full-shas.json").read_text(encoding="utf-8"))
T1 = json.loads((ROOT / "trials/t1_out.json").read_text(encoding="utf-8"))
T1B = json.loads((ROOT / "trials/t1b_out.json").read_text(encoding="utf-8"))
T2 = json.loads((ROOT / "trials/t2_out.json").read_text(encoding="utf-8"))
T2B = json.loads((ROOT / "trials/t2b_out.json").read_text(encoding="utf-8"))
T3 = json.loads((ROOT / "trials/t3_out.json").read_text(encoding="utf-8"))
ROUNDS = json.loads((ROOT / "iterations/rounds.json").read_text(encoding="utf-8"))
DESIGN = json.loads((ROOT / "design-repos.json").read_text(encoding="utf-8"))

CATEGORY = {
    "n8n-io/n8n": "workflow",
    "czlonkowski/n8n-mcp": "quality",
    "larksuite/node-sdk": "quality",
    "langchain-ai/langgraph": "recovery",
    "activepieces/activepieces": "workflow",
    "larksuite/lark-openapi-mcp": "quality",
    "langgenius/dify": "workflow",
    "coze-dev/coze-studio": "workflow",
    "temporalio/temporal": "recovery",
    "triggerdotdev/trigger.dev": "recovery",
    "kestra-io/kestra": "workflow",
    "windmill-labs/windmill": "workflow",
    "node-red/node-red": "workflow",
    "BerriAI/litellm": "gateway",
    "inngest/inngest": "recovery",
    "coze-dev/coze-loop": "quality",
    "huginn/huginn": "workflow",
    "enescingoz/awesome-n8n-templates": "workflow",
    "coze-dev/coze-js": "quality",
    "Zie619/n8n-workflows": "workflow",
}
CAT_META = {
    "workflow": ("工作流平台", "flow"),
    "quality": ("校验与安全", "check"),
    "recovery": ("运行与恢复", "loop"),
    "gateway": ("模型网关", "gateway"),
}
for repo in REPOS:
    repo["category"] = CATEGORY[repo["name"]]
    repo["category_cn"] = CAT_META[repo["category"]][0]
    repo["sha_full"] = FULL_SHAS.get(repo["name"], repo["sha"])


def arch_cells(where):
    layers = [x.strip() for x in where.split(" / ")]
    heads = ["客户端", "推理", "交接", "存储"]
    out = []
    for i, head in enumerate(heads):
        raw = layers[i] if i < len(layers) else ""
        val = raw.split("：", 1)[-1] if raw else "—"
        out.append((head, val))
    return out


# ---------------------------------------------------------------------------
# Shared chrome
# ---------------------------------------------------------------------------
def header(page="home"):
    pre = "" if page == "home" else "index.html"
    nav = [
        (f"{pre}#why", "why", "为什么"),
        (f"{pre}#plans", "plans", "套餐"),
        (f"{pre}#configurator", "configurator", "配置器"),
        (f"{pre}#repos", "repos", "项目"),
        (f"{pre}#global", "global", "全球"),
        (f"{pre}#validate", "validate", "7 天验证"),
    ]
    links = "".join(f'<a href="{href}" data-nav="{key}">{label}</a>' for href, key, label in nav)
    mobile_links = "".join(f'<a href="{href}">{label}</a>' for href, _, label in nav)
    design_href = "design-references.html" if page == "home" else "index.html"
    design_label = "设计基准" if page == "home" else "返回首页"
    return f'''<a class="skip-link" href="#main">跳到主要内容</a>
<header class="site-header" data-header>
  <div class="container nav-wrap">
    <a class="brand" href="{pre}#top" aria-label="兜底 09 首页">
      <span class="brand-mark" aria-hidden="true">9</span>
      <span class="brand-word">兜底<span class="brand-en">FALLBACK 09</span></span>
    </a>
    <nav class="primary-nav" aria-label="主导航">{links}</nav>
    <div class="nav-actions">
      <a class="nav-quiet" href="{design_href}">{design_label}</a>
      <a class="btn btn-primary btn-small" href="{pre}#configurator">开始配置</a>
      <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="mobile-menu" aria-label="打开菜单">
        <span></span><span></span>
      </button>
    </div>
  </div>
  <nav class="mobile-menu" id="mobile-menu" aria-label="移动端导航" hidden>
    {mobile_links}
    <a href="{design_href}">{design_label}</a>
  </nav>
</header>'''


def footer(page="home"):
    pre = "" if page == "home" else "index.html"
    return f'''<footer class="site-footer">
  <div class="container">
    <div class="footer-top">
      <div class="footer-brand">
        <a class="brand brand-footer" href="{pre}#top" aria-label="兜底 09 首页">
          <span class="brand-mark" aria-hidden="true">9</span>
          <span class="brand-word">兜底<span class="brand-en">FALLBACK 09</span></span>
        </a>
        <p>让 AI 自动化不只好用，<br>坏了也有人兜底。</p>
      </div>
      <div class="footer-col">
        <h4>产品</h4>
        <a href="{pre}#plans">三款套餐</a>
        <a href="{pre}#configurator">套餐配置器</a>
        <a href="{pre}#why">三条故障路线</a>
        <a href="{pre}#validate">7 天验证</a>
      </div>
      <div class="footer-col">
        <h4>研究</h4>
        <a href="{pre}#repos">20 个 GitHub 项目</a>
        <a href="{pre}#global">全球自动化赛道</a>
        <a href="{pre}#proof">本机实测数据</a>
        <a href="report.md">完整报告</a>
      </div>
      <div class="footer-col">
        <h4>更多</h4>
        <a href="{pre}#evidence">证据与边界</a>
        <a href="design-references.html">50 个设计基准</a>
        <a href="https://github.com/wulinjun007/sidebiz-09-ai-automation-packages" target="_blank" rel="noopener">GitHub 仓库 {icon("arrow-up-right", 13)}</a>
      </div>
    </div>
    <div class="footer-bottom">
      <span>© 2026 SIDEBIZ 09 · 兜底 FALLBACK</span>
      <span>定价、工时与单价均为建议值或示例值 · 本机实测口径见证据区</span>
    </div>
  </div>
</footer>'''


def head(title, description, canonical, page="home"):
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#000000">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="https://wulinjun007.github.io/sidebiz-09-ai-automation-packages/assets/og.png">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="styles.css">
  <script>document.documentElement.classList.add('js');</script>
</head>
<body data-page="{page}">'''


# ---------------------------------------------------------------------------
# Home page blocks
# ---------------------------------------------------------------------------
HERO_FLOW = '''<div class="flow-card" data-theater data-route="normal">
  <div class="flow-card-top">
    <div class="window-dots" aria-hidden="true"><i></i><i></i><i></i></div>
    <div class="flow-status"><span class="pulse-dot" aria-hidden="true"></span><span data-theater-status>正在运行 · 正常路线</span></div>
    <button class="icon-btn" type="button" data-theater-play aria-label="重新播放路线演示" title="重播">__REPLAY_ICON__</button>
  </div>
  <div class="flow-tabs" role="tablist" aria-label="选择演示路线">
    <button type="button" role="tab" aria-selected="true" data-route-btn="normal">正常执行</button>
    <button type="button" role="tab" aria-selected="false" data-route-btn="timeout">模型超时</button>
    <button type="button" role="tab" aria-selected="false" data-route-btn="return">人工退回</button>
  </div>
  <div class="flow-stage">
    <svg class="flow-svg" viewBox="0 0 660 380" role="img" aria-labelledby="flowTitle flowDesc">
      <title id="flowTitle">自动化流程的三条路线</title>
      <desc id="flowDesc">表单提交进入 AI 分类，再经人工确认写入多维表格并通知；模型超时改走本地规则兜底；人工退回只重做这一条。</desc>
      <defs>
        <marker id="arrowBase" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 10 5 0 10Z" fill="#63636a"/></marker>
        <marker id="arrowBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 10 5 0 10Z" fill="#2997ff"/></marker>
        <marker id="arrowOrange" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 10 5 0 10Z" fill="#ff9f0a"/></marker>
        <marker id="arrowPink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 10 5 0 10Z" fill="#ff5b7a"/></marker>
        <filter id="packetGlow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
      </defs>
      <g class="edges" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <path class="fedge route-normal route-timeout route-return" data-edge="e1" data-tone="blue" d="M146 122 H184" marker-end="url(#arrowBase)"/>
        <path class="fedge route-normal route-timeout route-return" data-edge="e2" data-tone="blue" d="M316 122 H356" marker-end="url(#arrowBase)"/>
        <path class="fedge route-normal route-timeout route-return" data-edge="e3" data-tone="blue" d="M488 122 H528" marker-end="url(#arrowBase)"/>
        <path class="fedge route-timeout" data-edge="eFall1" data-tone="orange" d="M250 160 V256" marker-end="url(#arrowBase)"/>
        <path class="fedge route-timeout" data-edge="eFall2" data-tone="orange" d="M316 289 H334 Q346 289 346 277 V132 Q346 122 356 122" marker-end="url(#arrowBase)"/>
        <path class="fedge route-return" data-edge="eReturn" data-tone="pink" d="M422 84 C422 40 398 22 366 22 H306 C274 22 250 42 250 84" marker-end="url(#arrowBase)"/>
      </g>
      <text class="edge-label label-orange" x="260" y="214">重试 3 次失败</text>
      <text class="edge-label label-pink" x="336" y="48" text-anchor="middle">只重做这一条</text>
      <g class="fnodes">
        <g class="fnode" data-node="n1" tabindex="0" role="group" aria-label="01 触发：表单提交">
          <rect x="22" y="84" width="124" height="76" rx="16"/>
          <text class="fnode-kicker" x="36" y="107">01 · 触发</text>
          <text class="fnode-title" x="36" y="135">表单提交</text>
          <text class="fnode-sub" x="36" y="152">表单 / 链接</text>
        </g>
        <g class="fnode" data-node="n2" tabindex="0" role="group" aria-label="02 模型：AI 分类">
          <rect x="184" y="84" width="132" height="76" rx="16"/>
          <text class="fnode-kicker" x="198" y="107">02 · 模型</text>
          <text class="fnode-title" x="198" y="135">AI 分类</text>
          <text class="fnode-sub" x="198" y="152">远程 HTTP 调用</text>
        </g>
        <g class="fnode fnode-fallback" data-node="n2b" tabindex="0" role="group" aria-label="F 兜底：本地规则">
          <rect x="184" y="256" width="132" height="66" rx="16"/>
          <text class="fnode-kicker" x="198" y="279">F · 兜底</text>
          <text class="fnode-title" x="198" y="303">本地规则</text>
          <text class="fnode-sub" x="198" y="316">标记「待人工分类」</text>
        </g>
        <g class="fnode" data-node="n3" tabindex="0" role="group" aria-label="03 人工：人工确认">
          <rect x="356" y="84" width="132" height="76" rx="16"/>
          <text class="fnode-kicker" x="370" y="107">03 · 人工</text>
          <text class="fnode-title" x="370" y="135">人工确认</text>
          <text class="fnode-sub" x="370" y="152">可退回 / 可放行</text>
        </g>
        <g class="fnode" data-node="n4" tabindex="0" role="group" aria-label="04 输出：写入与通知">
          <rect x="528" y="84" width="112" height="76" rx="16"/>
          <text class="fnode-kicker" x="542" y="107">04 · 输出</text>
          <text class="fnode-title" x="542" y="135">写入 + 通知</text>
          <text class="fnode-sub" x="542" y="152">多维表格 / 群</text>
        </g>
      </g>
      <circle class="packet" data-packet r="4.5" cx="22" cy="122" filter="url(#packetGlow)" opacity="0"/>
    </svg>
  </div>
  <p class="flow-note" data-theater-note>表单 → AI 分类 → 人工确认 → 写入多维表格并通知。</p>
  <div class="flow-card-bottom">
    <div class="flow-legend" aria-hidden="true">
      <span><i class="legend-dot blue"></i>正常</span>
      <span><i class="legend-dot orange"></i>降级</span>
      <span><i class="legend-dot pink"></i>退回</span>
    </div>
    <span class="flow-time" data-theater-time>t1 · 1.080 s 实测</span>
  </div>
</div>'''


def home_html():
    canonical = "https://wulinjun007.github.io/sidebiz-09-ai-automation-packages/"
    title = "兜底 09 — 坏了也有人兜底的 AI 自动化套餐"
    description = "把 n8n、飞书和 AI 做成三款边界清楚的轻量套餐。固定范围、固定价格，内置重试、超时降级和人工退回；含在线配置器、20 个 GitHub 项目核验与本机实测。"

    # Top 3 repo cards
    top3_html = []
    for r in REPOS[:3]:
        arch = "".join(
            f'<div class="arch-cell"><span>{esc(h)}</span><p title="{esc(v)}">{esc(v)}</p></div>'
            for h, v in arch_cells(r["where"])
        )
        top3_html.append(f'''<article class="top-repo reveal" style="--d:{r["rank"] * 0.06:.2f}s">
      <div class="top-repo-head">
        <div>
          <p class="repo-rank">#{r["rank"]:02d} · {esc(r["category_cn"])}</p>
          <h3>{esc(r["name"])}</h3>
        </div>
        <div class="score-ring" style="--score:{r["score"]}" aria-label="综合得分 {r["score"]}"><span>{r["score"]}</span></div>
      </div>
      <div class="repo-meta-row">
        <span class="status-pill st-{status_cls(r["status"])}">{esc(r["status"])}</span>
        <span class="meta-muted">{fmt_stars(r["stars"])} stars</span>
        <span class="meta-muted">{esc(r["lic"])}</span>
      </div>
      <div class="arch-grid">{arch}</div>
      <p class="top-repo-borrow"><span>可借用</span>{esc(r["borrow"])}</p>
      <button class="text-link" type="button" data-repo-open="{r["rank"]}">查看机制与实测 {icon("arrow", 14)}</button>
    </article>''')

    # Repo table rows
    rows_html = []
    for r in REPOS:
        mech_short = r["mech"].split("：")[0].strip()
        if len(mech_short) > 30:
            mech_short = mech_short[:29] + "…"
        search_blob = " ".join([r["name"], r["category_cn"], r["lic"], r["mech"], r["borrow"], r["status"]]).lower()
        rows_html.append(f'''<tr data-repo-row data-rank="{r["rank"]}" data-cat="{r["category"]}" data-status="{esc(r["status"])}" data-search="{esc(search_blob)}">
        <td class="col-rank">{r["rank"]:02d}</td>
        <td class="col-name"><strong>{esc(r["name"])}</strong><span>{esc(mech_short)}</span><em class="repo-mobile-status st-{status_cls(r["status"])}">{esc(r["status"])}</em></td>
        <td class="col-cat"><span class="cat-tag">{esc(r["category_cn"])}</span></td>
        <td class="col-score"><div class="score-bar"><i style="width:{r["score"]}%"></i></div><b>{r["score"]}</b></td>
        <td class="col-stars">{fmt_stars(r["stars"])}</td>
        <td class="col-license">{esc(r["lic"])}</td>
        <td class="col-status"><span class="status-pill st-{status_cls(r["status"])}">{esc(r["status"])}</span></td>
        <td class="col-action"><button class="row-btn" type="button" data-repo-open="{r["rank"]}">详情 {icon("arrow", 13)}</button></td>
      </tr>''')

    rounds_html = "".join(
        f'''<article class="iteration reveal" style="--d:{i * 0.05:.2f}s">
      <span class="r-tag">R{x["r"]}</span>
      <strong>{esc(x["title"])}</strong>
      <p>{esc(x["change"])}</p>
      <span class="r-result">{esc(x["result"])}</span>
    </article>'''
        for i, x in enumerate(ROUNDS)
    )

    summary_text = {
        "t1": f'n8n {T1["n8n"]} 本机执行：3 条样例分别进入正常、兜底、人工三条路线，耗时 {T1["ms"]} ms。',
        "t1b": f'整节点失败时重试 3 次（约 {T1B["remote_ms"][0] / 1000:.2f} s）后走错误出口；单条数据报错直接进错误出口，不触发节点重试。',
        "t2": f'n8n-mcp {T2["version"]} 校验完整骨架、精简骨架和演示流程：3 份全部 valid，0 错误 0 警告。',
        "t2b": f'故意写坏的对照组被拦下：{T2B["neg-control"]["summary"]["errorCount"]} 个错误（未知节点、悬空连接、表达式括号）。',
        "t3": f'飞书 node-sdk {T3["sdk"]} 本地测试：challenge 通过、正确签名事件被分发、篡改签名被拒绝；真实 API 未调用。',
    }

    repo_json = json.dumps(REPOS, ensure_ascii=False).replace("</", "<\\/")

    html_doc = f'''{head(title, description, canonical, "home")}
{header("home")}
<main id="main">

<section class="hero" id="top" aria-labelledby="hero-title">
  <div class="container hero-grid">
    <div class="hero-copy">
      <p class="eyebrow eyebrow-light reveal">SIDEBIZ 09 · AI AUTOMATION PACKAGES</p>
      <h1 class="hero-title reveal" id="hero-title" style="--d:.05s">自动化，<br><span class="hero-line">坏了也<span class="hero-accent">有人兜底</span>。</span></h1>
      <p class="hero-lead reveal" style="--d:.12s">把 n8n、飞书和 AI 做成三款边界清楚的轻量套餐。固定范围、固定交付，内置重试、超时降级与人工退回。</p>
      <div class="hero-cta reveal" style="--d:.18s">
        <a class="btn btn-primary btn-lg" href="#configurator">配置我的流程 {icon("arrow", 16)}</a>
        <a class="btn btn-ghost btn-lg" href="#why">看它怎么兜底</a>
      </div>
      <p class="hero-footnote reveal" style="--d:.24s"><span class="live-dot" aria-hidden="true"></span>配置器全程本地生成 · 不含任何凭据</p>
    </div>
    <div class="hero-visual reveal" style="--d:.14s">
      {HERO_FLOW.replace("__REPLAY_ICON__", icon("replay", 15))}
    </div>
  </div>
  <div class="container hero-stats reveal" style="--d:.26s">
    <div><strong>3/3</strong><span>实测样例走对分支</span></div>
    <div><strong>0</strong><span>校验错误 / 3 份工作流</span></div>
    <div><strong>20</strong><span>GitHub 项目逐一核验</span></div>
    <div><strong>7 天</strong><span>从 0 到上架的最小验证</span></div>
  </div>
</section>

<section class="section bg-light" id="why" aria-labelledby="why-title">
  <div class="container">
    <header class="section-head reveal">
      <p class="eyebrow eyebrow-dark">01 · Reliability by design</p>
      <h2 id="why-title">不是更长的流程，<br>是更稳的流程。</h2>
      <p class="section-lead">客户买的不是「AI 能做什么」，而是出错时会发生什么。三条故障路线，写进每一个套餐。</p>
    </header>
    <div class="bento">
      <article class="bento-card reveal" style="--tag:#0071e3">
        <span class="card-tag">Retry · 重试</span>
        <h3>先重试 3 次，<br>再谈失败。</h3>
        <p>外部调用失败时自动重试，默认 3 次、每次间隔 2 秒；仍失败才进入错误分支。</p>
        <div class="mini-visual" aria-hidden="true">
          <svg viewBox="0 0 360 132" role="presentation">
            <defs><marker id="retryArrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 10 5 0 10Z" fill="#0071e3"/></marker></defs>
            <rect x="6" y="48" width="84" height="36" rx="12" fill="#fff" stroke="#d2d2d7"/><text x="48" y="70" text-anchor="middle" font-size="11.5" fill="#6e6e73">调用失败</text>
            <rect x="132" y="48" width="84" height="36" rx="12" fill="#fff" stroke="#d2d2d7"/><text x="174" y="70" text-anchor="middle" font-size="11.5" fill="#6e6e73">自动重试</text>
            <rect x="258" y="48" width="96" height="36" rx="12" fill="#e8f2ff" stroke="#0071e3"/><text x="306" y="70" text-anchor="middle" font-size="11.5" font-weight="600" fill="#0062c4">成功 / 兜底</text>
            <path d="M90 66 H126" stroke="#86868b" stroke-width="1.6" marker-end="url(#retryArrow)"/>
            <path d="M216 66 H252" stroke="#86868b" stroke-width="1.6" marker-end="url(#retryArrow)"/>
            <path d="M196 48 C196 14 144 14 144 42" fill="none" stroke="#0071e3" stroke-width="1.6" stroke-dasharray="4 4" marker-end="url(#retryArrow)"/>
            <text x="173" y="18" text-anchor="middle" font-size="10" fill="#0071e3">×3 · 间隔 2 秒</text>
            <text x="48" y="106" font-size="10" fill="#86868b">01 失败</text><text x="174" y="106" text-anchor="middle" font-size="10" fill="#86868b">02 重试</text><text x="306" y="106" text-anchor="end" font-size="10" fill="#86868b">03 结果</text>
          </svg>
        </div>
        <p class="card-foot">t1b 实测：整节点失败重试 3 次，约 2.03 s 后走错误出口。</p>
      </article>

      <article class="bento-card reveal" style="--tag:#9f5200;--d:.07s">
        <span class="card-tag">Fallback · 超时兜底</span>
        <h3>模型挂了，<br>流程不停。</h3>
        <p>远程模型超时或重试耗尽，自动切到本地规则分类，并标记「待人工分类」进入队列。</p>
        <div class="mini-visual" aria-hidden="true">
          <svg viewBox="0 0 360 132" role="presentation">
            <defs><marker id="fbArrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 10 5 0 10Z" fill="#ff9f0a"/></marker><marker id="fgArrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 10 5 0 10Z" fill="#8e8e93"/></marker></defs>
            <rect x="6" y="22" width="92" height="34" rx="12" fill="#fff" stroke="#d2d2d7"/><text x="52" y="43" text-anchor="middle" font-size="11.5" fill="#6e6e73">AI 分类</text>
            <path d="M98 39 H190" stroke="#c7c7cc" stroke-width="1.6" stroke-dasharray="4 4" marker-end="url(#fgArrow)"/>
            <text x="144" y="30" text-anchor="middle" font-size="9.5" fill="#86868b">正常</text>
            <path d="M58 56 C58 86 44 94 44 88 M58 58 C58 80 120 78 120 82" fill="none" stroke="none"/>
            <path d="M52 56 C52 112 148 112 148 96" fill="none" stroke="#ff9f0a" stroke-width="1.7" stroke-dasharray="4 4" marker-end="url(#fbArrow)"/>
            <text x="108" y="122" text-anchor="middle" font-size="10" font-weight="600" fill="#b25e00">超时 → 本地规则</text>
            <rect x="154" y="72" width="100" height="34" rx="12" fill="#fff7ec" stroke="#ff9f0a"/><text x="204" y="93" text-anchor="middle" font-size="11.5" font-weight="600" fill="#9a5200">本地兜底</text>
            <path d="M254 89 H286" stroke="#ff9f0a" stroke-width="1.7" marker-end="url(#fbArrow)"/>
            <rect x="292" y="72" width="62" height="34" rx="12" fill="#fff" stroke="#d2d2d7"/><text x="323" y="93" text-anchor="middle" font-size="11.5" fill="#6e6e73">人工</text>
          </svg>
        </div>
        <p class="card-foot">t1 实测：「模拟超时」样例进入本地兜底并转人工队列。</p>
      </article>

      <article class="bento-card reveal" style="--tag:#c31b45;--d:.14s">
        <span class="card-tag">Return · 人工退回</span>
        <h3>退回一条，<br>只重做这一条。</h3>
        <p>审批不通过时回到 AI 节点重做当前条目，其余结果保留；退回超过 2 次转人工处理。</p>
        <div class="mini-visual" aria-hidden="true">
          <svg viewBox="0 0 360 132" role="presentation">
            <defs><marker id="rtArrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 10 5 0 10Z" fill="#ff375f"/></marker></defs>
            <rect x="20" y="56" width="94" height="38" rx="12" fill="#fff" stroke="#d2d2d7"/><text x="67" y="80" text-anchor="middle" font-size="11.5" fill="#6e6e73">AI 重做</text>
            <rect x="154" y="56" width="94" height="38" rx="12" fill="#fff" stroke="#d2d2d7"/><text x="201" y="80" text-anchor="middle" font-size="11.5" fill="#6e6e73">人工确认</text>
            <rect x="282" y="56" width="70" height="38" rx="12" fill="#e8f2ff" stroke="#0071e3"/><text x="317" y="80" text-anchor="middle" font-size="11.5" font-weight="600" fill="#0062c4">入表</text>
            <path d="M114 75 H148 M248 75 H276" stroke="#86868b" stroke-width="1.6"/>
            <path d="M201 56 C201 12 120 10 67 24 V50" fill="none" stroke="#ff375f" stroke-width="1.8" stroke-dasharray="5 4" marker-end="url(#rtArrow)"/>
            <text x="134" y="20" text-anchor="middle" font-size="10" font-weight="600" fill="#c31b45">只退回 1 条</text>
            <text x="180" y="120" text-anchor="middle" font-size="10" fill="#86868b">其余条目不动 · 超过 2 次转人工</text>
          </svg>
        </div>
        <p class="card-foot">机制参照 LangGraph interrupt / resume 的按条恢复。</p>
      </article>

      <article class="bento-card bento-wide reveal" style="--d:.08s">
        <div class="cred-copy">
          <span class="card-tag">Credentials · 凭据隔离</span>
          <h3>凭据，永远不经过我们。</h3>
          <p>交付文件里只有占位符。模型 Key、飞书应用密钥、群机器人地址，都由你在自己的 n8n 里填写。</p>
          <ul class="cred-list">
            <li>{icon("check", 16)}生成的 JSON 不含任何密钥</li>
            <li>{icon("check", 16)}不代管账号，不做 API 中转</li>
            <li>{icon("check", 16)}只保留流程必要的字段，测试用假数据</li>
          </ul>
        </div>
        <div class="cred-visual" aria-label="凭据占位符示例">
          <div class="cred-bar"><span class="live-dot"></span>workflow-credentials · 仅占位符</div>
          <pre><span class="c-key">"url"</span>: <span class="c-str">"&lt;YOUR_MODEL_BASE_URL&gt;/chat/completions"</span>,
<span class="c-key">"model"</span>: <span class="c-str">"&lt;YOUR_MODEL&gt;"</span>,
<span class="c-key">"auth"</span>: <span class="c-str">"&lt;YOUR_HTTP_HEADER_CREDENTIAL&gt;"</span>,
<span class="c-key">"bitable"</span>: <span class="c-str">"&lt;YOUR_APP_TOKEN&gt;/&lt;YOUR_TABLE_ID&gt;"</span></pre>
          <div class="cred-foot">{icon("lock", 14)} 在 n8n 凭据库中绑定，不写进文件</div>
        </div>
      </article>
    </div>
  </div>
</section>

<section class="section bg-white" id="plans" aria-labelledby="plans-title">
  <div class="container">
    <header class="section-head split reveal">
      <div>
        <p class="eyebrow eyebrow-dark">02 · Packages</p>
        <h2 id="plans-title">三款套餐，<br>范围写在前面。</h2>
      </div>
      <div class="head-aside">
        <p>固定输入、固定处理、固定输出。交付物统一，超出范围就是定制，不靠「看情况」报价。</p>
        <span class="pill-note">建议价 · 待 7 天验证</span>
      </div>
    </header>

    <div class="plans-grid">
      <article class="plan-card reveal">
        <div class="plan-top"><span class="plan-id">A</span><span class="plan-kicker">第一次自动化</span></div>
        <h3>咨询登记</h3>
        <p class="plan-desc">表单进来，自动分类，落进飞书多维表格。</p>
        <div class="plan-price"><span class="currency">¥</span><strong>99</strong><span class="unit">/ 一次性</span></div>
        <div class="plan-flow" aria-label="流程：表单或 Webhook，AI 分类，多维表格"><span>表单 / Webhook</span>{icon("arrow", 13)}<span>AI 分类</span>{icon("arrow", 13)}<span>多维表格</span></div>
        <ul class="plan-list">
          <li>{icon("check", 15)}失败重试 3 次，超时走本地兜底</li>
          <li>{icon("check", 15)}2 次远程调试 · 7 天答疑</li>
          <li>{icon("check", 15)}工作流 JSON + 配置清单 + 演示录屏</li>
          <li>{icon("check", 15)}凭据由客户自己填写</li>
        </ul>
        <button class="btn btn-secondary btn-block" type="button" data-pick-plan="a">用配置器试 A 套餐</button>
      </article>

      <article class="plan-card reveal" style="--d:.08s">
        <div class="plan-top"><span class="plan-id">B</span><span class="plan-kicker">每天省 30 分钟</span></div>
        <h3>日报汇总</h3>
        <p class="plan-desc">每天 9 点，把昨天的信息收成一段话推送到群。</p>
        <div class="plan-price"><span class="currency">¥</span><strong>199</strong><span class="unit">/ 一次性</span></div>
        <div class="plan-flow" aria-label="流程：定时与飞书消息，AI 摘要，群通知"><span>定时 + 飞书</span>{icon("arrow", 13)}<span>AI 摘要</span>{icon("arrow", 13)}<span>群通知</span></div>
        <ul class="plan-list">
          <li>{icon("check", 15)}失败重试 3 次，超时走本地兜底</li>
          <li>{icon("check", 15)}2 次远程调试 · 14 天答疑</li>
          <li>{icon("check", 15)}工作流 JSON + 配置清单 + 演示录屏</li>
          <li>{icon("check", 15)}含群机器人配置说明</li>
        </ul>
        <button class="btn btn-secondary btn-block" type="button" data-pick-plan="b">用配置器试 B 套餐</button>
      </article>

      <article class="plan-card plan-featured reveal" style="--d:.16s">
        <div class="plan-top"><span class="plan-id">C</span><span class="plan-kicker">含人工审批</span><span class="plan-badge">最完整</span></div>
        <h3>客户跟进</h3>
        <p class="plan-desc">拿不准的先问你；退回了，只重做这一条。</p>
        <div class="plan-price"><span class="currency">¥</span><strong>399</strong><span class="unit">/ 一次性</span></div>
        <div class="plan-flow" aria-label="流程：表单、飞书或 Webhook，分类与摘要，人工审批，多维表格与群通知"><span>表单 / 飞书</span>{icon("arrow", 13)}<span>分类 + 摘要</span>{icon("arrow", 13)}<span>人工审批</span>{icon("arrow", 13)}<span>入表 + 通知</span></div>
        <ul class="plan-list">
          <li>{icon("check", 15)}重试 + 兜底 + 人工退回单条重做</li>
          <li>{icon("check", 15)}3 次远程调试 · 30 天答疑</li>
          <li>{icon("check", 15)}审批人 ≤ 3 人，附审批卡片说明</li>
          <li>{icon("check", 15)}工作流 JSON + 配置清单 + 演示录屏</li>
        </ul>
        <button class="btn btn-light btn-block" type="button" data-pick-plan="c">用配置器试 C 套餐</button>
      </article>
    </div>

    <div class="plans-foot reveal">
      <div class="plans-foot-main">
        <strong>每个套餐都交付：</strong>
        <span>工作流 JSON（仅占位符）</span><span>配置清单</span><span>3 分钟演示录屏</span><span>故障处理说明</span>
      </div>
      <div class="plans-foot-side">
        <span>可选维护 <b>¥49 / 月</b></span>
        <span>超出调试 <b>¥50 / 次</b></span>
        <span>定制 <b>¥800 起</b></span>
      </div>
    </div>
  </div>
</section>

<section class="section bg-dark config-section" id="configurator" aria-labelledby="config-title">
  <div class="container">
    <header class="section-head reveal">
      <p class="eyebrow eyebrow-light">03 · Flow studio</p>
      <h2 id="config-title">把流程，<br>配成你的。</h2>
      <p class="section-lead">勾选触发、处理和输出，实时看到流程图、成本、工时和交付检查。只在浏览器本地计算，不上传。</p>
    </header>
    <div class="studio reveal" data-studio>
      <aside class="studio-controls" aria-label="流程配置选项">
        <div class="control-head"><span>配置</span><span class="pill-note dark">本地计算</span></div>
        <fieldset class="opt-group">
          <legend>触发源 <span>可多选</span></legend>
          <div class="opt-grid" id="gTrig"></div>
        </fieldset>
        <fieldset class="opt-group">
          <legend>处理节点 <span>可多选</span></legend>
          <div class="opt-grid" id="gProc"></div>
        </fieldset>
        <fieldset class="opt-group">
          <legend>输出 <span>1–2 个</span></legend>
          <div class="opt-grid" id="gOut"></div>
        </fieldset>
        <fieldset class="opt-group">
          <legend>故障处理 <span>建议全开</span></legend>
          <div class="opt-grid" id="gOpts">
            <label class="pad"><input type="checkbox" id="oFb" checked><span>超时本地兜底</span></label>
            <label class="pad"><input type="checkbox" id="oRet" checked><span>退回只重做一条</span></label>
          </div>
        </fieldset>
        <fieldset class="opt-group cost-group">
          <legend>成本估算 <span>示例值</span></legend>
          <label class="num" for="runs"><span>月运行次数 <b id="runsV">600 次</b></span><input type="range" id="runs" min="50" max="5000" step="50" value="600"></label>
          <label class="num" for="tok"><span>每次调用 token</span><input type="number" id="tok" value="1500" min="100" step="100" inputmode="numeric"></label>
          <label class="num" for="price"><span>每千 token 单价（元）</span><input type="number" id="price" value="0.004" min="0" step="0.001" inputmode="decimal"><em>按你用的模型官方价填写</em></label>
        </fieldset>
      </aside>
      <div class="studio-main">
        <div class="studio-toolbar">
          <span>实时流程</span>
          <span class="mono" id="flowSummary">—</span>
        </div>
        <div class="board" id="board" tabindex="0" aria-label="实时流程预览，可横向滚动"></div>
        <div class="meters" id="meters"></div>
        <ul class="checks" id="checks" aria-label="交付检查"></ul>
        <div class="outputs">
          <div class="out-tabs">
            <div class="out-tab-buttons" id="outTabs" role="tablist" aria-label="输出格式">
              <button type="button" role="tab" aria-selected="true" class="on" data-o="json">n8n JSON</button>
              <button type="button" role="tab" aria-selected="false" data-o="list">配置清单</button>
              <button type="button" role="tab" aria-selected="false" data-o="quote">报价草稿</button>
            </div>
            <div class="out-actions">
              <button type="button" id="copy">{icon("copy", 13)}<span>复制</span></button>
              <button type="button" id="dl" class="primary">{icon("download", 13)}<span>下载</span></button>
            </div>
          </div>
          <pre id="code" class="code" tabindex="0" aria-label="生成的配置内容"></pre>
        </div>
      </div>
    </div>
    <p class="studio-note reveal">下载的 JSON 可在 n8n 里「Import from File」。导入后逐个打开标注了凭据的节点，绑定你自己的凭据；Webhook 地址由 n8n 生成。月成本 = 月运行次数 × AI 节点数 × 每次 token ÷ 1000 × 单价，单价默认值仅为示例。</p>
  </div>
</section>

<section class="section bg-light" id="proof" aria-labelledby="proof-title">
  <div class="container">
    <header class="section-head split reveal">
      <div>
        <p class="eyebrow eyebrow-dark">04 · Proof, not promises</p>
        <h2 id="proof-title">先跑通，<br>再交付。</h2>
      </div>
      <div class="head-aside">
        <p>所有「可交付」的判断都来自本机执行记录。数据与原始输出都在仓库里，可以复跑。</p>
        <span class="pill-note">2026-12-17 本机实测</span>
      </div>
    </header>

    <div class="proof-grid">
      <article class="proof-card proof-hero reveal">
        <div class="proof-top"><span class="card-tag">t1 · n8n {esc(T1["n8n"])}</span><span class="proof-pill">实测通过</span></div>
        <strong class="big-number">{T1["ms"] / 1000:.2f}<small>s</small></strong>
        <p class="proof-desc">3 条样例，分别进入正常、兜底、人工三条路线。这是「坏了有人兜底」不是口号的证据。</p>
        <div class="route-results">
          <div><i class="legend-dot blue"></i><span>正常</span><b>自动写入</b></div>
          <div><i class="legend-dot orange"></i><span>超时</span><b>待人工分类</b></div>
          <div><i class="legend-dot pink"></i><span>售后</span><b>人工队列</b></div>
        </div>
        <a class="proof-link" href="trials/t1_out.json" target="_blank" rel="noopener">查看原始输出 {icon("arrow-up-right", 13)}</a>
      </article>

      <article class="proof-card reveal" style="--d:.06s">
        <div class="proof-top"><span class="card-tag">t2 · n8n-mcp {esc(T2["version"])}</span><span class="proof-pill">0 errors</span></div>
        <strong class="big-number">{T2["ms"]}<small>ms</small></strong>
        <p class="proof-desc">完整骨架 17 节点、精简骨架 6 节点、演示流程 7 节点，3 份全部 valid，0 错误 0 警告。</p>
        <span class="proof-sub">含 4 触发器 · 19 条有效连接校验</span>
      </article>

      <article class="proof-card reveal" style="--d:.12s">
        <div class="proof-top"><span class="card-tag">t1b · 重试对照</span><span class="proof-pill">3 次重试</span></div>
        <strong class="big-number">{T1B["remote_ms"][0] / 1000:.2f}<small>s</small></strong>
        <p class="proof-desc">整节点失败时重试 3 次后走错误出口，兜底分支确实执行。</p>
        <span class="proof-sub">发现：单条数据报错不触发节点重试</span>
      </article>

      <article class="proof-card reveal" style="--d:.06s">
        <div class="proof-top"><span class="card-tag">t2b · 负向对照</span><span class="proof-pill warn">故意写坏</span></div>
        <strong class="big-number">{T2B["neg-control"]["summary"]["errorCount"]}<small>errors</small></strong>
        <p class="proof-desc">未知节点、悬空连接、表达式括号错误全部被校验器拦下。</p>
        <span class="proof-sub">对照组 valid = false · 1 条警告</span>
      </article>

      <article class="proof-card proof-t3 reveal" style="--d:.12s">
        <div class="proof-top"><span class="card-tag">t3 · 飞书 node-sdk {esc(T3["sdk"])}</span><span class="proof-pill">实测受限</span></div>
        <ul class="t3-list">
          <li>{icon("check", 15)}<span>challenge 校验</span><b>通过</b></li>
          <li>{icon("check", 15)}<span>正确签名事件分发</span><b>通过</b></li>
          <li>{icon("shield", 15)}<span>篡改签名</span><b>已拒绝</b></li>
        </ul>
        <p class="proof-desc">真实飞书 API 需要自建应用凭据，本次未调用；不读取、不保存任何真实密钥。</p>
      </article>
    </div>
    <p class="proof-foot reveal">实测环境：n8n {esc(T1["n8n"])} · n8n-mcp {esc(T2["version"])} · node-sdk {esc(T3["sdk"])}。原始文件：<a href="trials/t1_out.json">t1</a> · <a href="trials/t1b_out.json">t1b</a> · <a href="trials/t2_out.json">t2</a> · <a href="trials/t2b_out.json">t2b</a> · <a href="trials/t3_out.json">t3</a></p>
  </div>
</section>

<section class="section bg-white" id="repos" aria-labelledby="repos-title">
  <div class="container">
    <header class="section-head split reveal">
      <div>
        <p class="eyebrow eyebrow-dark">05 · GitHub field notes</p>
        <h2 id="repos-title">20 个 GitHub 项目，<br>按能否交付来排。</h2>
      </div>
      <div class="head-aside">
        <p>统一用同一个题：表单咨询 → AI 分类 → 飞书多维表格，带重试、兜底和人工审批。按业务适配、协同、追踪恢复、维护许可四项打分。</p>
        <span class="pill-note">数据抓取 2026-12-17</span>
      </div>
    </header>

    <div class="repo-top3">{"".join(top3_html)}</div>

    <div class="repo-explorer reveal">
      <div class="repo-tools">
        <div class="filter-chips" role="group" aria-label="筛选项目方向">
          <button type="button" class="chip is-active" data-repo-filter="all" aria-pressed="true">全部 <span>20</span></button>
          <button type="button" class="chip" data-repo-filter="workflow" aria-pressed="false">工作流平台 <span>10</span></button>
          <button type="button" class="chip" data-repo-filter="quality" aria-pressed="false">校验与安全 <span>5</span></button>
          <button type="button" class="chip" data-repo-filter="recovery" aria-pressed="false">运行与恢复 <span>4</span></button>
          <button type="button" class="chip" data-repo-filter="gateway" aria-pressed="false">模型网关 <span>1</span></button>
          <button type="button" class="chip" data-repo-filter="tested" aria-pressed="false">已实测 <span>3</span></button>
        </div>
        <label class="search-field">
          {icon("search", 15)}
          <input type="search" id="repoSearch" placeholder="搜索项目、机制、许可证" aria-label="搜索 GitHub 项目" autocomplete="off">
        </label>
      </div>
      <div class="repo-table-wrap">
        <table class="repo-table" id="repoTable">
          <thead>
            <tr>
              <th class="col-rank">#</th>
              <th class="col-name">项目</th>
              <th class="col-cat">方向</th>
              <th class="col-score">得分</th>
              <th class="col-stars">Stars</th>
              <th class="col-license">许可证</th>
              <th class="col-status">核验状态</th>
              <th class="col-action"><span class="sr-only">操作</span></th>
            </tr>
          </thead>
          <tbody>{"".join(rows_html)}</tbody>
        </table>
      </div>
      <p class="repo-empty" id="repoEmpty" hidden>没有匹配的项目，换个关键词或筛选条件试试。</p>
      <div class="repo-explorer-foot">
        <span id="repoCount">显示 20 / 20 个项目</span>
        <span>评分 = 适配 40 + 协同 30 + 追踪恢复 20 + 维护许可 10</span>
      </div>
    </div>
    <p class="repo-foot reveal">检索时间 2026-12-17 04:33–04:40（上海时间）；每个项目均取默认分支最新 commit，许可证读取原文或仓库 LICENSE。Stars 会变化，完整核验表见 <a href="samples/ranked-repos.json">ranked-repos.json</a> 与 <a href="report.md">report.md</a>。</p>
  </div>
</section>

<section class="section bg-light" id="global" aria-labelledby="global-title">
  <div class="container">
    <header class="section-head reveal">
      <p class="eyebrow eyebrow-dark">06 · Global context</p>
      <h2 id="global-title">把视野放大：<br>全球赛道在往哪走。</h2>
      <p class="section-lead">自动化平台已经从「连起来」卷到「可治理、可恢复、可审计」。这恰好说明：小团队真正缺的不是更多节点，而是出问题时有人负责。</p>
    </header>

    <div class="global-grid">
      <article class="global-feature reveal">
        <span class="card-tag">01 · Billing model</span>
        <h3>计费单位，<br>决定 AI 流程的成本结构。</h3>
        <p>同一条 6 个计费步骤的流程跑 1,000 次：Zapier 按任务累加，Make 按 credits 消耗，n8n 整次运行只算 1 次 execution。步骤越多，差异越大。</p>
        <div class="billing-viz" aria-label="1,000 次运行、每次 6 个计费步骤的计费单位对比示意">
          <span class="bill-title">1,000 次运行 · 每次 6 个计费步骤（示意）</span>
          <div class="bill-row"><span class="bill-name">Zapier · Tasks</span><div class="bill-track"><i style="width:100%"></i></div><b>≈ 6,000</b></div>
          <div class="bill-row"><span class="bill-name">Make · Credits*</span><div class="bill-track orange"><i style="width:100%"></i></div><b>≈ 6,000</b></div>
          <div class="bill-row"><span class="bill-name">n8n · Executions</span><div class="bill-track blue"><i style="width:17%"></i></div><b>1,000</b></div>
        </div>
        <p class="bill-note">* 按每个计费步骤 1 个 task / credit 估算；实际触发器、高级 AI 功能和套餐规则可能不同。仅说明计费单位差异，不构成报价。</p>
        <div class="source-row">
          <a href="https://zapier.com/pricing" target="_blank" rel="noopener">Zapier 定价 {icon("arrow-up-right", 12)}</a>
          <a href="https://www.make.com/en/pricing" target="_blank" rel="noopener">Make 定价 {icon("arrow-up-right", 12)}</a>
          <a href="https://n8n.io/pricing" target="_blank" rel="noopener">n8n 定价 {icon("arrow-up-right", 12)}</a>
        </div>
      </article>

      <div class="global-side">
        <article class="global-card reveal" style="--d:.06s">
          <span class="card-tag">02 · License</span>
          <h3>n8n 不是 OSI 开源，交付边界要先讲清。</h3>
          <p>它采用 Sustainable Use License（fair-code）。可基于客户自己的实例做流程配置与交付，但不能把 n8n 白标成托管服务按访问收费。</p>
          <a class="source-link" href="https://github.com/n8n-io/n8n/blob/master/LICENSE.md" target="_blank" rel="noopener">LICENSE.md {icon("arrow-up-right", 12)}</a>
        </article>
        <article class="global-card reveal" style="--d:.12s">
          <span class="card-tag">03 · Durable execution</span>
          <h3>「等待」和「恢复」成了一等公民。</h3>
          <p>LangGraph 的 interrupt / resume、Temporal 的 Signal、Trigger.dev 的 waitpoint：都在解决同一件事——流程可以停下来等人，再接着跑。</p>
          <a class="source-link" href="https://github.com/langchain-ai/langgraph" target="_blank" rel="noopener">LangGraph {icon("arrow-up-right", 12)}</a>
          <a class="source-link" href="https://github.com/temporalio/temporal" target="_blank" rel="noopener">Temporal {icon("arrow-up-right", 12)}</a>
        </article>
        <article class="global-card reveal" style="--d:.18s">
          <span class="card-tag">04 · Fallback</span>
          <h3>平台做模型网关，套餐做本地兜底。</h3>
          <p>LiteLLM 在网关层处理超时、重试与 fallback；轻量套餐不额外引入网关，用本地规则兜底，让远程模型失败时流程仍能继续。</p>
          <a class="source-link" href="https://github.com/BerriAI/litellm" target="_blank" rel="noopener">LiteLLM {icon("arrow-up-right", 12)}</a>
        </article>
      </div>
    </div>

    <div class="conclusion reveal">
      <span class="conclusion-mark" aria-hidden="true">{icon("globe", 22)}</span>
      <div>
        <strong>不卖通用平台，卖一条有人兜底的交付。</strong>
        <p>平台越强，客户越需要有人把权限、凭据、失败分支和售后边界翻译成能跑的东西。这，就是三款轻量套餐的位置。</p>
      </div>
    </div>
  </div>
</section>

<section class="section bg-white" id="validate" aria-labelledby="validate-title">
  <div class="container">
    <div class="validate-panel reveal">
      <header class="validate-head">
        <p class="eyebrow eyebrow-light">07 · 7-day validation</p>
        <h2 id="validate-title">7 天，只验证一件事：<br>有人愿意为「兜底」付钱吗？</h2>
        <p>不先做平台，不先堆功能。搭一条示范流程、录一段演示、写上架草稿，再用真实咨询判断。</p>
      </header>
      <ol class="timeline">
        <li><span class="day">D1</span><strong>搭示范流程</strong><p>副业咨询登记：表单 → AI 分类 → 多维表格</p></li>
        <li><span class="day">D2</span><strong>补齐三条路线</strong><p>加重试、超时兜底、人工复核，用配置器对照骨架</p></li>
        <li><span class="day">D3</span><strong>录 3 分钟演示</strong><p>先看结果，再看故障：超时与退回各演示一次</p></li>
        <li><span class="day">D4</span><strong>写上架草稿</strong><p>3 条标题、详情页、售后边界，交本人确认</p></li>
        <li><span class="day">D5</span><strong>发布</strong><p>本人确认后上架，不代发、不碰账号凭据</p></li>
        <li><span class="day">D6</span><strong>记录咨询</strong><p>咨询数、成交数、每次咨询耗时</p></li>
        <li><span class="day">D7</span><strong>按线判断</strong><p>对照成功线与止损线，决定继续还是停</p></li>
      </ol>
      <div class="validation-lines">
        <div class="vline vline-success">
          <span>成功线 · 建议值</span>
          <strong>咨询 ≥ 5 <em>且</em> 成交 ≥ 1</strong>
          <p>说明「固定范围 + 故障处理」的套餐有人愿意试。</p>
        </div>
        <div class="vline vline-stop">
          <span>止损线 · 建议值</span>
          <strong>咨询 &lt; 2 <em>或</em> 单次调试 &gt; 3 h</strong>
          <p>说明价格带或需求强度不成立，7 天后停止，不加码。</p>
        </div>
      </div>
      <div class="validate-foot">
        <span>对照样本：闲鱼单店 n8n 定制挂牌 ¥68（挂牌价，不等于成交价）；媒体个案企业定制起价 ¥800、首月 4 单 ¥3,200（个案，不可外推）。</span>
        <a href="report.md">查看完整 7 天方案 {icon("arrow", 14)}</a>
      </div>
    </div>
  </div>
</section>

<section class="section bg-light" id="evidence" aria-labelledby="evidence-title">
  <div class="container">
    <header class="section-head reveal">
      <p class="eyebrow eyebrow-dark">08 · Evidence &amp; boundaries</p>
      <h2 id="evidence-title">边界，<br>比承诺更重要。</h2>
      <p class="section-lead">哪些是实测，哪些是推断，哪些是建议值，都写在明面上。这样交付时才不会靠「应该没问题」。</p>
    </header>

    <div class="evidence-grid">
      <article class="boundary-card reveal">
        <h3>我们不做的事</h3>
        <ul class="boundary-list">
          <li><span class="num-badge">01</span><div><strong>不碰你的凭据</strong><p>交付文件只有 &lt;YOUR_...&gt; 占位符，密钥由你在自己的 n8n 凭据库中填写。</p></div></li>
          <li><span class="num-badge">02</span><div><strong>不做 API 中转或转售</strong><p>不代注册境外模型账号，不碰越狱提示词，不把模型 API 包装成自己的服务。</p></div></li>
          <li><span class="num-badge">03</span><div><strong>不代管账号与服务器</strong><p>流程交付到你的 n8n 或扣子空间；权限、回调地址、凭据都由你掌握。</p></div></li>
          <li><span class="num-badge">04</span><div><strong>不收集无关数据</strong><p>只保留流程需要的字段，统一字段并脱敏，测试只用假数据。</p></div></li>
        </ul>
      </article>

      <article class="evidence-card reveal" style="--d:.08s">
        <h3>证据口径</h3>
        <dl class="evidence-dl">
          <div><dt>已实测</dt><dd>{esc(summary_text["t1"])}</dd></div>
          <div><dt>已实测</dt><dd>{esc(summary_text["t1b"])}</dd></div>
          <div><dt>已实测</dt><dd>{esc(summary_text["t2"])} {esc(summary_text["t2b"])}</dd></div>
          <div><dt>本地实测 · 受限</dt><dd>{esc(summary_text["t3"])}</dd></div>
          <div><dt>未开始</dt><dd>客户环境跑通、真实付费与成交数据，目前尚无。</dd></div>
        </dl>
        <div class="evidence-links">
          <a href="report.md">完整报告</a>
          <a href="samples/ranked-repos.json">20 项核验 JSON</a>
          <a href="trials/t1_out.json">t1</a>
          <a href="trials/t1b_out.json">t1b</a>
          <a href="trials/t2_out.json">t2</a>
          <a href="trials/t2b_out.json">t2b</a>
          <a href="trials/t3_out.json">t3</a>
          <a href="samples/wf-builder.js">wf-builder.js</a>
        </div>
      </article>
    </div>

    <div class="iterations reveal">
      <div class="iterations-head">
        <h3>去 AI 味的 5 轮迭代</h3>
        <p>每一轮都从真实问题出发：文字读不清、数字折行、节点版本过旧、套话、404 和低对比度。</p>
      </div>
      <div class="iteration-grid">{rounds_html}</div>
      <a class="text-link dark" href="iterations/ROUND_LOG.md">查看完整迭代日志 {icon("arrow", 14)}</a>
    </div>

    <div class="craft-banner reveal">
      <div>
        <p class="eyebrow eyebrow-dark">Craft notes</p>
        <h3>50 个开源设计规范与组件，<br>撑起这套页面。</h3>
        <p>从 Apple HIG、Primer、Carbon 到 Radix、Motion、Lucide：只借原则与可用性细节，不堆装饰，不套模板。</p>
      </div>
      <a class="btn btn-secondary" href="design-references.html">查看 50 个设计基准 {icon("arrow", 15)}</a>
    </div>
  </div>
</section>

</main>
{footer("home")}
<dialog class="repo-dialog" id="repoDialog" aria-labelledby="repoDialogTitle">
  <div class="dialog-inner">
    <button class="dialog-close" type="button" data-dialog-close aria-label="关闭详情">{icon("close", 18)}</button>
    <div class="dialog-scroll" id="repoDialogBody"></div>
  </div>
</dialog>
<script type="application/json" id="repo-data">{repo_json}</script>
<script src="samples/wf-builder.js" defer></script>
<script src="app.js" defer></script>
</body>
</html>'''
    (ROOT / "index.html").write_text(html_doc, encoding="utf-8")


# ---------------------------------------------------------------------------
# Design references page
# ---------------------------------------------------------------------------
def design_html():
    canonical = "https://wulinjun007.github.io/sidebiz-09-ai-automation-packages/design-references.html"
    title = "50 个开源设计规范与组件 — 兜底 09 设计基准"
    description = "重新设计兜底 09 时参考的 50 个 GitHub 开源设计规范、组件、动效、可视化与可访问性项目，以及每条原则在本站的落点。"

    pairs = sorted(DESIGN["repos"], key=lambda x: -x["stars"])
    rank_map = {r["name"]: i + 1 for i, r in enumerate(pairs)}
    cat_map = {c["id"]: c for c in DESIGN["categories"]}
    counts = {}
    for r in DESIGN["repos"]:
        counts[r["category"]] = counts.get(r["category"], 0) + 1

    filters = '<button type="button" class="chip is-active" data-dfilter="all" aria-pressed="true">全部 <span>50</span></button>'
    filters += "".join(
        f'<button type="button" class="chip" data-dfilter="{c["id"]}" aria-pressed="false">{esc(c["name"])} <span>{counts[c["id"]]}</span></button>'
        for c in DESIGN["categories"]
    )

    groups = []
    for c in DESIGN["categories"]:
        repos = sorted([r for r in DESIGN["repos"] if r["category"] == c["id"]], key=lambda x: -x["stars"])
        cards = []
        for r in repos:
            lic = r["license"]
            cards.append(f'''<article class="drepo" data-dcat="{c["id"]}" data-search="{esc((r["name"] + " " + r["desc"] + " " + r["borrow"] + " " + lic + " " + c["name"]).lower())}">
        <div class="drepo-top"><span class="drepo-rank">#{rank_map[r["name"]]:02d}</span><span class="drepo-stars">{fmt_stars(r["stars"])} ★</span></div>
        <h3>{esc(r["name"])}</h3>
        <p class="drepo-desc">{esc(r["desc"])}</p>
        <p class="drepo-borrow"><span>本站借鉴</span>{esc(r["borrow"])}</p>
        <div class="drepo-foot"><span>{esc(lic)}</span><a href="https://github.com/{esc(r["name"])}" target="_blank" rel="noopener">GitHub {icon("arrow-up-right", 12)}</a></div>
      </article>''')
        groups.append(f'''<section class="dgroup" data-dgroup="{c["id"]}" id="cat-{c["id"]}">
      <header class="dgroup-head reveal">
        <div><p class="eyebrow eyebrow-dark">{esc(c["en"])}</p><h2>{esc(c["name"])} <span>{counts[c["id"]]}</span></h2></div>
        <p>{esc(c["desc"])}</p>
      </header>
      <div class="design-grid">{"".join(cards)}</div>
    </section>''')

    principles = [
        ("01", "先清楚，再漂亮", "标题直接写结论，一张卡片只讲一件事；让关键数字大过装饰。", "shadcn/ui · Primer · Carbon"),
        ("02", "层级来自留白与对比", "黑白灰打底，只用蓝 / 橙 / 粉标记三种流程状态；标题紧字距，正文松行高。", "Apple HIG · React Spectrum · Geist / Inter"),
        ("03", "动效只解释状态", "路径描边、节点点亮、面板过渡都对应真实的「重试 / 兜底 / 退回」，并尊重减少动效设置。", "Motion · GSAP · animate-ui · Sonner"),
        ("04", "图先回答一个问题", "流程图回答「出错走哪」，条形回答「差多少」，角色分区回答「谁负责哪层」。", "D3 · visx · Observable Plot"),
        ("05", "可用性是底线", "键盘可操作、焦点可见、语义标签、对比度达标、触控目标至少 44px。", "WAI-ARIA APG · axe-core · Radix"),
        ("06", "去掉 AI 味", "不堆紫蓝渐变、不放假 3D 插图、不滥用玻璃拟态；每张图都从真实流程或真实数据生成。", "awesome-design-md · taste-skill · HIG Doctor"),
    ]
    principle_html = "".join(
        f'''<article class="principle reveal" style="--d:{i * 0.05:.2f}s">
      <span class="principle-no">{n}</span>
      <h3>{esc(t)}</h3>
      <p>{esc(d)}</p>
      <span class="principle-ref">{esc(ref)}</span>
    </article>'''
        for i, (n, t, d, ref) in enumerate(principles)
    )

    html_doc = f'''{head(title, description, canonical, "design")}
{header("design")}
<main id="main">
<section class="design-hero" id="top">
  <div class="container">
    <p class="eyebrow eyebrow-light reveal">CRAFT NOTES · 50 REPOS</p>
    <h1 class="reveal" style="--d:.05s">好设计，<br>不靠灵感。</h1>
    <p class="design-lead reveal" style="--d:.1s">这是重新设计「兜底 09」时参考的 50 个 GitHub 开源项目：设计规范、组件、动效、可视化与可访问性。我们只借原则和可用性细节，再把它们落到一个关于「自动化出错时怎么办」的网站上。</p>
    <div class="design-stats reveal" style="--d:.15s">
      <div><strong>50</strong><span>个已核验仓库</span></div>
      <div><strong>5</strong><span>个参考方向</span></div>
      <div><strong>6</strong><span>条落地原则</span></div>
      <div><strong>0</strong><span>个前端框架依赖</span></div>
    </div>
  </div>
</section>

<section class="section bg-light" id="principles">
  <div class="container">
    <header class="section-head reveal">
      <p class="eyebrow eyebrow-dark">HOW WE USED IT</p>
      <h2>不是收藏夹，<br>是六条设计决定。</h2>
      <p class="section-lead">每个参考项目都要能回答：它具体改变了本站的哪个决定？</p>
    </header>
    <div class="principle-grid">{principle_html}</div>
  </div>
</section>

<section class="section bg-white" id="repos">
  <div class="container">
    <header class="section-head split reveal">
      <div>
        <p class="eyebrow eyebrow-dark">THE 50</p>
        <h2>50 个开源项目，<br>按 Stars 编号。</h2>
      </div>
      <div class="head-aside">
        <p>Stars 与许可证取自 GitHub API，核验于 2026-12-17。Star 数只用于排序，不代表对本站的适用度。</p>
        <span class="pill-note">GitHub 核验 · 2026-12-17</span>
      </div>
    </header>
    <div class="design-tools reveal">
      <div class="filter-chips" role="group" aria-label="按方向筛选设计参考">{filters}</div>
      <label class="search-field">{icon("search", 15)}<input type="search" id="designSearch" placeholder="搜索仓库、原则或关键词" aria-label="搜索设计参考" autocomplete="off"></label>
    </div>
    <div class="design-groups">{"".join(groups)}</div>
    <p class="repo-empty" id="designEmpty" hidden>没有匹配的项目，换个关键词试试。</p>
    <div class="design-note reveal">
      <h3>参考的是原则，不是皮肤。</h3>
      <p>本站没有加载任何 UI 框架或字体 CDN：使用系统字体、原生 HTML/CSS 与少量 JavaScript，动效全部可由 <code>prefers-reduced-motion</code> 关闭。Apple HIG 官方指南见 <a href="https://developer.apple.com/design/human-interface-guidelines/" target="_blank" rel="noopener">developer.apple.com/design {icon("arrow-up-right", 12)}</a>；其他自动化项目核验见 <a href="index.html#repos">首页 GitHub 区</a>。</p>
    </div>
  </div>
</section>
</main>
{footer("design")}
<script src="app.js" defer></script>
</body>
</html>'''
    (ROOT / "design-references.html").write_text(html_doc, encoding="utf-8")


if __name__ == "__main__":
    (ROOT / "assets").mkdir(exist_ok=True)
    home_html()
    design_html()
    print("built index.html", (ROOT / "index.html").stat().st_size)
    print("built design-references.html", (ROOT / "design-references.html").stat().st_size)
