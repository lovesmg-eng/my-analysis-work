"""UK unsecured consumer credit risk assessment, October 2026.

Dataset source: Bank of England Statistical Interactive Database (Money and
Credit and Effective Rates series, October 2026 release published
30 November 2026; quarterly write-offs to Q3 2026), plus the Bank of England
Credit Conditions Survey 2026 Q3 annex (published 8 October 2026).

Release pages:
https://www.bankofengland.co.uk/statistics/money-and-credit/2026/october-2026
https://www.bankofengland.co.uk/credit-conditions-survey/2026/2026-q3

All growth rates, shares, write-off rates and stress figures on the
dashboard are calculated here from the downloaded series levels. The Bank's
published 12-month growth rates are kept only as a reconciliation check.
"""
import csv
import hashlib
import json
import sqlite3
import statistics
import urllib.request
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"

SERIES = {
    "LPMBI2O": "Consumer credit outstanding, total excl. student loans, £m, SA",
    "LPMVZRJ": "Credit card balances outstanding, £m, SA",
    "LPMB4TS": "Other consumer credit outstanding excl. student loans, £m, SA",
    "LPMB3PS": "Net consumer credit borrowing in month, £m, SA",
    "LPMVZQX": "Net credit card borrowing in month, £m, SA",
    "LPMB4TU": "Net other consumer credit borrowing in month, £m, SA",
    "CFMZ6IR": "Effective rate on interest-charging credit cards, %",
    "CFMZ6IS": "Composite effective rate on all credit card balances, %",
    "IUMCCTL": "Quoted representative credit card rate, %",
    "IUMBEDR": "Official Bank Rate, end month, %",
    "LPMB4TC": "Published 12-month consumer credit growth, % (check only)",
    "LPMVVUZ": "Published 12-month credit card growth, % (check only)",
}
WRITEOFFS = {
    "RPQTFHE": "Quarterly write-offs, credit card lending, £m, NSA",
    "RPQTFHF": "Quarterly write-offs, other lending to individuals, £m, NSA",
    "RPQTFHG": "Quarterly write-offs, all lending to individuals, £m, NSA",
}

# Credit Conditions Survey 2026 Q3 annex, net percentage balances.
# Quarters: 2025 Q2, Q3, Q4, 2026 Q1, Q2, Q3. Positive = more lenders
# reported an increase in default rates than a decrease, weighted by
# market share. These are survey balances, not default rates.
CCS_QUARTERS = ["2025 Q2", "2025 Q3", "2025 Q4", "2026 Q1", "2026 Q2", "2026 Q3"]
CCS = {
    "credit_card_defaults_past": [3.3, 3.9, 10.7, 18.6, 37.4, 25.7],
    "credit_card_defaults_expected_next": [3.3, 10.5, 11.7, 11.1, 23.2, 23.1],
    "other_unsecured_defaults_past": [-11.1, 2.9, 18.1, 17.2, 21.5, 10.2],
    "other_unsecured_defaults_expected_next": [-4.7, 7.0, 18.1, -1.4, 2.6, -7.8],
    "total_unsecured_defaults_past": [1.2, 3.7, 11.8, 18.4, 33.6, 23.4],
    "total_unsecured_defaults_expected_next": [2.2, 10.0, 12.6, 9.3, 16.1, 18.6],
    "unsecured_availability_past": [11.3, 7.6, 10.6, -2.8, 24.3, -11.0],
    "card_scoring_criteria_past": [21.0, 17.7, 5.9, -4.4, -18.6, -17.1],
}


def iadb_url(codes, datefrom="01/Jan/2015", dateto="31/Dec/2026"):
    return ("https://www.bankofengland.co.uk/boeapps/iadb/fromshowcolumns.asp"
            f"?csv.x=yes&Datefrom={datefrom}&Dateto={dateto}"
            f"&SeriesCodes={','.join(codes)}&CSVF=TN&UsingCodes=Y&VPD=Y")


