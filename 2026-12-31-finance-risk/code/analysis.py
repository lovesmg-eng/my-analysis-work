"""Household debt risk assessment: UK, Quarter 3 2026.

Dataset source: Office for National Statistics, UK Economic Accounts time
series (UKEA), released 22 December 2026.
https://www.ons.gov.uk/economy/grossdomesticproductgdp/datasets/unitedkingdomeconomicaccounts

Every figure on the dashboard and in the caption is calculated here from the
series levels in the downloaded workbook. The published debt-to-income ratio
(CVZI) is reconciled against debt divided by four-quarter disposable income
calculated from NIWK and HABN.
"""
import hashlib
import json
import sqlite3
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
URL = ("https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/"
       "datasets/unitedkingdomeconomicaccounts/current/ukea.xlsx")
PAGE = ("https://www.ons.gov.uk/economy/grossdomesticproductgdp/datasets/"
        "unitedkingdomeconomicaccounts")

SERIES = {
    "debt_income_ratio_published": "CVZI",  # %, NSA, reconciliation
    "loans_liability_gbp_m": "NIWK",        # household loans, stock, NSA
    "disposable_income_gbp_m": "HABN",      # gross, quarterly flow, NSA
    "interest_paid_gbp_m": "HACY",          # interest uses, quarterly, NSA
    "interest_received_gbp_m": "HAXV",      # interest resources, NSA
    "saving_ratio_pct": "DGD8",             # %, SA
    "saving_non_pension_pp": "JS8S",        # percentage points, SA
    "saving_pension_pp": "JS97",            # percentage points, SA
    "deposits_gbp_m": "NIRV",               # currency and deposits, stock
    "total_financial_assets_gbp_m": "NITF", # stock, NSA
    "net_lending_pct_gdp": "CT8P",          # %, SA
}


