# sidebiz-09-ai-automation-packages

方向 09：AI 自动化工作流（n8n / Coze / 飞书）轻量套餐配置研究站。

- 在线：https://wulinjun007.github.io/sidebiz-09-ai-automation-packages/
- 完整报告：report.md
- 套餐配置器：首页 #tool（勾选触发 / 处理 / 输出，实时流程板，成本与工时估算，重试 / 兜底 / 人工退回检查，导出 n8n JSON、配置清单、报价草稿）
- 生成器：samples/wf-builder.js（页面与试跑脚本共用）
- 工作流样例：samples/workflows/（完整骨架、精简骨架、演示流程、重试对照、故意写坏的对照组）
- 试跑脚本与输出：trials/（t1 n8n 执行、t1b 重试、t2 n8n-mcp 校验、t2b 对照组、t3 飞书事件验签）
- 迭代记录：iterations/ROUND_LOG.md

凭据说明：本仓库不含任何凭据。工作流里只有 <YOUR_...> 占位符；t3 使用运行时临时生成的测试密钥，不落盘。真实使用时，请在你自己的 n8n 凭据库里填写。

许可提醒：n8n 采用 Sustainable Use License（非 OSI），适合为客户自用部署配置流程，不要把 n8n 本身包装成托管服务出售。示意图为 AI 生成（页面图注已标明），以 base64 内嵌在 assets-data-*.js。定价、工时、单价均为建议值或示例值。

部署：gh-pages 分支直接发布，没有自定义 GitHub Actions 工作流。
