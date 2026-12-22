# BAIZE ARBITRAGE｜全球套利机会雷达

**opc|白泽 · 借AI之翼，立财富之基，守修行之魂**

## 🌐 网页版工具（点开直接用，不用装）

**https://caiyuangungunlai.github.io/baize-arbitrage/**
> ⚠️ 工具页启用中：若上方链接暂时打不开，是 GitHub Pages 尚未启用（仓库 Settings → Pages → Deploy from a branch → main → /docs → Save 后约 1 分钟可用）。

手机/电脑点开就能用：输入参数出结果，可复制/下载。免费版直接用，付费档见爱发电 https://afdian.com/a/opcbaize
不预测涨跌，寻找全球市场定价偏差。研究工具，**不是投资建议，不承诺收益，不自动下单，不需要交易/提现权限。**

配套文章：《BAIZE ARBITRAGE：不预测涨跌，寻找全球市场定价偏差》（writing 仓库）。

## 能直接跑（零配置，Python 3 标准库）

```bash
python3 baize_arb.py demo     # 离线模拟数据：资金费率差扫描+净收益+评分
python3 baize_arb.py scan     # 尝试 Binance 公开行情（无密钥），失败自动降级模拟并标注
python3 baize_arb.py calc --notional 1000 --rate-a 0.0001 --rate-b -0.00005 --days 7
python3 baize_arb.py serve    # 网页版 （本地运行后浏览器打开）
```

## 它算什么

- **Funding Spread**：跨交易所永续资金费率差（统一 8 小时结算口径）。
- **净收益**：资金费率收益 − 手续费 − 滑点 − 其他成本，给出净年化。毛年化会骗人，这里只报扣成本后的。
- **机会评分 100 分**：净收益 25 / 流动性 20 / 稳定性 20 / 对冲有效性 15 / 场所风险 10 / 成本确定性 10。80+ 优先研究，65–79 模拟，50–64 观察，<50 排除。初始规则，待回测校准。

示例数据为**模拟**，非实时行情；scan 的公开数据也只是单所费率，第二所接入后才构成真实价差。

## 路线图

资金费率差（本版）→ 股票永续基差 → 并购事件 → ETF 折溢价 → 外汇三角 → 统计套利。先 30 天模拟验证净收益，再谈小额实盘与订阅产品。

## 付费与入口

- 付费诊断/订阅：[爱发电 opcbaize](https://afdian.com/a/opcbaize)（¥99 工作流包 / ¥499 一对一诊断，只需付 1 个月）
- 资源索引机器人：[@BaizeGlobalIndexBot](https://t.me/BaizeGlobalIndexBot)

## 边界

提供研究数据与工具，不提供个性化投资建议，不代客交易。免费 API 数据再分发须核实条款；商业订阅卖计算结果与分析。所有收益数字为假设测算或他人自报未核验。

MIT License
