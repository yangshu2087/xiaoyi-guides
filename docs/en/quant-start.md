# XiaoYi Quant: deployment and strategy checks

[简体中文](../zh-CN/quant-start.md) · [Website usage guide (Chinese)](https://xiaoyi.app/guide/) · [Deployment (Chinese)](https://xiaoyi.app/download/)

This is a summary of the public website workflow, dated 2026-12-02. Actual account capabilities and controls depend on the current product and account.

1. **Deploy and sign in to your own workbench.** Follow the website instructions for a self-hosted node. The website provides information and downloads; credentials and execution stay on your node.
2. **Add the account and check permissions.** In the account area, add the exchange API and run its checks. Read access, eligibility, supported products and trading permission are separate; reading assets does not establish permission to run a strategy.
3. **Select a strategy and instrument.** Public pages describe T01 crypto-contract grids, T02 stock-contract grids and spot-grid use cases. Confirm the products available to your account, then review funds, spacing and supported protection settings. Capabilities are not universal across exchanges or products.
4. **Review the saved draft before starting.** A template stores reusable parameters; a draft binds the selected account, API and instruments. Saving does not start a strategy. Copying a draft does not copy existing positions or orders.
5. **Choose the intended operation.** Review the difference between close-only, pause and cycle-stop in the [operation guide (Chinese)](https://xiaoyi.app/guide/#guide-controls). Check the resulting order and position state after an action.
6. **Verify updates and recovery.** Check the update task, actual version and result, then account access, strategy configuration, protection and original orders. A restored connection alone is not complete recovery. Use the [maintenance guide (Chinese)](https://xiaoyi.app/guide/#guide-maintenance).

The repository's [single-cycle grid-cost tool](../../tools/README.en.md) calculates an illustrative buy/sell cost breakdown. It contains no strategy execution logic, backtest or return forecast.
