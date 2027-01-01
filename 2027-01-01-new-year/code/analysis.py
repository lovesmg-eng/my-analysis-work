"""The January reset: what the New Year does to shop spending.

Dataset source: Office for National Statistics, Retail Sales Index
Pounds Data (average weekly sales, not seasonally adjusted), November
2026 release, published 18 December 2026.
https://www.ons.gov.uk/businessindustryandtrade/retailindustry/datasets/poundsdatatotalretailsales

Every figure on the dashboard and in the caption is calculated here
from the weekly sales levels in the downloaded workbook.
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
URL = ("https://www.ons.gov.uk/file?uri=/businessindustryandtrade/"
       "retailindustry/datasets/poundsdatatotalretailsales/current/"
       "poundsdata.xlsx")
PAGE = ("https://www.ons.gov.uk/businessindustryandtrade/retailindustry/"
        "datasets/poundsdatatotalretailsales")

SECTORS = {
    "all_ex_fuel": "All Retailing excluding automotive fuel",
    "food_stores": "Predominantly food stores",
    "non_food_stores": "Total predominantly non-food stores",
    "clothing": "Textile, clothing and footwear stores [Note 1]",
    "household_goods": "Household goods stores [Note 1]",
    "other_stores": "Other stores [Note 1]",
    "non_store": "Non-store retailing",
    "fuel": "Automotive fuel",
}
DETAIL = {
    "alcohol_tobacco_shops": "Alcoholic and Other beverages, and Tobacco",
    "chemists": ("Other Retail Sale in Specialised Stores - "
                 "Pharmaceutical, Medical, Cosmetic and Toilet Goods"),
}


def download():
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / "poundsdata.xlsx"
    if not path.exists():
        r = requests.get(URL, timeout=120,
                         headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        path.write_bytes(r.content)
    manifest = {
        "dataset": "ONS Retail Sales Index Pounds Data",
        "release": "Retail Sales Index, Great Britain, November 2026",
        "published": "18 December 2026",
        "next_release": "22 January 2027",
        "download_url": URL,
        "dataset_page": PAGE,
        "file": "poundsdata.xlsx",
        "bytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "downloaded": "1 January 2027",
        "sheets_used": ["ValNSAW", "ValNSAWD", "VolNSAW"],
    }
    (RAW / "download-manifest.json").write_text(json.dumps(manifest, indent=2))
    return path, manifest


def load(path, sheet, header=4):
    df = pd.read_excel(path, sheet_name=sheet, header=header)
    df = df.rename(columns={df.columns[0]: "weeks",
                            df.columns[1]: "period"})
    df = df[df.period.astype(str).str.match(r"^\d{4}[A-Z]{3}$")].copy()
    df["date"] = pd.to_datetime(df.period, format="%Y%b")
    return df.sort_values("date").reset_index(drop=True)


def series(df, column):
    return pd.Series(pd.to_numeric(df[column], errors="coerce").values,
                     index=df.date)


def pct(now, before):
    return (now / before - 1) * 100


def jan_drop(s, year):
    return pct(s.loc[f"{year}-01-01"], s.loc[f"{year-1}-12-01"])


def main():
    CLEAN.mkdir(parents=True, exist_ok=True)
    path, manifest = download()
    val = load(path, "ValNSAW")
    det = load(path, "ValNSAWD")
    vol = load(path, "VolNSAW", header=5)
    vol = vol.rename(columns={vol.columns[4]: SECTORS["all_ex_fuel"]})

    out = pd.DataFrame({"period": val.period, "date": val.date,
                        "weeks": val.weeks})
    for name, col in SECTORS.items():
        out[name] = pd.to_numeric(val[col], errors="coerce") / 1000  # GBP m
    for name, col in DETAIL.items():
        out[name] = pd.to_numeric(det[col], errors="coerce") / 1000
    vol_by_date = pd.Series(
        pd.to_numeric(vol[SECTORS["all_ex_fuel"]], errors="coerce").values,
        index=vol.date) / 1000
    out["volume_ex_fuel_gbp_m_2024_prices"] = out.date.map(vol_by_date)
    out.to_csv(CLEAN / "weekly_sales_by_sector.csv", index=False)

    k = {"manifest": manifest}
    drops, sector_rows = {}, []
    for name in list(SECTORS) + list(DETAIL):
        s = out.set_index("date")[name]
        hist = pd.Series({y: jan_drop(s, y) for y in range(2001, 2027)})
        drops[name] = hist
        sector_rows.append({
            "sector": name,
            "jan_2026_gbp_m_per_week": round(s.loc["2026-01-01"]),
            "dec_2025_gbp_m_per_week": round(s.loc["2025-12-01"]),
            "jan_2026_vs_dec_2025_pct": round(hist[2026], 1),
            "median_jan_drop_2015_2026_pct": round(hist.loc[2015:2026].median(), 1),
            "median_jan_drop_2001_2026_pct": round(hist.median(), 1),
            "jan_2026_yoy_pct": round(pct(s.loc["2026-01-01"],
                                          s.loc["2025-01-01"]), 1),
            "dec_2025_yoy_pct": round(pct(s.loc["2025-12-01"],
                                          s.loc["2024-12-01"]), 1),
            "feb_vs_jan_2026_pct": round(pct(s.loc["2026-02-01"],
                                             s.loc["2026-01-01"]), 1),
            "median_feb_vs_jan_2015_2026_pct": round(pd.Series(
                {y: pct(s.loc[f"{y}-02-01"], s.loc[f"{y}-01-01"])
                 for y in range(2015, 2027)}).median(), 1),
        })
    sectors = pd.DataFrame(sector_rows)
    sectors.to_csv(CLEAN / "january_drop_by_sector.csv", index=False)

    hist_all = drops["all_ex_fuel"]
    hist_all.rename("jan_vs_prev_dec_pct").to_csv(
        CLEAN / "january_drop_history.csv", index_label="january_year")

    # Month profile: each month against that year's average month,
    # median across complete years 2015 to 2025.
    s = out.set_index("date")["all_ex_fuel"]
    profile = {}
    for m in range(1, 13):
        ratios = []
        for y in range(2015, 2026):
            yr = s[s.index.year == y]
            if len(yr) == 12:
                ratios.append(yr[yr.index.month == m].iloc[0] / yr.mean())
        profile[m] = round(float(pd.Series(ratios).median()), 3)
    pd.DataFrame({"month": list(profile),
                  "median_ratio_to_average_month": list(profile.values())}
                 ).to_csv(CLEAN / "month_profile.csv", index=False)

    vol_s = out.set_index("date")["volume_ex_fuel_gbp_m_2024_prices"]
    drop_gbp = s.loc["2025-12-01"] - s.loc["2026-01-01"]
    contrib = {}
    for name in ["food_stores", "non_food_stores", "non_store"]:
        x = out.set_index("date")[name]
        contrib[name] = round((x.loc["2025-12-01"] - x.loc["2026-01-01"])
                              / drop_gbp * 100, 1)

    k.update({
        "jan_2026_weekly_gbp_m": round(s.loc["2026-01-01"]),
        "dec_2025_weekly_gbp_m": round(s.loc["2025-12-01"]),
        "weekly_drop_gbp_m": round(drop_gbp),
        "jan_2026_drop_pct": round(hist_all[2026], 1),
        "median_jan_drop_2015_2026_pct": round(hist_all.loc[2015:2026].median(), 1),
        "median_jan_drop_2001_2026_pct": round(hist_all.median(), 1),
        "smallest_drop_since_2001": bool(hist_all[2026] == hist_all.max()),
        "previous_smallest": {"year": int(hist_all.drop(2026).idxmax()),
                              "pct": round(hist_all.drop(2026).max(), 1)},
        "jan_2026_yoy_value_pct": round(pct(s.loc["2026-01-01"],
                                            s.loc["2025-01-01"]), 1),
        "dec_2025_yoy_value_pct": round(pct(s.loc["2025-12-01"],
                                            s.loc["2024-12-01"]), 1),
        "jan_2026_yoy_volume_pct": round(pct(vol_s.loc["2026-01-01"],
                                             vol_s.loc["2025-01-01"]), 1),
        "jan_2026_volume_drop_pct": round(jan_drop(vol_s, 2026), 1),
        "month_profile_ratio": profile,
        "drop_contribution_pct": contrib,
        "sectors": sector_rows,
    })
    (CLEAN / "kpis.json").write_text(json.dumps(k, indent=2))

    # SQL cross-check of the headline drop and sector table.
    con = sqlite3.connect(":memory:")
    out.assign(date=out.date.dt.strftime("%Y-%m-%d")).to_sql(
        "weekly", con, index=False)
    check = pd.read_sql(
        "SELECT (SELECT all_ex_fuel FROM weekly WHERE date='2026-01-01')"
        " AS jan26, (SELECT all_ex_fuel FROM weekly WHERE date='2025-12-01')"
        " AS dec25", con)
    check["drop_pct"] = pct(check.jan26, check.dec25)
    check.to_csv(CLEAN / "sql_check_headline.csv", index=False)
    assert abs(check.drop_pct.iloc[0] - hist_all[2026]) < 0.05
    print(json.dumps({x: k[x] for x in k if x not in ("sectors", "manifest")},
                     indent=2))
    print(sectors.to_string(index=False))


if __name__ == "__main__":
    main()
