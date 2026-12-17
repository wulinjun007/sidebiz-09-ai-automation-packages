(function () {
  'use strict';

  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  var reduceMotion = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  var hasIO = 'IntersectionObserver' in window;

  function esc(value) {
    return String(value).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function fmtStars(n) {
    return n >= 1000 ? (n / 1000).toFixed(1) + 'k' : String(n);
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).then(function () { return true; }, function () { return legacyCopy(text); });
    }
    return Promise.resolve(legacyCopy(text));
  }

  function legacyCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.cssText = 'position:fixed;top:-1000px;left:-1000px;opacity:0';
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
    ta.remove();
    return ok;
  }

  function flashLabel(el, text, ms) {
    if (!el) return;
    var span = el.querySelector('span') || el;
    var old = span.getAttribute('data-old-label') || span.textContent;
    span.setAttribute('data-old-label', old);
    span.textContent = text;
    clearTimeout(el._flashTimer);
    el._flashTimer = setTimeout(function () { span.textContent = old; }, ms || 1600);
  }

  // -------------------------------------------------------------------------
  // Header + mobile menu
  // -------------------------------------------------------------------------
  function initHeader() {
    var header = $('[data-header]');
    if (!header) return;
    var toggle = $('.menu-toggle', header);
    var menu = $('#mobile-menu');
    function setMenu(open) {
      if (!toggle || !menu) return;
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      toggle.setAttribute('aria-label', open ? '关闭菜单' : '打开菜单');
      menu.hidden = !open;
    }
    if (toggle && menu) {
      toggle.addEventListener('click', function () {
        setMenu(toggle.getAttribute('aria-expanded') !== 'true');
      });
      menu.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setMenu(false); });
    }
    var onScroll = function () { header.classList.toggle('is-scrolled', window.scrollY > 8); };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });

    // Active nav highlight
    var links = {};
    $$('[data-nav]', header).forEach(function (a) { links[a.getAttribute('data-nav')] = a; });
    var sections = Object.keys(links).map(function (id) { return document.getElementById(id); }).filter(Boolean);
    if (hasIO && sections.length) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          Object.keys(links).forEach(function (id) { links[id].classList.toggle('is-active', id === entry.target.id); });
        });
      }, { rootMargin: '-35% 0px -55% 0px', threshold: 0 });
      sections.forEach(function (sec) { io.observe(sec); });
    }
  }

  // -------------------------------------------------------------------------
  // Scroll reveal
  // -------------------------------------------------------------------------
  function initReveal() {
    var els = $$('.reveal');
    if (!els.length) return;
    if (!hasIO || reduceMotion.matches) {
      els.forEach(function (el) { el.classList.add('is-visible'); });
      return;
    }
    var io = new IntersectionObserver(function (entries, obs) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('is-visible');
        obs.unobserve(entry.target);
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -36px 0px' });
    els.forEach(function (el) { io.observe(el); });
  }

  // -------------------------------------------------------------------------
  // Hero flow theater
  // -------------------------------------------------------------------------
  function initTheater() {
    var card = $('[data-theater]');
    if (!card) return;

    var ROUTES = {
      normal: {
        status: '正在运行 · 正常路线',
        note: '表单 → AI 分类 → 人工确认 → 写入多维表格并通知。',
        time: 't1 · 1.080 s 实测',
        start: 'n1',
        steps: [
          { edge: 'e1', to: 'n2' },
          { edge: 'e2', to: 'n3' },
          { edge: 'e3', to: 'n4' }
        ]
      },
      timeout: {
        status: '已降级 · 流程没有中断',
        note: '模型重试 3 次仍失败 → 本地规则分类并标记「待人工分类」→ 进入人工队列。',
        time: 't1b · 重试 3 次后走兜底',
        start: 'n1',
        steps: [
          { edge: 'e1', to: 'n2', warn: true },
          { edge: 'eFall1', to: 'n2b', warn: true },
          { edge: 'eFall2', to: 'n3', warn: true },
          { edge: 'e3', to: 'n4' }
        ]
      },
      return: {
        status: '已退回 · 只重做这一条',
        note: '审批人点「退回」→ 只把这一条送回 AI 重做，其余结果保留。',
        time: '退回 > 2 次转人工',
        start: 'n1',
        steps: [
          { edge: 'e1', to: 'n2' },
          { edge: 'e2', to: 'n3' },
          { edge: 'eReturn', to: 'n2', back: true },
          { edge: 'e2', to: 'n3' },
          { edge: 'e3', to: 'n4' }
        ]
      }
    };

    var tabs = $$('[data-route-btn]', card);
    var statusEl = $('[data-theater-status]', card);
    var noteEl = $('[data-theater-note]', card);
    var timeEl = $('[data-theater-time]', card);
    var packet = $('[data-packet]', card);
    var edges = $$('.fedge', card);
    var nodes = $$('.fnode', card);
    var edgeByKey = {};
    var nodeByKey = {};
    edges.forEach(function (e) { edgeByKey[e.dataset.edge] = e; });
    nodes.forEach(function (n) { nodeByKey[n.dataset.node] = n; });

    var current = 'normal';
    var runId = 0;
    var raf = 0;
    var baseEdges = ['e1', 'e2', 'e3'];

    function easeInOut(t) { return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; }
    function wait(ms) { return new Promise(function (resolve) { setTimeout(resolve, ms); }); }

    function stopAnim() {
      runId += 1;
      cancelAnimationFrame(raf);
      if (packet) packet.style.opacity = '0';
    }

    function resetGraph() {
      edges.forEach(function (e) { e.classList.remove('is-active', 'is-done', 'is-visible', 'is-faint'); });
      nodes.forEach(function (n) { n.classList.remove('is-active', 'is-done', 'is-visible', 'is-warn', 'is-return'); });
    }

    function animateStep(step, id) {
      return new Promise(function (resolve) {
        var path = edgeByKey[step.edge];
        var target = nodeByKey[step.to];
        if (!path) { resolve(); return; }
        var len = path.getTotalLength();
        var dur = Math.max(430, Math.min(880, len * 3.1));
        nodes.forEach(function (n) {
          if (n.classList.contains('is-active') && n !== target) {
            n.classList.remove('is-active');
            n.classList.add('is-done');
          }
        });
        edges.forEach(function (e) { if (e !== path) e.classList.remove('is-active'); });
        path.classList.remove('is-done');
        path.classList.add('is-active');
        if (target) {
          target.classList.add('is-visible', 'is-active');
          if (step.warn) target.classList.add('is-warn');
          if (step.back) target.classList.add('is-return');
        }
        var startPt = path.getPointAtLength(0);
        packet.setAttribute('cx', startPt.x);
        packet.setAttribute('cy', startPt.y);
        packet.style.opacity = '1';
        var start = performance.now();
        function frame(now) {
          if (id !== runId) { resolve(); return; }
          var p = Math.min(1, (now - start) / dur);
          var pt = path.getPointAtLength(len * easeInOut(p));
          packet.setAttribute('cx', pt.x);
          packet.setAttribute('cy', pt.y);
          if (p < 1) {
            raf = requestAnimationFrame(frame);
          } else {
            path.classList.remove('is-active');
            path.classList.add('is-done');
            packet.style.opacity = '0';
            resolve();
          }
        }
        raf = requestAnimationFrame(frame);
      });
    }

    function showStatic(cfg) {
      var start = nodeByKey[cfg.start];
      if (start) start.classList.add('is-visible', 'is-active');
      cfg.steps.forEach(function (step) {
        var e = edgeByKey[step.edge];
        var n = nodeByKey[step.to];
        if (e) e.classList.add('is-done');
        if (n) {
          n.classList.add('is-done');
          if (step.warn) n.classList.add('is-warn');
          if (step.back) n.classList.add('is-return');
        }
      });
      var last = cfg.steps.length ? nodeByKey[cfg.steps[cfg.steps.length - 1].to] : start;
      if (last) { last.classList.add('is-active'); }
    }

    function setRoute(route) {
      var cfg = ROUTES[route];
      if (!cfg) return;
      stopAnim();
      var id = runId;
      current = route;
      card.dataset.route = route;
      tabs.forEach(function (tab) {
        tab.setAttribute('aria-selected', tab.dataset.routeBtn === route ? 'true' : 'false');
      });
      statusEl.textContent = cfg.status;
      noteEl.textContent = cfg.note;
      timeEl.textContent = cfg.time;
      resetGraph();
      baseEdges.forEach(function (key) { edgeByKey[key].classList.add('is-visible'); });
      var activeEdges = {};
      cfg.steps.forEach(function (s) { activeEdges[s.edge] = true; });
      edges.forEach(function (e) {
        if (!activeEdges[e.dataset.edge]) e.classList.add('is-faint');
      });

      if (reduceMotion.matches) {
        showStatic(cfg);
        return;
      }

      var startNode = nodeByKey[cfg.start];
      if (startNode) startNode.classList.add('is-visible', 'is-active');

      wait(200).then(function () {
        if (id !== runId) return null;
        return cfg.steps.reduce(function (chain, step) {
          return chain.then(function () {
            if (id !== runId) return null;
            return animateStep(step, id).then(function () {
              if (id !== runId) return null;
              return wait(150);
            });
          });
        }, Promise.resolve());
      });
    }

    tabs.forEach(function (tab) {
      tab.addEventListener('click', function () { setRoute(tab.dataset.routeBtn); });
      tab.addEventListener('keydown', function (e) {
        if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
        e.preventDefault();
        var idx = tabs.indexOf(tab);
        var next = tabs[(idx + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length];
        next.focus();
        setRoute(next.dataset.routeBtn);
      });
    });
    var replay = $('[data-theater-play]', card);
    if (replay) replay.addEventListener('click', function () { setRoute(current); });

    if (reduceMotion.matches) {
      setRoute('normal');
    } else {
      window.setTimeout(function () { setRoute('normal'); }, 520);
    }
  }

  // -------------------------------------------------------------------------
  // Configurator
  // -------------------------------------------------------------------------
  function initStudio() {
    var boardEl = $('#board');
    if (!boardEl || !window.WFB) return;
    var W = window.WFB;
    var DEF = { triggers: ['form'], process: ['classify'], outputs: ['bitable'] };
    var tab = 'json';
    var cur = { json: '', list: '', quote: '' };

    function makePads(box, dict, group, def) {
      if (!box) return;
      Object.keys(dict).forEach(function (key) {
        var label = document.createElement('label');
        label.className = 'pad';
        var input = document.createElement('input');
        input.type = 'checkbox';
        input.dataset.g = group;
        input.value = key;
        input.checked = def.indexOf(key) >= 0;
        var span = document.createElement('span');
        span.textContent = dict[key].cn;
        label.appendChild(input);
        label.appendChild(span);
        box.appendChild(label);
      });
    }

    makePads($('#gTrig'), W.TRIG, 'triggers', DEF.triggers);
    makePads($('#gProc'), W.PROC, 'process', DEF.process);
    makePads($('#gOut'), W.OUT, 'outputs', DEF.outputs);

    function readCfg() {
      var c = { triggers: [], process: [], outputs: [], options: { timeoutFallback: $('#oFb').checked, humanReturn: $('#oRet').checked } };
      $$('.studio-controls input[data-g]').forEach(function (i) { if (i.checked) c[i.dataset.g].push(i.value); });
      return c;
    }

    function tier(c, s) {
      if (!c.triggers.length || !c.outputs.length) return ['待补全', '—'];
      if (s.nodes > 18) return ['定制', '¥800 起'];
      if (c.process.indexOf('approval') >= 0 || c.triggers.length > 2) return ['C 客户跟进', '¥399'];
      if (c.process.indexOf('summary') >= 0 || c.outputs.indexOf('notify') >= 0 || c.triggers.indexOf('schedule') >= 0) return ['B 日报汇总', '¥199'];
      return ['A 咨询登记', '¥99'];
    }

    function placeholders(wf) {
      var m = JSON.stringify(wf).match(/<YOUR_[A-Z_]+>/g) || [];
      return m.filter(function (v, i) { return m.indexOf(v) === i; });
    }

    function nodeMeta(n) {
      var map = {
        '统一字段与脱敏': ['Code', '字段与脱敏'],
        '发送审批卡片（飞书）': ['审批', '飞书卡片'],
        '等待人工确认': ['人工', '等待确认'],
        '是否通过': ['判断', '审批结果'],
        '兜底：AI 分类（本地规则）': ['兜底', '本地规则'],
        '兜底：AI 摘要（本地规则）': ['兜底', '本地规则'],
        '退回：只重做这一条': ['退回', '只重做一条'],
        '输出：写入飞书多维表格': ['输出', '写入多维表格'],
        '输出：飞书群通知': ['输出', '群通知'],
        '触发：表单提交': ['触发', '表单'],
        '触发：飞书消息（事件订阅）': ['触发', '飞书消息'],
        '触发：定时（每天 9:00）': ['触发', '定时 9:00'],
        '触发：通用 Webhook': ['触发', 'Webhook'],
        '远程模型：AI 分类': ['模型', 'AI 分类'],
        '远程模型：AI 摘要': ['模型', 'AI 摘要'],
        '解析：AI 分类': ['解析', '分类字段'],
        '解析：AI 摘要': ['解析', '摘要字段']
      };
      if (map[n.name]) return map[n.name];
      var parts = n.name.split('：');
      if (parts.length > 1) return [parts[0], parts.slice(1).join('：')];
      return [n.type.replace('n8n-nodes-base.', ''), n.name];
    }

    function nodeTone(n) {
      var name = n.name;
      if (/^触发：/.test(name)) return 't-trigger';
      if (/^兜底：/.test(name)) return 't-orange';
      if (/^退回：/.test(name) || /^等待|^是否通过|^发送审批/.test(name)) return 't-pink';
      if (/^远程模型：/.test(name)) return 't-ai';
      if (/^输出：/.test(name)) return 't-output';
      return '';
    }

    function board(wf) {
      var ns = wf.nodes || [];
      if (!ns.length) return '<div class="board-empty">先勾选至少一个触发源和一个输出。</div>';
      var NW = 114, NH = 44, colW = 150, rowH = 70, padX = 22;
      var xs = ns.map(function (n) { return n.position[0]; }).filter(function (v, i, a) { return a.indexOf(v) === i; }).sort(function (a, b) { return a - b; });
      var ys = ns.map(function (n) { return n.position[1]; }).filter(function (v, i, a) { return a.indexOf(v) === i; }).sort(function (a, b) { return a - b; });
      var col = {}, row = {};
      xs.forEach(function (x, i) { col[x] = i; });
      ys.forEach(function (y, i) { row[y] = i; });
      var contentW = (xs.length - 1) * colW + NW + padX * 2;
      var contentH = (ys.length - 1) * rowH + NH;
      var Wd = Math.max(620, contentW);
      var Ht = Math.max(222, contentH + 74);
      var offY = Math.max(18, Math.round((Ht - 28 - contentH) / 2));

      var pos = {}, byName = {};
      ns.forEach(function (n) {
        byName[n.name] = n;
        pos[n.name] = { x: padX + col[n.position[0]] * colW, y: offY + row[n.position[1]] * rowH };
      });

      var edges = [];
      Object.keys(wf.connections || {}).forEach(function (a) {
        var conn = wf.connections[a];
        if (!conn || !conn.main) return;
        var p = pos[a];
        if (!p) return;
        var srcNode = byName[a];
        conn.main.forEach(function (arr, oi) {
          arr.forEach(function (link) {
            var q = pos[link.node];
            if (!q) return;
            var cls = 'b-edge', marker = 'b-arrow';
            var d;
            if (q.x <= p.x) {
              // back edge (human return): route above the nodes
              cls += ' back'; marker = 'b-arrow-p';
              var sx = p.x + NW / 2, sy = p.y;
              var tx = q.x + NW / 2, ty = q.y;
              var topY = Math.max(10, Math.min(p.y, q.y) - 20);
              d = 'M' + sx + ' ' + sy + ' C' + sx + ' ' + topY + ' ' + tx + ' ' + topY + ' ' + tx + ' ' + (ty - 2);
            } else if (oi > 0) {
              // error output (remote model -> fallback)
              cls += ' error'; marker = 'b-arrow-o';
              var ex1 = p.x + NW / 2, ey1 = p.y + NH;
              var ex2 = q.x + NW / 2, ey2 = q.y;
              if (ey2 > ey1 + 6) {
                d = 'M' + ex1 + ' ' + ey1 + ' C' + ex1 + ' ' + (ey1 + 26) + ' ' + ex2 + ' ' + (ey2 - 28) + ' ' + ex2 + ' ' + (ey2 - 2);
              } else {
                d = 'M' + (p.x + NW) + ' ' + (p.y + NH / 2) + ' C' + (p.x + NW + 26) + ' ' + (p.y + NH / 2) + ' ' + (q.x - 26) + ' ' + (q.y + NH / 2) + ' ' + (q.x - 2) + ' ' + (q.y + NH / 2);
              }
            } else {
              if (/^兜底：/.test(a)) { cls += ' fallback'; marker = 'b-arrow-o'; }
              var x1 = p.x + NW, y1 = p.y + NH / 2;
              var x2 = q.x, y2 = q.y + NH / 2;
              if (Math.abs(y1 - y2) < 2) {
                d = 'M' + x1 + ' ' + y1 + ' H' + (x2 - 2);
              } else {
                var dx = x2 - x1;
                d = 'M' + x1 + ' ' + y1 + ' C' + (x1 + dx * 0.5) + ' ' + y1 + ' ' + (x1 + dx * 0.5) + ' ' + y2 + ' ' + (x2 - 2) + ' ' + y2;
              }
            }
            edges.push('<path class="' + cls + '" d="' + d + '" marker-end="url(#' + marker + ')"/>');
          });
        });
      });

      var nodes = ns.map(function (n) {
        var p = pos[n.name];
        var meta = nodeMeta(n);
        var kind = meta[0].length > 5 ? meta[0].slice(0, 5) : meta[0];
        var label = meta[1];
        if (label.length > 7) label = label.slice(0, 6) + '…';
        return '<g class="b-node ' + nodeTone(n) + '">' +
          '<title>' + esc(n.name) + '</title>' +
          '<rect x="' + p.x + '" y="' + p.y + '" width="' + NW + '" height="' + NH + '" rx="11"/>' +
          '<text class="b-kind" x="' + (p.x + 10) + '" y="' + (p.y + 16) + '">' + esc(kind) + '</text>' +
          '<text class="b-label" x="' + (p.x + 10) + '" y="' + (p.y + 34) + '">' + esc(label) + '</text>' +
          '</g>';
      });

      var defs = '<defs>' +
        '<marker id="b-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 10 5 0 10Z" fill="rgba(255,255,255,.55)"/></marker>' +
        '<marker id="b-arrow-o" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 10 5 0 10Z" fill="#ff9f0a"/></marker>' +
        '<marker id="b-arrow-p" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 10 5 0 10Z" fill="#ff5b7a"/></marker>' +
        '</defs>';

      return '<svg viewBox="0 0 ' + Wd + ' ' + Ht + '" width="' + Wd + '" height="' + Ht + '" role="img" aria-label="实时流程：' + ns.length + ' 个节点">' +
        defs + '<g>' + edges.join('') + '</g><g>' + nodes.join('') + '</g></svg>' +
        '<span class="board-caption">横向滑动可看全流程 · 橙色虚线＝错误 / 兜底 · 粉色虚线＝人工退回</span>';
    }

    function listMd(c, wf, s, t) {
      var need = ['你自己的 n8n（自托管或 n8n Cloud）'];
      if (c.triggers.indexOf('feishu') >= 0 || c.outputs.length) need.push('飞书自建应用（开通对应权限：多维表格写入 / 消息）');
      if (c.outputs.indexOf('notify') >= 0) need.push('飞书群自定义机器人地址');
      if (s.ai) need.push('模型服务账号（国内合规模型，OpenAI 兼容接口）');
      var cred = wf.nodes.filter(function (n) {
        return (n.parameters && n.parameters.authentication) || /凭据|敏感/.test(n.notes || '');
      }).map(function (n) { return '- ' + n.name + '：' + (n.notes || '绑定凭据'); });
      var ph = placeholders(wf);
      return '# 配置清单（' + t[0] + '）\n\n' +
        '## 范围\n' +
        '- 触发：' + c.triggers.map(function (k) { return W.TRIG[k].cn; }).join('、') + '\n' +
        '- 处理：' + (c.process.map(function (k) { return W.PROC[k].cn; }).join('、') || '无') + '\n' +
        '- 输出：' + c.outputs.map(function (k) { return W.OUT[k].cn; }).join('、') + '\n' +
        '- 节点数：' + s.nodes + '\n\n' +
        '## 你需要自备\n' + need.map(function (x) { return '- ' + x; }).join('\n') + '\n\n' +
        '## 需要你填写的占位符（文件里不含任何真实凭据）\n' + ph.map(function (x) { return '- ' + x; }).join('\n') + '\n\n' +
        '## 需要绑定凭据的节点\n' + (cred.join('\n') || '- 无') + '\n\n' +
        '## 失败处理\n' +
        '- 所有外部调用：失败重试 3 次，间隔 2 秒（建议值）\n' +
        '- 远程模型超时：' + (c.options.timeoutFallback ? '走本地规则兜底，不阻塞流程' : '未启用（建议启用）') + '\n' +
        '- 人工审批：' + (c.process.indexOf('approval') >= 0 ? (c.options.humanReturn ? '可退回，只重做这一条；退回超过 2 次转人工' : '不可退回（建议启用）') : '未包含') + '\n\n' +
        '## 数据与安全\n' +
        '- 只保留流程需要的字段，测试用假数据\n' +
        '- 对外地址（Webhook / 飞书事件）上线前加签名校验\n' +
        '- 凭据只保存在你自己的 n8n 凭据库，卖家不索要、不保存\n';
    }

    function quoteMd(c, s, t) {
      return '# 报价草稿（建议值，未验证）\n\n' +
        '| 项目 | 内容 |\n|---|---|\n' +
        '| 套餐 | ' + t[0] + ' |\n' +
        '| 价格 | ' + t[1] + ' |\n' +
        '| 包含调试 | ' + (t[0][0] === 'C' ? '3 次' : '2 次') + ' |\n' +
        '| 预估交付工时 | ' + s.hours.toFixed(1) + ' h |\n' +
        '| 月调用估算 | ' + s.calls + ' 次 AI 调用，约 ¥' + s.cost.toFixed(2) + '（模型费由你直接支付给模型服务商）|\n' +
        '| 维护（可选）| ¥49 / 月 |\n\n' +
        '边界：不代管账号；不做 API 中转；超出调试次数按次 ¥50；需求超出套餐范围转定制（¥800 起）。\n';
    }

    function render() {
      var c = readCfg();
      var wf = W.build(c);
      var runs = Math.min(5000, Math.max(50, Number($('#runs').value) || 600));
      var tokens = Math.max(100, Number($('#tok').value) || 1500);
      var price = Math.max(0, Number($('#price').value) || 0);
      var s = W.stats(c, wf, { runs: runs, tokens: tokens, price: price });
      var t = tier(c, s);
      var runsInput = $('#runs');
      runsInput.style.setProperty('--fill', ((runs - 50) / (5000 - 50) * 100).toFixed(1) + '%');
      $('#runsV').textContent = runs + ' 次';

      boardEl.innerHTML = board(wf);
      $('#flowSummary').textContent = s.nodes + ' 个节点 · ' + s.calls + ' 次 AI 调用/月 · ' + t[0];

      var meters = [
        [s.nodes, '节点数'],
        [s.calls, 'AI 调用 / 月'],
        ['¥' + s.cost.toFixed(2), '预估月模型费'],
        [s.hours.toFixed(1) + ' h', '交付工时（建议值）'],
        [t[1], t[0]]
      ];
      $('#meters').innerHTML = meters.map(function (m) {
        return '<div class="meter"><b>' + esc(m[0]) + '</b><span>' + esc(m[1]) + '</span></div>';
      }).join('');

      var checks = [];
      var hasIO = c.triggers.length > 0 && c.outputs.length > 0;
      if (!hasIO) checks.push(['bad', '至少要有 1 个触发源和 1 个输出。']);
      checks.push(s.checks.retry ? ['ok', '重试：所有外部调用节点失败重试 3 次、间隔 2 秒。'] : ['bad', '有外部调用节点没有开启重试。']);
      if (!s.ai) checks.push(['na', '超时兜底：没有远程模型节点，不需要。']);
      else checks.push(s.checks.timeout ? ['ok', '超时兜底：模型重试仍失败时走本地规则，流程不停。'] : ['bad', '缺超时兜底：远程模型一超时，整条流程就停了。']);
      if (s.checks.human === null) checks.push(['na', '人工退回：未选人工审批。模型拿不准的条目建议进人工队列。']);
      else checks.push(s.checks.human ? ['ok', '人工退回：审批不通过只重做这一条，其余保留。'] : ['bad', '人工审批没有退回分支：不通过的条目会被直接丢弃。']);
      var ph = placeholders(wf);
      checks.push(['ok', '凭据：文件里只有 ' + ph.length + ' 个占位符，不含任何密钥。']);
      if (c.triggers.indexOf('form') >= 0 || c.triggers.indexOf('feishu') >= 0) checks.push(['tip', '会接触客户输入：只保留必要字段（已加「统一字段与脱敏」节点）。']);
      if (c.triggers.indexOf('webhook') >= 0 || c.triggers.indexOf('feishu') >= 0) checks.push(['tip', '对外地址：上线前加签名校验（飞书事件用 Encrypt Key 验签）。']);
      if (c.process.indexOf('approval') >= 0 && !c.options.humanReturn) checks.push(['bad', '已选人工审批，但关闭了退回分支。']);
      $('#checks').innerHTML = checks.map(function (x) { return '<li class="' + x[0] + '">' + esc(x[1]) + '</li>'; }).join('');

      cur = {
        json: JSON.stringify(wf, null, 2),
        list: listMd(c, wf, s, t),
        quote: quoteMd(c, s, t)
      };
      $('#code').textContent = cur[tab];
    }

    $$('.studio-controls input').forEach(function (input) {
      input.addEventListener('input', render);
      input.addEventListener('change', render);
    });

    $$('#outTabs button').forEach(function (btn) {
      btn.addEventListener('click', function () {
        tab = btn.dataset.o;
        $$('#outTabs button').forEach(function (b) {
          var on = b === btn;
          b.classList.toggle('on', on);
          b.setAttribute('aria-selected', on ? 'true' : 'false');
        });
        $('#code').textContent = cur[tab] || '';
      });
    });
    $$('#outTabs button').forEach(function (btn) {
      btn.addEventListener('keydown', function (e) {
        if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
        e.preventDefault();
        var tabs = $$('#outTabs button');
        var idx = tabs.indexOf(btn);
        var next = tabs[(idx + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length];
        next.focus();
        next.click();
      });
    });

    $('#copy').addEventListener('click', function () {
      var text = cur[tab] || '';
      copyText(text).then(function (ok) {
        flashLabel($('#copy'), ok ? '已复制' : '复制失败');
      });
    });

    $('#dl').addEventListener('click', function () {
      var name = { json: 'n8n-skeleton.json', list: 'config-checklist.md', quote: 'quote-draft.md' }[tab];
      var type = tab === 'json' ? 'application/json' : 'text/markdown';
      var blob = new Blob([cur[tab] || ''], { type: type + ';charset=utf-8' });
      var a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = name;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 1200);
      flashLabel($('#dl'), '已下载');
    });

    var PRESETS = {
      a: { triggers: ['form'], process: ['classify'], outputs: ['bitable'] },
      b: { triggers: ['schedule'], process: ['summary'], outputs: ['notify'] },
      c: { triggers: ['form'], process: ['classify', 'summary', 'approval'], outputs: ['bitable', 'notify'] }
    };

    $$('[data-pick-plan]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var p = PRESETS[btn.dataset.pickPlan];
        if (!p) return;
        $$('.studio-controls input[data-g]').forEach(function (input) {
          input.checked = p[input.dataset.g].indexOf(input.value) >= 0;
        });
        $('#oFb').checked = true;
        $('#oRet').checked = true;
        render();
        boardEl.scrollLeft = 0;
        var target = document.getElementById('configurator');
        if (target) target.scrollIntoView({ behavior: reduceMotion.matches ? 'auto' : 'smooth', block: 'start' });
      });
    });

    render();
  }

  // -------------------------------------------------------------------------
  // Repository explorer + dialog
  // -------------------------------------------------------------------------
  function initRepos() {
    var dataEl = $('#repo-data');
    var dialog = $('#repoDialog');
    if (!dataEl || !dialog) return;
    var repos = JSON.parse(dataEl.textContent);
    var byRank = {};
    repos.forEach(function (r) { byRank[String(r.rank)] = r; });
    var body = $('#repoDialogBody');
    var lastFocus = null;

    function statusCls(s) { return s === '实测通过' ? 'ok' : (s === '实测受限' ? 'lim' : 'doc'); }

    function archGrid(where) {
      var layers = String(where).split(' / ');
      var heads = ['客户端', '推理', '交接', '存储'];
      return heads.map(function (head, i) {
        var raw = layers[i] || '';
        var val = raw.indexOf('：') >= 0 ? raw.split('：').slice(1).join('：') : (raw || '—');
        return '<div class="arch-cell"><span>' + esc(head) + '</span><p>' + esc(val) + '</p></div>';
      }).join('');
    }

    function dialogHTML(r) {
      var bars = [
        ['业务适配', r.fit, 40],
        ['本地远程协同', r.collab, 30],
        ['追踪恢复', r.track, 20],
        ['维护许可', r.maint, 10]
      ].map(function (b) {
        var pct = Math.round(b[1] / b[2] * 100);
        return '<div class="dlg-bar"><span>' + esc(b[0]) + ' <b>' + b[1] + '/' + b[2] + '</b></span><i><em style="width:' + pct + '%"></em></i></div>';
      }).join('');

      return '<div class="dlg-top">' +
          '<div>' +
            '<p class="dlg-rank">#' + String(r.rank).padStart(2, '0') + ' · ' + esc(r.category_cn) + ' · commit ' + esc(r.sha) + ' · ' + esc(r.date) + '</p>' +
            '<h2 id="repoDialogTitle">' + esc(r.name) + '</h2>' +
            '<div class="dlg-meta">' +
              '<span class="status-pill st-' + statusCls(r.status) + '">' + esc(r.status) + '</span>' +
              '<span>★ ' + fmtStars(r.stars) + '</span>' +
              '<span>' + esc(r.lic) + '</span>' +
              '<a href="https://github.com/' + esc(r.name) + '" target="_blank" rel="noopener">GitHub ↗</a>' +
            '</div>' +
          '</div>' +
          '<div class="dlg-score"><div class="score-ring" style="--score:' + r.score + '" aria-label="综合得分 ' + r.score + '"><span>' + r.score + '</span></div><small>SCORE</small></div>' +
        '</div>' +
        '<div class="dlg-bars">' + bars + '</div>' +
        '<div class="dlg-arch">' + archGrid(r.where) + '</div>' +
        '<div class="dlg-section"><h3>核心机制</h3><p>' + esc(r.mech) + '</p></div>' +
        '<div class="dlg-section"><h3>可借用</h3><p>' + esc(r.borrow) + '</p></div>' +
        '<div class="dlg-section"><h3>证据</h3><p>' + esc(r.ev) + '</p></div>' +
        '<div class="dlg-section"><h3>试跑指令</h3><div class="dlg-cmd-wrap"><pre class="dlg-cmd">' + esc(r.cmd) + '</pre>' +
          '<button class="dlg-copy" type="button" data-copy-cmd="' + esc(r.cmd) + '">复制指令</button></div></div>' +
        '<div class="dlg-links">' +
          '<a href="https://github.com/' + esc(r.name) + '" target="_blank" rel="noopener">仓库 ↗</a>' +
          '<a href="https://github.com/' + esc(r.name) + '/commit/' + esc(r.sha_full || r.sha) + '" target="_blank" rel="noopener">commit ' + esc(r.sha) + ' ↗</a>' +
          '<a href="report.md">完整报告</a>' +
        '</div>';
    }

    function openRepo(rank) {
      var r = byRank[String(rank)];
      if (!r) return;
      lastFocus = document.activeElement;
      body.innerHTML = dialogHTML(r);
      if (!dialog.open) dialog.showModal();
      document.body.classList.add('no-scroll');
      var closeBtn = dialog.querySelector('[data-dialog-close]');
      if (closeBtn) closeBtn.focus();
    }

    function closeRepo() {
      if (dialog.open) dialog.close();
    }

    $$('[data-repo-open]').forEach(function (btn) {
      btn.addEventListener('click', function () { openRepo(btn.dataset.repoOpen); });
    });
    dialog.addEventListener('click', function (e) {
      if (e.target === dialog) { closeRepo(); return; }
      var copyBtn = e.target.closest('[data-copy-cmd]');
      if (copyBtn) {
        copyText(copyBtn.dataset.copyCmd).then(function (ok) {
          copyBtn.textContent = ok ? '已复制' : '复制失败';
          setTimeout(function () { copyBtn.textContent = '复制指令'; }, 1600);
        });
        return;
      }
      if (e.target.closest('[data-dialog-close]')) closeRepo();
    });
    dialog.addEventListener('close', function () {
      document.body.classList.remove('no-scroll');
      if (lastFocus && document.contains(lastFocus)) lastFocus.focus();
    });

    // Filters + search
    var rows = $$('#repoTable tbody tr');
    var chips = $$('[data-repo-filter]');
    var search = $('#repoSearch');
    var countEl = $('#repoCount');
    var emptyEl = $('#repoEmpty');
    var filter = 'all';
    var query = '';

    function applyFilter() {
      var shown = 0;
      rows.forEach(function (row) {
        var okFilter = filter === 'all' || (filter === 'tested' ? /^实测/.test(row.dataset.status) : row.dataset.cat === filter);
        var okSearch = !query || row.dataset.search.indexOf(query) >= 0;
        var show = okFilter && okSearch;
        row.classList.toggle('is-hidden', !show);
        if (show) shown += 1;
      });
      if (countEl) countEl.textContent = '显示 ' + shown + ' / ' + rows.length + ' 个项目';
      if (emptyEl) emptyEl.hidden = shown !== 0;
    }

    chips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        filter = chip.dataset.repoFilter;
        chips.forEach(function (c) {
          var on = c === chip;
          c.classList.toggle('is-active', on);
          c.setAttribute('aria-pressed', on ? 'true' : 'false');
        });
        applyFilter();
      });
    });
    if (search) {
      search.addEventListener('input', function () {
        query = search.value.trim().toLowerCase();
        applyFilter();
      });
    }
    applyFilter();
  }

  // -------------------------------------------------------------------------
  // Design references directory
  // -------------------------------------------------------------------------
  function initDesign() {
    var cards = $$('.drepo');
    if (!cards.length) return;
    var chips = $$('[data-dfilter]');
    var search = $('#designSearch');
    var empty = $('#designEmpty');
    var groups = $$('.dgroup');
    var filter = 'all';
    var query = '';

    function apply() {
      var visibleCats = {};
      var count = 0;
      cards.forEach(function (card) {
        var show = (filter === 'all' || card.dataset.dcat === filter) && (!query || card.dataset.search.indexOf(query) >= 0);
        card.classList.toggle('is-hidden', !show);
        if (show) { visibleCats[card.dataset.dcat] = true; count += 1; }
      });
      groups.forEach(function (g) { g.classList.toggle('is-hidden', !visibleCats[g.dataset.dgroup]); });
      if (empty) empty.hidden = count !== 0;
    }

    chips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        filter = chip.dataset.dfilter;
        chips.forEach(function (c) {
          var on = c === chip;
          c.classList.toggle('is-active', on);
          c.setAttribute('aria-pressed', on ? 'true' : 'false');
        });
        apply();
      });
    });
    if (search) {
      search.addEventListener('input', function () {
        query = search.value.trim().toLowerCase();
        apply();
      });
    }
    apply();
  }

  function init() {
    initHeader();
    initReveal();
    initTheater();
    initStudio();
    initRepos();
    initDesign();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
