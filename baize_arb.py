#!/usr/bin/env python3
"""BAIZE ARBITRAGE — 全球套利机会雷达（研究工具，非投资建议）

零配置 Python 标准库。功能：
- demo: 离线模拟数据跑资金费率差扫描 + 净收益 + 评分
- scan: 尝试公开 API（Binance/Hyperliquid 公开行情，无需密钥），失败优雅降级到模拟数据并标注
- calc: 净收益计算器
- score: 机会评分
- serve: 网页版 http://127.0.0.1:8770

不自动下单、不需要交易/提现权限、不承诺收益。示例数据为模拟。
"""
import argparse, json, math, sys, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

# 模拟示例数据（非实时行情）：每8小时资金费率
DEMO = [
    {"symbol":"BTC","venue_a":"Binance","rate_a":0.00010,"venue_b":"Hyperliquid","rate_b":-0.00005,"liquidity":95,"stability":80},
    {"symbol":"ETH","venue_a":"OKX","rate_a":0.00008,"venue_b":"Hyperliquid","rate_b":0.00001,"liquidity":90,"stability":75},
    {"symbol":"SOL","venue_a":"Bybit","rate_a":0.00015,"venue_b":"Binance","rate_b":0.00002,"liquidity":85,"stability":65},
    {"symbol":"XRP","venue_a":"Hyperliquid","rate_a":0.00030,"venue_b":"Bybit","rate_b":0.00004,"liquidity":70,"stability":45},
    {"symbol":"DOGE","venue_a":"Binance","rate_a":0.00003,"venue_b":"OKX","rate_b":0.000025,"liquidity":75,"stability":60},
]

def net_pnl(notional=1000.0, rate_a=0.0001, rate_b=-0.00005, days=7,
            fee_rate=0.0005, slippage_rate=0.0002, other_cost=0.5):
    """两边各 notional，做空高费率方、做多低费率方。费率均为每8小时。"""
    spread = abs(rate_a - rate_b)
    settlements = days * 3
    gross = notional * spread * settlements
    # 开+平，两条腿：4 次成交
    fees = notional * fee_rate * 4
    slippage = notional * slippage_rate * 4
    net = gross - fees - slippage - other_cost
    capital = notional * 2
    annual = (net / capital) * (365 / days) * 100 if days else 0
    return {"spread_8h": spread, "gross": round(gross,4), "fees": round(fees,4),
            "slippage": round(slippage,4), "other": other_cost,
            "net": round(net,4), "capital": capital,
            "net_annual_pct": round(annual,2)}

def score(net_annual_pct, liquidity, stability, hedge=85, venue_risk=80, cost_certainty=75):
    """100分制：净收益25 流动性20 稳定性20 对冲15 场所10 成本确定性10"""
    net_part = max(0.0, min(25.0, net_annual_pct / 20.0 * 25.0))  # 20%年化满分
    total = (net_part + liquidity/100*20 + stability/100*20 +
             hedge/100*15 + venue_risk/100*10 + cost_certainty/100*10)
    total = round(total,1)
    verdict = "优先研究" if total>=80 else "模拟交易" if total>=65 else "观察" if total>=50 else "排除"
    return {"score": total, "verdict": verdict}

def evaluate(rows, notional=1000.0, days=7):
    out=[]
    for r in rows:
        pnl = net_pnl(notional, r["rate_a"], r["rate_b"], days)
        sc = score(pnl["net_annual_pct"], r.get("liquidity",70), r.get("stability",60))
        out.append({**r, **pnl, **sc})
    return sorted(out, key=lambda x: x["score"], reverse=True)

