"""UK public sector finances, November 2026.

Downloads monthly series from the ONS Public sector finances time series
(PUSF) dataset, cleans them, defines KPIs and calculates every figure used
in the dashboard and caption. Run from the project folder:
    python3 code/analysis.py
"""
import json
import sqlite3
import urllib.request
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw"
CLEAN = BASE / "data" / "clean"
RAW.mkdir(parents=True, exist_ok=True)
CLEAN.mkdir(parents=True, exist_ok=True)

# ONS series codes (CDIDs), Public sector finances time series (PUSF)
SERIES = {
    "borrowing_gbp_m": "DZLS",        # PS net borrowing ex public sector banks
    "current_deficit_gbp_m": "DZLT",  # PS current budget deficit ex PS banks
    "net_investment_gbp_m": "DZLW",   # PS net investment ex PS banks
    "net_debt_gbp_bn": "HF6W",        # PS net debt ex PS banks, £bn
    "net_debt_pct_gdp": "HF6X",       # PS net debt ex PS banks, % of GDP
    "cash_requirement_gbp_m": "RUUW", # CG net cash requirement
    "receipts_gbp_m": "JW2O",         # PS ex PS banks total current receipts
    "expenditure_gbp_m": "JW2Q",      # PS ex PS banks total current expenditure
    "cg_interest_ex_uplift_gbp_m": "JNYX",  # CG interest payable excl. IL gilt uplift
    "ps_interest_gbp_m": "JW2P",      # PS ex PS banks interest and dividends paid
}
URL = ("https://www.ons.gov.uk/economy/governmentpublicsectorandtaxes/"
       "publicsectorfinance/timeseries/{code}/pusf/data")


