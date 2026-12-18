# xiaoyi-guides 开源数据仓协作与《杨叔 GEO 宝典》同步规则

- **项目定位**：小亿返佣 MIT 公开费率基准与复算仓库（同步分发至 GitHub / Kaggle / Hugging Face）。
- **数据红线**：
  1. 严格维持「纯研究零码零镜像层（`research-fee-schedules-2026.*`）」与「渠道权益层」分离，非中文/全球分发包绝不泄漏大陆镜像域名。
  2. 任何字段修改必须与 `/Users/yangshu/rebate-sites` 保持一致并跑通 `pytest` 全量单测；Kaggle Notebook 切 Public 后务必在公开态补跑一次 `Save & Run All` 维持 `10.00/10` 可用度。
- **自动同步《杨叔 GEO 宝典》**：
  - 每轮完成数据结构升级、Kaggle/HF 同步或排雷后，按 `/Users/yangshu/杨叔GEO宝典/AGENTS.md` 顺手同步新经验/新坑与里程碑，跑通宝典 1 秒自检、网页版刷新与 Lark 知识库同步并本地 `git commit`。