def fetch_public():
    """公开行情，无密钥。失败返回 None。"""
    try:
        req = urllib.request.Request("https://fapi.binance.com/fapi/v1/premiumIndex",
                                     headers={"User-Agent":"baize-arbitrage/1.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode())
        rows=[]
        for sym in ["BTCUSDT","ETHUSDT","SOLUSDT","XRPUSDT","DOGEUSDT"]:
            hit=[d for d in data if d.get("symbol")==sym]
            if hit:
                rows.append({"symbol":sym.replace("USDT",""),"venue_a":"Binance",
                             "rate_a":float(hit[0].get("lastFundingRate",0)),
                             "venue_b":"(待接第二所)","rate_b":0.0,
                             "liquidity":90,"stability":70})
        return rows or None
    except Exception:
        return None

def print_report(rows, source):
    print(f"BAIZE ARBITRAGE 资金费率差扫描 | 数据来源: {source}")
    print("研究工具，非投资建议；净收益已扣假设手续费/滑点，不承诺收益。\n")
    for r in evaluate(rows):
        print(f"{r['symbol']:5s} {r['venue_a']} {r['rate_a']*100:+.4f}%/8h vs "
              f"{r['venue_b']} {r['rate_b']*100:+.4f}%/8h | 价差 {r['spread_8h']*100:.4f}%/8h | "
              f"7天净 ${r['net']} | 净年化 {r['net_annual_pct']}% | 评分 {r['score']} {r['verdict']}")

HTML = """<!doctype html><html lang="zh"><head><meta charset="utf-8">
<title>BAIZE ARBITRAGE 全球套利机会雷达</title>
<style>body{font-family:system-ui;background:#FAF6EE;color:#2B2620;max-width:860px;margin:40px auto;padding:0 20px}
h1{color:#B28D3E}table{width:100%;border-collapse:collapse;background:#fff}
td,th{border:1px solid #e5dcc8;padding:8px;text-align:left}.note{color:#8a7a5c;font-size:14px}</style></head>
<body><h1>BAIZE ARBITRAGE｜全球套利机会雷达</h1>
<p>借AI之翼，立财富之基，守修行之魂。不预测涨跌，寻找定价偏差。</p>
<p class="note">研究工具，非投资建议。下方为模拟示例数据，非实时行情；净收益已扣假设手续费与滑点，不承诺收益。不自动下单。</p>
<table><tr><th>品种</th><th>费率差/8h</th><th>7天净收益($1000/边)</th><th>净年化</th><th>评分</th><th>结论</th></tr>
ROWS</table>
<p>付费诊断/订阅：<a href="https://afdian.com/a/opcbaize">爱发电 opcbaize</a> ·
资源索引：<a href="https://t.me/BaizeGlobalIndexBot">@BaizeGlobalIndexBot</a></p>
</body></html>"""

def serve(port=8770):
    rows_html="".join(
        f"<tr><td>{r['symbol']}</td><td>{r['spread_8h']*100:.4f}%</td><td>${r['net']}</td>"
        f"<td>{r['net_annual_pct']}%</td><td>{r['score']}</td><td>{r['verdict']}</td></tr>"
        for r in evaluate(DEMO))
    page = HTML.replace("ROWS", rows_html).encode()
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8")
            self.end_headers(); self.wfile.write(page)
        def log_message(self,*a): pass
    print(f"http://127.0.0.1:{port}")
    HTTPServer(("127.0.0.1",port),H).serve_forever()

def main():
    p=argparse.ArgumentParser(description="BAIZE ARBITRAGE 研究工具（非投资建议）")
    sub=p.add_subparsers(dest="cmd")
    sub.add_parser("demo"); sub.add_parser("scan")
    c=sub.add_parser("calc"); c.add_argument("--notional",type=float,default=1000)
    c.add_argument("--rate-a",type=float,default=0.0001); c.add_argument("--rate-b",type=float,default=-0.00005)
    c.add_argument("--days",type=float,default=7)
    s=sub.add_parser("serve"); s.add_argument("--port",type=int,default=8770)
    a=p.parse_args()
    if a.cmd=="scan":
        rows=fetch_public()
        if rows: print_report(rows,"Binance公开行情（单所费率，第二所待接）")
        else: print_report(DEMO,"模拟示例（公开API不可达，已降级）")
    elif a.cmd=="calc":
        print(json.dumps(net_pnl(a.notional,a.rate_a,a.rate_b,a.days),ensure_ascii=False,indent=2))
    elif a.cmd=="serve":
        serve(a.port)
    else:
        print_report(DEMO,"模拟示例数据（非实时行情）")

if __name__=="__main__":
    main()