def download(code):
    req = urllib.request.Request(URL.format(code=code.lower()),
                                 headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def main():
    manifest, columns = [], {}
    for name, code in SERIES.items():
        payload = download(code)
        (RAW / f"ons_{code.lower()}.json").write_text(json.dumps(payload))
        desc = payload["description"]
        manifest.append({"series": name, "code": code, "title": desc["title"],
                         "release_date": desc.get("releaseDate"),
                         "latest_period": desc.get("date"),
                         "url": URL.format(code=code.lower())})
        values = {}
        for row in payload["months"]:
            if row["value"] in ("", "-"):
                continue
            values[pd.to_datetime(row["date"], format="%Y %b")] = float(row["value"])
        columns[name] = pd.Series(values)
    (RAW / "download-manifest.json").write_text(json.dumps(manifest, indent=2))

    df = pd.DataFrame(columns).sort_index()
    # Keep complete months only; latest complete month is November 2026.
    df = df.loc[:"2026-11-01"]
    df.index.name = "month"
    df.to_csv(CLEAN / "ons_public_sector_finances_monthly.csv")

    nov26, nov25 = df.loc["2026-11-01"], df.loc["2025-11-01"]
    fy26 = df.loc["2026-04-01":"2026-11-01"].sum(numeric_only=True)
    fy25 = df.loc["2025-04-01":"2025-11-01"].sum(numeric_only=True)
    r12 = df.loc["2025-12-01":"2026-11-01"].sum(numeric_only=True)
    r12_prev = df.loc["2024-12-01":"2025-11-01"].sum(numeric_only=True)

    def pct(new, old):
        return round((new / old - 1) * 100, 1)

    kpis = {
        "period": "April to November 2026, with November 2026 detail",
        "release_date": "22 December 2026",
        "nov_borrowing_bn": round(nov26.borrowing_gbp_m / 1000, 2),
        "nov_borrowing_prev_bn": round(nov25.borrowing_gbp_m / 1000, 2),
        "nov_borrowing_change_pct": pct(nov26.borrowing_gbp_m, nov25.borrowing_gbp_m),
        "nov_current_deficit_bn": round(nov26.current_deficit_gbp_m / 1000, 2),
        "nov_current_deficit_prev_bn": round(nov25.current_deficit_gbp_m / 1000, 2),
        "nov_current_deficit_change_pct": pct(nov26.current_deficit_gbp_m,
                                              nov25.current_deficit_gbp_m),
        "nov_net_investment_bn": round(nov26.net_investment_gbp_m / 1000, 2),
        "nov_net_investment_prev_bn": round(nov25.net_investment_gbp_m / 1000, 2),
        "student_loan_entry_bn": 5.9,  # ONS bulletin, November 2026, section 2
        "nov_borrowing_ex_entry_bn": round((nov26.borrowing_gbp_m + 5900) / 1000, 2),
        "fy_borrowing_bn": round(fy26.borrowing_gbp_m / 1000, 1),
        "fy_borrowing_change_pct": pct(fy26.borrowing_gbp_m, fy25.borrowing_gbp_m),
        "fy_current_deficit_bn": round(fy26.current_deficit_gbp_m / 1000, 1),
        "fy_current_deficit_change_pct": pct(fy26.current_deficit_gbp_m,
                                             fy25.current_deficit_gbp_m),
        "fy_receipts_bn": round(fy26.receipts_gbp_m / 1000, 1),
        "fy_receipts_growth_pct": pct(fy26.receipts_gbp_m, fy25.receipts_gbp_m),
        "fy_expenditure_bn": round(fy26.expenditure_gbp_m / 1000, 1),
        "fy_expenditure_growth_pct": pct(fy26.expenditure_gbp_m, fy25.expenditure_gbp_m),
        "fy_ps_interest_bn": round(fy26.ps_interest_gbp_m / 1000, 1),
        "fy_ps_interest_share_receipts_pct": round(
            fy26.ps_interest_gbp_m / fy26.receipts_gbp_m * 100, 1),
        "fy_ps_interest_share_receipts_prev_pct": round(
            fy25.ps_interest_gbp_m / fy25.receipts_gbp_m * 100, 1),
        "fy_cg_interest_ex_uplift_bn": round(fy26.cg_interest_ex_uplift_gbp_m / 1000, 1),
        "fy_cg_interest_growth_pct": pct(fy26.cg_interest_ex_uplift_gbp_m,
                                         fy25.cg_interest_ex_uplift_gbp_m),
        "fy_cash_requirement_bn": round(fy26.cash_requirement_gbp_m / 1000, 1),
        "fy_cash_requirement_change_pct": pct(fy26.cash_requirement_gbp_m,
                                              fy25.cash_requirement_gbp_m),
        "nov_cash_requirement_bn": round(nov26.cash_requirement_gbp_m / 1000, 1),
        "nov_cash_requirement_change_pct": pct(nov26.cash_requirement_gbp_m,
                                               nov25.cash_requirement_gbp_m),
        "net_debt_bn": float(nov26.net_debt_gbp_bn),
        "net_debt_change_yoy_bn": round(nov26.net_debt_gbp_bn - nov25.net_debt_gbp_bn, 1),
        "net_debt_pct_gdp": float(nov26.net_debt_pct_gdp),
        "net_debt_pct_gdp_prev": float(nov25.net_debt_pct_gdp),
        "net_debt_since_mar2026_bn": round(
            nov26.net_debt_gbp_bn - df.loc["2026-03-01", "net_debt_gbp_bn"], 1),
        "rolling12_borrowing_bn": round(r12.borrowing_gbp_m / 1000, 1),
        "rolling12_borrowing_change_pct": pct(r12.borrowing_gbp_m,
                                              r12_prev.borrowing_gbp_m),
    }
    (CLEAN / "kpis.json").write_text(json.dumps(kpis, indent=2))

    # Monthly table for the dashboard charts (financial year to November)
    fy = df.loc["2025-04-01":"2026-11-01"].copy()
    fy.to_csv(CLEAN / "fy_monthly_apr2025_nov2026.csv")

    # SQL cross-checks (queries in code/queries.sql)
    con = sqlite3.connect(":memory:")
    sql_df = df.reset_index()
    sql_df["month"] = sql_df["month"].dt.strftime("%Y-%m-%d")
    sql_df.to_sql("psf", con, index=False)
    checks = {
        "sql_fy_totals": """
            SELECT SUM(CASE WHEN month BETWEEN '2026-04-01' AND '2026-11-01'
                            THEN borrowing_gbp_m END) / 1000.0 AS fy26_borrowing_bn,
                   SUM(CASE WHEN month BETWEEN '2025-04-01' AND '2025-11-01'
                            THEN borrowing_gbp_m END) / 1000.0 AS fy25_borrowing_bn,
                   SUM(CASE WHEN month BETWEEN '2026-04-01' AND '2026-11-01'
                            THEN current_deficit_gbp_m END) / 1000.0 AS fy26_current_bn,
                   SUM(CASE WHEN month BETWEEN '2026-04-01' AND '2026-11-01'
                            THEN receipts_gbp_m END) / 1000.0 AS fy26_receipts_bn,
                   SUM(CASE WHEN month BETWEEN '2026-04-01' AND '2026-11-01'
                            THEN ps_interest_gbp_m END) / 1000.0 AS fy26_interest_bn
            FROM psf""",
        "sql_november": """
            SELECT month, borrowing_gbp_m / 1000.0 AS borrowing_bn,
                   current_deficit_gbp_m / 1000.0 AS current_deficit_bn,
                   net_investment_gbp_m / 1000.0 AS net_investment_bn,
                   net_debt_gbp_bn, net_debt_pct_gdp
            FROM psf WHERE month IN ('2025-11-01', '2026-11-01') ORDER BY month""",
    }
    for name, query in checks.items():
        pd.read_sql(query, con).to_csv(CLEAN / f"{name}.csv", index=False)

    print(json.dumps(kpis, indent=2))


if __name__ == "__main__":
    main()
