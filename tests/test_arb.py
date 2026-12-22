import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from baize_arb import net_pnl, score, evaluate, DEMO

def test_net_pnl_example():
    # 文章假设例：1000/边，费率差0.015%/8h，7天毛3.15
    r = net_pnl(1000, 0.0001, -0.00005, 7, fee_rate=0, slippage_rate=0, other_cost=0)
    assert abs(r["gross"] - 3.15) < 1e-6

def test_costs_reduce_net():
    r = net_pnl(1000, 0.0001, -0.00005, 7)
    assert r["net"] < r["gross"]

def test_score_bounds():
    assert 0 <= score(10, 90, 80)["score"] <= 100
    assert score(-5, 10, 10)["verdict"] == "排除"

def test_evaluate_sorted():
    rows = evaluate(DEMO)
    assert rows[0]["score"] >= rows[-1]["score"]
    assert len(rows) == len(DEMO)
