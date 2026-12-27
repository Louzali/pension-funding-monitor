"""Pension scheme funding level and what-if scenarios: python funding.py"""
from pathlib import Path

import numpy as np
import pandas as pd

ASSETS = pd.DataFrame([("Equity", 180.0, 0.0), ("Corporate bonds", 120.0, 7.0), ("Government bonds", 160.0, 16.0), ("Property", 40.0, 0.0)],
                      columns=["asset_class", "value_m", "duration"])


def cash_flows(years: int = 60) -> pd.Series:
    """Expected yearly pension payments in EUR m, before inflation: rising for 15 years, then running off."""
    t = np.arange(1, years + 1)
    return pd.Series(np.where(t <= 15, 14 + .8 * t, 26 * np.exp(-(np.maximum(t - 15, 0) / 24) ** 1.6)), index=t)


def liabilities(flows: pd.Series, discount: float, inflation: float) -> float:
    t = flows.index.to_numpy()
    return float((flows * (1 + inflation) ** t / (1 + discount) ** t).sum())


def funding(assets: pd.DataFrame, flows: pd.Series, discount=.038, inflation=.02, rate_shock=0.0, inflation_shock=0.0, equity_shock=0.0) -> dict:
    v = assets.value_m * (1 - assets.duration * rate_shock)
    v = v * np.where(assets.asset_class == "Equity", 1 + equity_shock, 1)
    a, l = float(v.sum()), liabilities(flows, discount + rate_shock, inflation + inflation_shock)
    return {"assets_m": a, "liabilities_m": l, "surplus_m": a - l, "funding_level": a / l}


def scenarios(assets: pd.DataFrame, flows: pd.Series) -> pd.DataFrame:
    cases = {"Today": {}, "Rates -1%": {"rate_shock": -.01}, "Rates +1%": {"rate_shock": .01}, "Inflation +0.5%": {"inflation_shock": .005},
             "Equities -25%": {"equity_shock": -.25}, "Rates -1% and equities -25%": {"rate_shock": -.01, "equity_shock": -.25}}
    t = pd.DataFrame({k: funding(assets, flows, **v) for k, v in cases.items()}).T
    t["change_in_level"] = t.funding_level - t.loc["Today", "funding_level"]
    return t


def hedge_ratio(assets: pd.DataFrame, flows: pd.Series, bp: float = .0001) -> float:
    """Share of the liabilities' interest rate risk that the assets offset."""
    up, now = funding(assets, flows, rate_shock=bp), funding(assets, flows)
    return (up["assets_m"] - now["assets_m"]) / (up["liabilities_m"] - now["liabilities_m"])


if __name__ == "__main__":
    f = cash_flows(); t = scenarios(ASSETS, f); h = hedge_ratio(ASSETS, f)
    Path("outputs").mkdir(exist_ok=True)
    with pd.ExcelWriter("outputs/funding_report.xlsx", engine="xlsxwriter") as xl:
        t.to_excel(xl, sheet_name="Scenarios"); ASSETS.to_excel(xl, sheet_name="Assets", index=False); f.rename("payment_m").to_excel(xl, sheet_name="Payments", index_label="year")
        ws, n, p = xl.sheets["Scenarios"], xl.book.add_format({"num_format": "#,##0.0"}), xl.book.add_format({"num_format": "0.0%"})
        ws.set_column(0, 0, 30); ws.set_column(1, 3, 14, n); ws.set_column(4, 5, 16, p)
        ch = xl.book.add_chart({"type": "bar"}); ch.add_series({"categories": ["Scenarios", 1, 0, len(t), 0], "values": ["Scenarios", 1, 4, len(t), 4], "data_labels": {"value": True}, "fill": {"color": "#1F4E79"}})
        ch.set_title({"name": "Funding level by scenario"}); ch.set_legend({"none": True}); ch.set_y_axis({"reverse": True}); ws.insert_chart("A10", ch, {"x_scale": 1.4})
    print(t.round(3).to_string()); print(f"\nInterest rate hedge ratio: {h:.0%}")
