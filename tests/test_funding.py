import pandas as pd
import pytest

from funding import ASSETS, cash_flows, funding, hedge_ratio, liabilities, scenarios


def test_present_value_by_hand():
    assert liabilities(pd.Series([100.0, 100.0], index=[1, 2]), .05, 0) == pytest.approx(100 / 1.05 + 100 / 1.05**2)
    assert liabilities(pd.Series([100.0], index=[10]), .03, .03) == pytest.approx(100)      # inflation cancels discounting


def test_scenarios_move_the_right_way():
    t = scenarios(ASSETS, cash_flows()).change_in_level
    assert t["Rates -1%"] < 0 < t["Rates +1%"] and t["Inflation +0.5%"] < 0 and t["Equities -25%"] < 0
    assert t["Rates -1% and equities -25%"] == t.min()


def test_equity_shock_only_hits_equity():
    a, b = funding(ASSETS, cash_flows()), funding(ASSETS, cash_flows(), equity_shock=-.25)
    assert a["assets_m"] - b["assets_m"] == pytest.approx(45) and a["liabilities_m"] == b["liabilities_m"]


def test_hedge_ratio():
    assert 0 < hedge_ratio(ASSETS, cash_flows()) < 1 and hedge_ratio(ASSETS.assign(duration=0.0), cash_flows()) == 0
