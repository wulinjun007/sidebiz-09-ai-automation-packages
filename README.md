# 兜底 09 · FALLBACK

AI 自动化工作流（n8n / 飞书 / Coze）轻量套餐研究站。

- 在线：https://wulinjun007.github.io/sidebiz-09-ai-automation-packages/
- 设计基准页：https://wulinjun007.github.io/sidebiz-09-ai-automation-packages/design-references.html
- 完整报告：[report.md](report.md)

## 这版网站是什么

把「AI 自动化套餐」从一份研究表格，重新包装成一款产品：

- **主张**：自动化，坏了也有人兜底。固定范围、固定交付，内置重试、超时降级与人工退回。
- **首屏**：三条故障路线的交互演示（正常 / 模型超时 / 人工退回），全部用真实流程绘制，不是装饰动画。
- **三款套餐**：A 咨询登记 ¥99 / B 日报汇总 ¥199 / C 客户跟进 ¥399（建议价，待 7 天验证）。每个套餐写明输入、处理、输出、交付物与售后边界。
- **Flow Studio 配置器**：勾选触发源、处理节点、输出和故障处理，实时生成流程、成本、工时、交付检查和 n8n JSON / 配置清单 / 报价草稿；只在浏览器本地计算，不含任何真实凭据。
- **本机实测**：t1 / t1b / t2 / t2b / t3 的真实耗时与结果，原始输出在 `trials/`。
- **GitHub 20 项目**：可按方向筛选、搜索，点开查看机制、可借用点、证据、试跑指令与 commit。
- **全球赛道**：Zapier（tasks）、Make（credits）、n8n（executions）的计费单位对比，n8n 许可证边界，以及 durable execution / fallback 的全球参照。
- **7 天验证与证据边界**：成功线、止损线、凭据与数据合规、5 轮去 AI 味迭代记录。
- **50 个开源设计基准**：从 Apple HIG、Primer、Carbon 到 Radix、Motion、Lucide，逐条写明「本站借鉴了什么」。数据在 [design-repos.json](design-repos.json)。

## 设计说明

- 视觉方向：Apple 产品页 / 主题演讲的叙事方式——黑、白、浅灰大色块，大字号紧字距标题，Bento 卡片，充足留白，蓝 / 橙 / 粉只承担三种流程状态的含义。
- 没有外部字体、图片 CDN、UI 框架或统计脚本；页面由系统字体、原生 HTML/CSS 与约 36 KB 的原生 JavaScript 构成。
- 动效只解释状态：故障路线的路径描边与节点点亮、滚动进入的轻量显现、复制 / 下载反馈；全部尊重 `prefers-reduced-motion`。
- 可视化均由真实数据或真实流程生成：路线图、配置器流程、评分环、架构四层、计费单位对比。

## 目录

| 路径 | 内容 |
|---|---|
| `build_site.py` | 生成 `index.html` 与 `design-references.html` |
| `styles.css` / `app.js` | 全站样式与交互（原生 JS） |
| `design-repos.json` | 50 个开源设计参考项目的核验数据 |
| `samples/` | 项目核验 JSON、工作流生成器 `wf-builder.js`、工作流 JSON |
| `trials/` | 本机试跑脚本与原始输出（t1 / t1b / t2 / t2b / t3） |
| `iterations/` | 5 轮去 AI 味迭代记录 |
| `report.md` | 完整研究报告（含 20 个项目的逐项分析） |
| `diagrams/` | 报告配套的 20 张项目结构图与三分支总图 |
| `assets/` | favicon、Open Graph 分享图 |

## 本地运行

```bash
python3 build_site.py
python3 -m http.server 4173
# 打开 http://127.0.0.1:4173/
```

修改内容时：数据与 HTML 模板在 `build_site.py` / `samples/` / `trials/`；改完运行 `python3 build_site.py`。`report.md` 是独立的研究报告，不参与页面构建。

## 部署

GitHub Pages 直接发布 `gh-pages` 分支根目录（无自定义 Actions）：

1. 提交并推送 `main` 分支（源码与页面）。
2. 将同一份站点内容同步到 `gh-pages` 分支并推送。
3. 等待 Pages 构建完成，检查线上页面与资源。

## 数据与口径

- GitHub 20 个项目数据抓取于 2026-12-17 04:33–04:40（上海时间）；设计参考 50 个项目数据核验于 2026-12-17。Stars 会变化。
- 实测环境：n8n 2.50.14、n8n-mcp 2.107.0、飞书 node-sdk 1.78.0。
- 定价、工时、单价均为建议值或示例值；飞书真实 API 未调用，客户环境跑通与真实付费尚未开始。
- 生成的 n8n JSON 只含 `<YOUR_...>` 占位符，不含任何凭据。n8n 采用 Sustainable Use License（非 OSI 开源）：适合按客户自己的实例交付流程，不要把 n8n 本身白标成托管服务出售。
- 不做境外模型账号代注册、API 中转或转售、越狱提示词。
