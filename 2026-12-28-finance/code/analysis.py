"""Finance analysis: Bank of England Money and Credit / Effective Rates series.

Series (Bank of England Statistical Interactive Database, downloaded 28 Dec 2026):
  LPMVTVX  Mortgage approvals for house purchase, number, seasonally adjusted
  LPMB4B3  Mortgage approvals for remortgaging (different lender), number, SA
  LPMVTVJ  Net lending secured on dwellings, GBP millions, SA
  LPMB4TC  Consumer credit, 12-month growth rate, per cent
  CFMZ6JM  Effective rate on new mortgage advances to individuals, per cent
  CFMZ6K6  Effective rate on outstanding stock of mortgages, per cent
  IUMABEDR Official Bank Rate, monthly average, per cent
Latest complete month in the download: October 2026 (published 30 Nov 2026).
"""
import json
import sqlite3
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw" / "bank_of_england_series_2015_2026.csv"
CLEAN = BASE / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

COLS = {
    "LPMVTVX": "approvals_purchase",
    "LPMB4B3": "approvals_remortgage",
    "LPMVTVJ": "net_mortgage_lending_gbp_m",
    "LPMB4TC": "consumer_credit_growth_pct",
    "CFMZ6JM": "rate_new_mortgages_pct",
    "CFMZ6K6": "rate_stock_mortgages_pct",
    "IUMABEDR": "bank_rate_pct",
}

df = pd.read_csv(RAW)
df["date"] = pd.to_datetime(df["DATE"], format="%d %b %Y")
df = df.rename(columns=COLS).drop(columns=["DATE"]).sort_values("date")
for c in COLS.values():
    df[c] = pd.to_numeric(df[c], errors="coerce")

# Keep complete months only: October 2026 is the last month with approvals data.
complete = df.dropna(subset=["approvals_purchase"]).copy()
complete["month"] = complete["date"].dt.strftime("%Y-%m")
complete.to_csv(CLEAN / "boe_monthly_clean.csv", index=False)

latest = complete.iloc[-1]
prev = complete.iloc[-2]
year_ago = complete.iloc[-13]
six_m_avg = complete.iloc[-7:-1]["approvals_purchase"].mean()
peak_2026 = complete[complete["date"].dt.year == 2026].loc[
    complete[complete["date"].dt.year == 2026]["approvals_purchase"].idxmax()
]
mar2026 = complete[complete["month"] == "2026-03"].iloc[0]
dec2025 = complete[complete["month"] == "2025-12"].iloc[0]

recent = complete.tail(24).copy()
recent["approvals_6m_avg"] = complete["approvals_purchase"].rolling(6).mean().tail(24)
recent["new_minus_stock_bp"] = (
    (recent["rate_new_mortgages_pct"] - recent["rate_stock_mortgages_pct"]) * 100
)
recent["new_minus_bank_rate_bp"] = (
    (recent["rate_new_mortgages_pct"] - recent["bank_rate_pct"]) * 100
)
recent.to_csv(CLEAN / "last_24_months.csv", index=False)

y2026 = complete[complete["date"].dt.year == 2026]
corr = y2026[["approvals_purchase", "rate_new_mortgages_pct"]].corr().iloc[0, 1]

kpis = {
    "latest_month": str(latest["month"]),
    "approvals_oct2026": int(latest["approvals_purchase"]),
    "approvals_sep2026": int(prev["approvals_purchase"]),
    "approvals_6m_avg_to_sep2026": round(float(six_m_avg)),
    "approvals_vs_6m_avg_pct": round(100 * (latest["approvals_purchase"] / six_m_avg - 1), 1),
    "approvals_yoy_pct": round(
        100 * (latest["approvals_purchase"] / year_ago["approvals_purchase"] - 1), 1
    ),
    "peak_2026_month": str(peak_2026["month"]),
    "peak_2026_approvals": int(peak_2026["approvals_purchase"]),
    "approvals_vs_peak_pct": round(
        100 * (latest["approvals_purchase"] / peak_2026["approvals_purchase"] - 1), 1
    ),
    "remortgage_oct2026": int(latest["approvals_remortgage"]),
    "remortgage_sep2026": int(prev["approvals_remortgage"]),
    "remortgage_mom_pct": round(
        100 * (latest["approvals_remortgage"] / prev["approvals_remortgage"] - 1), 1
    ),
    "remortgage_share_of_approvals_pct": round(
        100 * latest["approvals_remortgage"]
        / (latest["approvals_purchase"] + latest["approvals_remortgage"]), 1
    ),
    "net_mortgage_lending_oct2026_gbp_bn": round(
        float(latest["net_mortgage_lending_gbp_m"]) / 1000, 2
    ),
    "rate_new_oct2026": float(latest["rate_new_mortgages_pct"]),
    "rate_new_mar2026": float(mar2026["rate_new_mortgages_pct"]),
    "rate_stock_oct2026": float(latest["rate_stock_mortgages_pct"]),
    "new_minus_stock_bp": round(
        100 * (latest["rate_new_mortgages_pct"] - latest["rate_stock_mortgages_pct"])
    ),
    "bank_rate_oct2026": float(latest["bank_rate_pct"]),
    "new_minus_bank_rate_bp_oct2026": round(
        100 * (latest["rate_new_mortgages_pct"] - latest["bank_rate_pct"])
    ),
    "new_minus_bank_rate_bp_mar2026": round(
        100 * (mar2026["rate_new_mortgages_pct"] - mar2026["bank_rate_pct"])
    ),
    "consumer_credit_growth_oct2026": float(latest["consumer_credit_growth_pct"]),
    "consumer_credit_growth_dec2025": float(dec2025["consumer_credit_growth_pct"]),
    "corr_approvals_new_rate_2026": round(float(corr), 2),
    "months_in_dataset": int(len(complete)),
}
(CLEAN / "kpis.json").write_text(json.dumps(kpis, indent=2))

# SQL cross-checks on the cleaned table (see code/queries.sql)
con = sqlite3.connect(":memory:")
complete.assign(month=complete["month"]).to_sql("boe", con, index=False)
checks = {
    "sql_latest": pd.read_sql(
        "SELECT month, approvals_purchase, approvals_remortgage, "
        "consumer_credit_growth_pct FROM boe ORDER BY month DESC LIMIT 1", con
    ),
    "sql_2026_peak": pd.read_sql(
        "SELECT month, approvals_purchase FROM boe WHERE month LIKE '2026%' "
        "ORDER BY approvals_purchase DESC LIMIT 1", con
    ),
    "sql_6m_avg": pd.read_sql(
        "SELECT ROUND(AVG(approvals_purchase)) AS avg_approvals FROM "
        "(SELECT approvals_purchase FROM boe WHERE month < '2026-10' "
        "ORDER BY month DESC LIMIT 6)", con
    ),
}
for name, frame in checks.items():
    frame.to_csv(CLEAN / f"{name}.csv", index=False)

print(json.dumps(kpis, indent=2))