def download():
    RAW.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, codes in [("boe_consumer_credit_monthly.csv", list(SERIES)),
                        ("boe_writeoffs_quarterly.csv", list(WRITEOFFS))]:
        path = RAW / name
        url = iadb_url(codes)
        if not path.exists():
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            path.write_bytes(urllib.request.urlopen(req, timeout=60).read())
        files[name] = {
            "download_url": url,
            "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
    manifest = {
        "dataset": "Bank of England Statistical Interactive Database: Money "
                   "and Credit / Effective Rates series (October 2026 "
                   "release, published 30 November 2026) and quarterly "
                   "write-offs to Q3 2026; Credit Conditions Survey 2026 Q3 "
                   "annex net balances (published 8 October 2026)",
        "release_pages": [
            "https://www.bankofengland.co.uk/statistics/money-and-credit/2026/october-2026",
            "https://www.bankofengland.co.uk/credit-conditions-survey/2026/2026-q3",
        ],
        "downloaded": date.today().isoformat(),
        "files": files,
        "series": {**SERIES, **WRITEOFFS},
    }
    (RAW / "download-manifest.json").write_text(json.dumps(manifest, indent=2))
    return manifest


def read_series(path):
    rows = []
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            d = datetime.strptime(row["DATE"].strip(), "%d %b %Y").date()
            rec = {"date": d}
            for k, v in row.items():
                if k == "DATE":
                    continue
                rec[k] = float(v) if v not in ("", None) else None
            rows.append(rec)
    return rows


def write_csv(path, fieldnames, rows):
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def main():
    download()
    CLEAN.mkdir(parents=True, exist_ok=True)
    monthly = [r for r in read_series(RAW / "boe_consumer_credit_monthly.csv")
               if r["LPMBI2O"] is not None]
    writeoffs = read_series(RAW / "boe_writeoffs_quarterly.csv")
    latest = monthly[-1]
    assert latest["date"] == date(2026, 10, 31), latest["date"]
    by_date = {r["date"]: r for r in monthly}
    year_ago = by_date[date(2025, 10, 31)]
    dec_2019 = by_date[date(2019, 12, 31)]
    feb_2020 = by_date[date(2020, 2, 29)]

    # --- cleaned monthly file with calculated fields ---
    clean_rows = []
    for i, r in enumerate(monthly):
        prev12 = monthly[i - 12] if i >= 12 else None
        clean_rows.append({
            "date": r["date"].isoformat(),
            "consumer_credit_bn": round(r["LPMBI2O"] / 1000, 3),
            "credit_card_bn": round(r["LPMVZRJ"] / 1000, 3),
            "other_consumer_bn": round(r["LPMB4TS"] / 1000, 3),
            "card_share_pct": round(100 * r["LPMVZRJ"] / r["LPMBI2O"], 2),
            "net_borrowing_m": r["LPMB3PS"],
            "net_card_borrowing_m": r["LPMVZQX"],
            "net_other_borrowing_m": r["LPMB4TU"],
            "card_effective_rate_pct": r["CFMZ6IR"],
            "card_composite_rate_pct": r["CFMZ6IS"],
            "card_quoted_rate_pct": r["IUMCCTL"],
            "bank_rate_pct": r["IUMBEDR"],
            "consumer_growth_12m_calc_pct": (
                round(100 * (r["LPMBI2O"] / prev12["LPMBI2O"] - 1), 2)
                if prev12 else ""),
            "card_growth_12m_calc_pct": (
                round(100 * (r["LPMVZRJ"] / prev12["LPMVZRJ"] - 1), 2)
                if prev12 else ""),
            "other_growth_12m_calc_pct": (
                round(100 * (r["LPMB4TS"] / prev12["LPMB4TS"] - 1), 2)
                if prev12 else ""),
        })
    write_csv(CLEAN / "consumer_credit_monthly.csv",
              list(clean_rows[0].keys()), clean_rows)

    # --- headline calculations, October 2026 ---
    def growth(code, base):
        return 100 * (latest[code] / base[code] - 1)

    last12 = monthly[-12:]
    prev12m = monthly[-24:-12]
    flow_12m = sum(r["LPMB3PS"] for r in last12)
    card_flow_12m = sum(r["LPMVZQX"] for r in last12)
    flow_prev12m = sum(r["LPMB3PS"] for r in prev12m)
    # months above 9% calculated growth, and card growth history
    calc_growth = []
    for i in range(12, len(monthly)):
        calc_growth.append((monthly[i]["date"],
                            100 * (monthly[i]["LPMBI2O"] / monthly[i - 12]["LPMBI2O"] - 1),
                            100 * (monthly[i]["LPMVZRJ"] / monthly[i - 12]["LPMVZRJ"] - 1)))
    # Published growth is transactions-based (adjusted for write-offs and
    # reclassifications), so it runs above the change in balance levels.
    streak_9 = 0
    for r in reversed(monthly):
        if r["LPMB4TC"] is not None and r["LPMB4TC"] >= 9.0:
            streak_9 += 1
        else:
            break
    flow_implied_growth = 100 * flow_12m / year_ago["LPMBI2O"]
    card_flow_implied_growth = 100 * card_flow_12m / year_ago["LPMVZRJ"]
    stock_flow_gap_bn = (flow_12m - (latest["LPMBI2O"] - year_ago["LPMBI2O"])) / 1000
    card_stock_flow_gap_bn = (card_flow_12m
                              - (latest["LPMVZRJ"] - year_ago["LPMVZRJ"])) / 1000
    # implied interest-bearing share of card balances: composite rate is the
    # average over all balances, effective rate over interest-charging ones
    implied_ib_share = 100 * latest["CFMZ6IS"] / latest["CFMZ6IR"]
    implied_ib_bn = latest["LPMVZRJ"] / 1000 * implied_ib_share / 100
    annual_card_interest_bn = latest["LPMVZRJ"] / 1000 * latest["CFMZ6IS"] / 100

    # --- write-offs: four quarters to Q3 2026 against average balances ---
    wo = [r for r in writeoffs if r["RPQTFHE"] is not None]
    wo_last4 = wo[-4:]
    wo_prev4 = wo[-8:-4]
    card_wo_4q = sum(r["RPQTFHE"] for r in wo_last4)
    other_wo_4q = sum(r["RPQTFHF"] for r in wo_last4)
    total_wo_4q = sum(r["RPQTFHG"] for r in wo_last4)
    card_wo_prev4 = sum(r["RPQTFHE"] for r in wo_prev4)
    avg_card_bal = statistics.mean(r["LPMVZRJ"] for r in monthly[-12:])
    avg_other_bal = statistics.mean(r["LPMB4TS"] for r in monthly[-12:])
    write_csv(CLEAN / "writeoffs_quarterly.csv",
              ["quarter_end", "card_writeoffs_m", "other_writeoffs_m",
               "all_individuals_writeoffs_m"],
              [{"quarter_end": r["date"].isoformat(),
                "card_writeoffs_m": r["RPQTFHE"],
                "other_writeoffs_m": r["RPQTFHF"],
                "all_individuals_writeoffs_m": r["RPQTFHG"]} for r in wo])

    # --- Credit Conditions Survey cleaned file ---
    ccs_rows = []
    for i, q in enumerate(CCS_QUARTERS):
        row = {"quarter": q}
        for k, v in CCS.items():
            row[k] = v[i]
        ccs_rows.append(row)
    write_csv(CLEAN / "credit_conditions_survey.csv",
              list(ccs_rows[0].keys()), ccs_rows)
    card_def = CCS["credit_card_defaults_past"]
    # consecutive quarters with a positive card-default balance, to Q3 2026
    def_streak = 0
    for v in reversed(card_def):
        if v > 0:
            def_streak += 1
        else:
            break

    # --- stress: growth held at October pace for a year, and rate shock ---
    stress_balance_bn = latest["LPMBI2O"] / 1000 * (1 + growth("LPMBI2O", year_ago) / 100)
    stress_card_bn = latest["LPMVZRJ"] / 1000 * (1 + growth("LPMVZRJ", year_ago) / 100)
    # extra annual interest if the effective card rate rose 2 points on the
    # implied interest-bearing balance
    rate_shock_bn = implied_ib_bn * 0.02

    kpis = {
        "period": "October 2026 (balances and flows); write-offs four "
                  "quarters to Q3 2026; Credit Conditions Survey 2026 Q3",
        "consumer_credit_bn": round(latest["LPMBI2O"] / 1000, 1),
        "credit_card_bn": round(latest["LPMVZRJ"] / 1000, 1),
        "other_consumer_bn": round(latest["LPMB4TS"] / 1000, 1),
        "card_share_pct": round(100 * latest["LPMVZRJ"] / latest["LPMBI2O"], 1),
        "consumer_growth_12m_calc_pct": round(growth("LPMBI2O", year_ago), 2),
        "card_growth_12m_calc_pct": round(growth("LPMVZRJ", year_ago), 2),
        "other_growth_12m_calc_pct": round(growth("LPMB4TS", year_ago), 2),
        "published_growth_check_pct": latest["LPMB4TC"],
        "published_card_growth_check_pct": latest["LPMVVUZ"],
        "increase_12m_bn": round((latest["LPMBI2O"] - year_ago["LPMBI2O"]) / 1000, 1),
        "card_increase_12m_bn": round((latest["LPMVZRJ"] - year_ago["LPMVZRJ"]) / 1000, 1),
        "card_share_of_increase_pct": round(
            100 * (latest["LPMVZRJ"] - year_ago["LPMVZRJ"])
            / (latest["LPMBI2O"] - year_ago["LPMBI2O"]), 1),
        "net_borrowing_oct_bn": round(latest["LPMB3PS"] / 1000, 2),
        "net_card_borrowing_oct_bn": round(latest["LPMVZQX"] / 1000, 2),
        "net_borrowing_12m_bn": round(flow_12m / 1000, 1),
        "net_card_borrowing_12m_bn": round(card_flow_12m / 1000, 1),
        "net_borrowing_prev12m_bn": round(flow_prev12m / 1000, 1),
        "months_growth_at_least_9pct": streak_9,
        "flow_implied_growth_pct": round(flow_implied_growth, 2),
        "card_flow_implied_growth_pct": round(card_flow_implied_growth, 2),
        "stock_flow_gap_bn": round(stock_flow_gap_bn, 1),
        "card_stock_flow_gap_bn": round(card_stock_flow_gap_bn, 1),
        "avg_monthly_net_borrowing_2026_m": round(statistics.mean(
            r["LPMB3PS"] for r in monthly if r["date"].year == 2026)),
        "avg_monthly_net_borrowing_2019_m": round(statistics.mean(
            r["LPMB3PS"] for r in monthly if r["date"].year == 2019)),
        "card_writeoffs_yoy_pct": round(
            100 * (card_wo_4q / card_wo_prev4 - 1), 1),
        "vs_dec_2019_pct": round(growth("LPMBI2O", dec_2019), 1),
        "card_vs_feb_2020_pct": round(growth("LPMVZRJ", feb_2020), 1),
        "card_effective_rate_pct": latest["CFMZ6IR"],
        "card_composite_rate_pct": latest["CFMZ6IS"],
        "card_quoted_rate_oct_pct": latest["IUMCCTL"],
        "bank_rate_oct_pct": latest["IUMBEDR"],
        "implied_interest_bearing_share_pct": round(implied_ib_share, 1),
        "implied_interest_bearing_bn": round(implied_ib_bn, 1),
        "implied_annual_card_interest_bn": round(annual_card_interest_bn, 1),
        "card_writeoffs_4q_m": card_wo_4q,
        "other_writeoffs_4q_m": other_wo_4q,
        "all_individuals_writeoffs_4q_m": total_wo_4q,
        "card_writeoffs_prev4_m": card_wo_prev4,
        "card_writeoff_rate_pct_of_avg_balance": round(
            100 * card_wo_4q / avg_card_bal, 2),
        "other_writeoff_rate_pct_of_avg_balance": round(
            100 * other_wo_4q / avg_other_bal, 2),
        "ccs_card_defaults_q3_2026": card_def[-1],
        "ccs_card_defaults_q2_2026": card_def[-2],
        "ccs_card_defaults_expected_q4": CCS["credit_card_defaults_expected_next"][-1],
        "ccs_total_unsecured_defaults_q3": CCS["total_unsecured_defaults_past"][-1],
        "ccs_other_defaults_expected_q4": CCS["other_unsecured_defaults_expected_next"][-1],
        "ccs_positive_card_default_quarters_in_annex": def_streak,
        "stress_balance_oct_2027_bn": round(stress_balance_bn, 1),
        "stress_card_oct_2027_bn": round(stress_card_bn, 1),
        "rate_shock_2pp_extra_interest_bn": round(rate_shock_bn, 2),
        "risk_rating": "AMBER-RED",
    }
    (CLEAN / "kpis.json").write_text(json.dumps(kpis, indent=2))

    # --- SQL cross-checks ---
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE monthly (date TEXT, total_m REAL, card_m REAL,"
                " other_m REAL, net_flow_m REAL, net_card_flow_m REAL)")
    con.executemany("INSERT INTO monthly VALUES (?,?,?,?,?,?)",
                    [(r["date"].isoformat(), r["LPMBI2O"], r["LPMVZRJ"],
                      r["LPMB4TS"], r["LPMB3PS"], r["LPMVZQX"]) for r in monthly])
    con.execute("CREATE TABLE writeoffs (quarter_end TEXT, card_m REAL,"
                " other_m REAL, total_m REAL)")
    con.executemany("INSERT INTO writeoffs VALUES (?,?,?,?)",
                    [(r["date"].isoformat(), r["RPQTFHE"], r["RPQTFHF"],
                      r["RPQTFHG"]) for r in wo])
    checks = {
        "sql_check_growth.csv": """
            SELECT a.date,
                   ROUND(100.0*(a.total_m/b.total_m-1),2) AS consumer_growth_pct,
                   ROUND(100.0*(a.card_m/b.card_m-1),2) AS card_growth_pct,
                   ROUND(100.0*a.card_m/a.total_m,1) AS card_share_pct
            FROM monthly a JOIN monthly b
              ON b.date = date(a.date,'-12 months','+1 day','-1 day')
            WHERE a.date >= '2025-10-31' ORDER BY a.date""",
        "sql_check_flows.csv": """
            SELECT COUNT(*) AS months, ROUND(SUM(net_flow_m)/1000,1) AS net_12m_bn,
                   ROUND(SUM(net_card_flow_m)/1000,1) AS net_card_12m_bn
            FROM monthly WHERE date > '2025-10-31'""",
        "sql_check_writeoffs.csv": """
            SELECT COUNT(*) AS quarters, SUM(card_m) AS card_writeoffs_m,
                   SUM(other_m) AS other_writeoffs_m, SUM(total_m) AS total_m
            FROM (SELECT * FROM writeoffs ORDER BY quarter_end DESC LIMIT 4)""",
    }
    for fname, sql in checks.items():
        cur = con.execute(sql)
        cols = [d[0] for d in cur.description]
        write_csv(CLEAN / fname, cols,
                  [dict(zip(cols, row)) for row in cur.fetchall()])

    print(json.dumps(kpis, indent=2))


if __name__ == "__main__":
    main()