def download():
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / "ukea.xlsx"
    if not path.exists():
        r = requests.get(URL, timeout=180, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        path.write_bytes(r.content)
    manifest = {
        "dataset": "ONS UK Economic Accounts time series (UKEA)",
        "release_date": "22 December 2026",
        "next_release": "25 March 2027",
        "download_url": URL,
        "dataset_page": PAGE,
        "file": path.name,
        "bytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "series": SERIES,
    }
    (RAW / "download-manifest.json").write_text(json.dumps(manifest, indent=2))
    return path


def load(path):
    df = pd.read_excel(path, header=None)
    titles, cdids = df.iloc[0], df.iloc[1]
    index = {c: i for i, c in enumerate(cdids)}
    quarterly = df[df[0].astype(str).str.match(r"\d{4} Q[1-4]")].copy()
    out = pd.DataFrame({"quarter": quarterly[0].astype(str).values})
    for name, cdid in SERIES.items():
        out[name] = pd.to_numeric(quarterly[index[cdid]].values, errors="coerce")
        print(cdid, titles[index[cdid]])
    out["year"] = out["quarter"].str[:4].astype(int)
    out["q"] = out["quarter"].str[-1].astype(int)
    return out.sort_values(["year", "q"]).reset_index(drop=True)


def main():
    CLEAN.mkdir(parents=True, exist_ok=True)
    d = load(download())
    # Four-quarter sums turn quarterly flows into annual income and interest.
    for col in ["disposable_income_gbp_m", "interest_paid_gbp_m",
                "interest_received_gbp_m"]:
        d[col.replace("_gbp_m", "_4q_gbp_m")] = d[col].rolling(4).sum()
    d["debt_income_calculated_pct"] = (
        d["loans_liability_gbp_m"] / d["disposable_income_4q_gbp_m"] * 100)
    d["interest_burden_pct_income"] = (
        d["interest_paid_4q_gbp_m"] / d["disposable_income_4q_gbp_m"] * 100)
    d["net_interest_4q_gbp_m"] = (d["interest_received_4q_gbp_m"]
                                  - d["interest_paid_4q_gbp_m"])
    d["deposits_cover_of_debt_pct"] = (d["deposits_gbp_m"]
                                       / d["loans_liability_gbp_m"] * 100)
    d["debt_yoy_pct"] = d["loans_liability_gbp_m"].pct_change(4) * 100
    d["income_4q_yoy_pct"] = d["disposable_income_4q_gbp_m"].pct_change(4) * 100
    d.to_csv(CLEAN / "household_quarterly_series.csv", index=False)

    latest = d.iloc[-1]
    year_ago = d.iloc[-5]
    trough = d.loc[d["quarter"] >= "2022 Q1"].nsmallest(
        1, "debt_income_calculated_pct").iloc[0]
    peak = d.loc[d["debt_income_calculated_pct"].idxmax()]
    # Stress test: a 1 percentage point rise in the average rate paid on the
    # whole loan stock, before any repayment or income response.
    stress_1pp_bn = latest["loans_liability_gbp_m"] * 0.01 / 1000
    kpis = {
        "latest_quarter": latest["quarter"],
        "debt_bn": latest["loans_liability_gbp_m"] / 1000,
        "debt_yoy_bn": (latest["loans_liability_gbp_m"]
                        - year_ago["loans_liability_gbp_m"]) / 1000,
        "debt_yoy_pct": latest["debt_yoy_pct"],
        "income_4q_bn": latest["disposable_income_4q_gbp_m"] / 1000,
        "income_4q_yoy_pct": latest["income_4q_yoy_pct"],
        "debt_income_pct": latest["debt_income_calculated_pct"],
        "debt_income_published_pct": latest["debt_income_ratio_published"],
        "debt_income_year_ago_pct": year_ago["debt_income_calculated_pct"],
        "trough_quarter": trough["quarter"],
        "trough_pct": trough["debt_income_calculated_pct"],
        "peak_quarter": peak["quarter"],
        "peak_pct": peak["debt_income_calculated_pct"],
        "interest_paid_4q_bn": latest["interest_paid_4q_gbp_m"] / 1000,
        "interest_burden_pct_income": latest["interest_burden_pct_income"],
        "interest_burden_year_ago_pct": year_ago["interest_burden_pct_income"],
        "implied_average_rate_pct": (latest["interest_paid_4q_gbp_m"]
                                     / latest["loans_liability_gbp_m"] * 100),
        "net_interest_4q_bn": latest["net_interest_4q_gbp_m"] / 1000,
        "saving_ratio_pct": latest["saving_ratio_pct"],
        "saving_ratio_year_ago_pct": year_ago["saving_ratio_pct"],
        "saving_non_pension_pp": latest["saving_non_pension_pp"],
        "saving_pension_pp": latest["saving_pension_pp"],
        "deposits_bn": latest["deposits_gbp_m"] / 1000,
        "deposits_cover_pct": latest["deposits_cover_of_debt_pct"],
        "net_lending_pct_gdp": latest["net_lending_pct_gdp"],
        "stress_1pp_bn_per_year": stress_1pp_bn,
        "stress_1pp_pct_income": stress_1pp_bn * 1000
        / latest["disposable_income_4q_gbp_m"] * 100,
        "stress_1pp_share_of_saving_pp": None,
    }
    # Express the stress cost against the saving ratio: extra interest as a
    # share of income is the percentage-point hit if spending did not adjust.
    kpis["stress_1pp_share_of_saving_pp"] = kpis["stress_1pp_pct_income"]
    (CLEAN / "kpis.json").write_text(json.dumps(kpis, indent=2, default=float))
    print(json.dumps(kpis, indent=2, default=float))

    # SQL cross-checks on the cleaned series.
    con = sqlite3.connect(":memory:")
    d.to_sql("household", con, index=False)
    checks = {
        "sql_latest": """
            SELECT quarter, ROUND(loans_liability_gbp_m/1000.0,1) AS debt_bn,
                   ROUND(debt_income_calculated_pct,2) AS debt_income_pct,
                   ROUND(debt_income_ratio_published,1) AS published_pct,
                   ROUND(interest_burden_pct_income,2) AS interest_burden_pct
            FROM household ORDER BY year DESC, q DESC LIMIT 5""",
        "sql_ratio_history": """
            SELECT substr(quarter,1,4) AS year,
                   ROUND(AVG(debt_income_calculated_pct),1) AS avg_ratio_pct,
                   ROUND(MAX(debt_income_calculated_pct),1) AS max_ratio_pct
            FROM household WHERE year BETWEEN 2005 AND 2026
            GROUP BY year ORDER BY year""",
        "sql_stress": """
            SELECT quarter,
                   ROUND(loans_liability_gbp_m*0.01/1000.0,1) AS extra_interest_bn
            FROM household ORDER BY year DESC, q DESC LIMIT 1""",
    }
    for name, sql in checks.items():
        pd.read_sql(sql, con).to_csv(CLEAN / f"{name}.csv", index=False)
        print(name, "written")


if __name__ == "__main__":
    main()
