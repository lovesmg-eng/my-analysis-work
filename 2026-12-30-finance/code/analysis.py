"""UK House Price Index, October 2026.

Source file: data/raw/UK-HPI-full-file-2026-10.csv
(HM Land Registry / ONS / Registers of Scotland / LPS, published 16 Dec 2026.)

Every percentage change below is calculated from the AveragePrice levels in
the file. The published 1m%Change / 12m%Change columns are used only as a
reconciliation check, never as the reported figure.
"""
import json
import sqlite3
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw" / "UK-HPI-full-file-2026-10.csv"
CLEAN = BASE / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

LATEST = pd.Timestamp("2026-10-01")
YEAR_AGO = pd.Timestamp("2025-10-01")

NATIONS = ["United Kingdom", "England", "Scotland", "Wales", "Northern Ireland"]
REGIONS = [
    "North East", "North West", "Yorkshire and The Humber", "East Midlands",
    "West Midlands", "East of England", "London", "South East", "South West",
]
# Local authority area codes: English districts/unitaries/metropolitan/London
# boroughs (E06-E09), Scottish councils (S12), Welsh unitaries (W06) and
# Northern Ireland districts (N09). E11/E13 are inner/outer London groupings
# and E92/W92 national aggregates, so they are excluded.
LA_PREFIXES = ("E06", "E07", "E08", "E09", "S12", "W06", "N09")


def pct(new, old):
    return (new / old - 1) * 100


def main():
    df = pd.read_csv(RAW, low_memory=False)
    df["Date"] = pd.to_datetime(df["Date"], dayfirst=True)
    df = df.sort_values(["RegionName", "Date"])

    def row(name, date=LATEST):
        s = df[(df.RegionName == name) & (df.Date == date)]
        assert len(s) == 1, (name, date, len(s))
        return s.iloc[0]

    def change(name, col="AveragePrice", date=LATEST, base=YEAR_AGO):
        return pct(row(name, date)[col], row(name, base)[col])

    # ---- United Kingdom headline, calculated from price levels ----
    uk = df[df.RegionName == "United Kingdom"].copy()
    uk_price = float(row("United Kingdom")["AveragePrice"])
    uk_prev_year = float(row("United Kingdom", YEAR_AGO)["AveragePrice"])
    uk_prev_month = float(row("United Kingdom", pd.Timestamp("2026-09-01"))["AveragePrice"])
    peak = uk.loc[uk.AveragePrice.idxmax()]

    kpis = {
        "period": "October 2026 (published 16 December 2026)",
        "uk_average_price": uk_price,
        "uk_change_12m_pct": round(pct(uk_price, uk_prev_year), 2),
        "uk_change_12m_gbp": uk_price - uk_prev_year,
        "uk_change_1m_pct": round(pct(uk_price, uk_prev_month), 2),
        "uk_peak_month": peak.Date.strftime("%B %Y"),
        "uk_peak_price": float(peak.AveragePrice),
        "uk_from_peak_pct": round(pct(uk_price, peak.AveragePrice), 2),
        "uk_from_peak_gbp": uk_price - float(peak.AveragePrice),
        "uk_change_5y_pct": round(change("United Kingdom", base=pd.Timestamp("2021-10-01")), 1),
    }

    # ---- Nations and English regions ----
    places = []
    for name in NATIONS[1:] + REGIONS:
        # Northern Ireland is quarterly: the October row repeats Q3 2026, so
        # compare September 2026 with September 2025 (Q3 against Q3).
        if name == "Northern Ireland":
            latest, base = pd.Timestamp("2026-09-01"), pd.Timestamp("2025-09-01")
        else:
            latest, base = LATEST, YEAR_AGO
        places.append({
            "area": name,
            "group": "Nation" if name in NATIONS else "English region",
            "price_oct_2026": float(row(name, latest)["AveragePrice"]),
            "price_oct_2025": float(row(name, base)["AveragePrice"]),
            "change_12m_pct": round(change(name, date=latest, base=base), 2),
            "change_12m_gbp": float(row(name, latest)["AveragePrice"]
                                    - row(name, base)["AveragePrice"]),
        })
    places_df = pd.DataFrame(places)
    places_df.to_csv(CLEAN / "nations_and_regions_oct2026.csv", index=False)
    kpis["regions_falling"] = places_df[(places_df.group == "English region")
                                        & (places_df.change_12m_pct < 0)]["area"].tolist()
    kpis["fastest_region"] = places_df[places_df.group == "English region"].loc[
        places_df[places_df.group == "English region"].change_12m_pct.idxmax()].to_dict()
    kpis["london"] = places_df[places_df.area == "London"].iloc[0].to_dict()

    # ---- Property types (UK) ----
    types = []
    for label, col in [("Detached", "DetachedPrice"), ("Semi-detached", "SemiDetachedPrice"),
                       ("Terraced", "TerracedPrice"), ("Flat / maisonette", "FlatPrice")]:
        types.append({
            "property_type": label,
            "price_oct_2026": float(row("United Kingdom")[col]),
            "price_oct_2025": float(row("United Kingdom", YEAR_AGO)[col]),
            "change_12m_pct": round(change("United Kingdom", col), 2),
        })
    types_df = pd.DataFrame(types)
    types_df.to_csv(CLEAN / "property_types_uk_oct2026.csv", index=False)
    kpis["property_types"] = types

    # ---- Buyer and funding splits (England; not published for the UK) ----
    splits = []
    for label, col in [("First-time buyer", "FTBPrice"), ("Former owner-occupier", "FOOPrice"),
                       ("Cash purchase", "CashPrice"), ("Mortgage purchase", "MortgagePrice")]:
        splits.append({
            "segment": label,
            "price_oct_2026": float(row("England")[col]),
            "price_oct_2025": float(row("England", YEAR_AGO)[col]),
            "change_12m_pct": round(change("England", col), 2),
        })
    pd.DataFrame(splits).to_csv(CLEAN / "buyer_and_funding_england_oct2026.csv", index=False)
    kpis["england_splits"] = splits

    # ---- Local authorities: how many areas actually fell? ----
    now = df[(df.Date == LATEST) & df.AreaCode.str.startswith(LA_PREFIXES)][
        ["RegionName", "AreaCode", "AveragePrice"]]
    before = df[(df.Date == YEAR_AGO) & df.AreaCode.str.startswith(LA_PREFIXES)][
        ["AreaCode", "AveragePrice"]].rename(columns={"AveragePrice": "price_oct_2025"})
    la = now.merge(before, on="AreaCode", how="inner")
    la["change_12m_pct"] = pct(la.AveragePrice, la.price_oct_2025)
    la = la.rename(columns={"RegionName": "local_authority", "AveragePrice": "price_oct_2026"})
    la.sort_values("change_12m_pct").to_csv(CLEAN / "local_authorities_oct2026.csv", index=False)
    kpis["local_authorities"] = {
        "count": int(len(la)),
        "falling": int((la.change_12m_pct < 0).sum()),
        "falling_share_pct": round((la.change_12m_pct < 0).mean() * 100, 1),
        "median_change_pct": round(la.change_12m_pct.median(), 2),
        "largest_fall": la.loc[la.change_12m_pct.idxmin(),
                               ["local_authority", "price_oct_2026", "change_12m_pct"]].to_dict(),
        "largest_rise": la.loc[la.change_12m_pct.idxmax(),
                               ["local_authority", "price_oct_2026", "change_12m_pct"]].to_dict(),
    }

    # ---- Local focus: West Midlands and Wyre Forest (Kidderminster) ----
    for key, name in [("west_midlands", "West Midlands"), ("wyre_forest", "Wyre Forest"),
                      ("worcestershire", "Worcestershire")]:
        kpis[key] = {
            "price_oct_2026": float(row(name)["AveragePrice"]),
            "change_12m_pct": round(change(name), 2),
            "change_12m_gbp": float(row(name)["AveragePrice"] - row(name, YEAR_AGO)["AveragePrice"]),
        }

    # ---- Monthly UK series for the chart, Jan 2023 to Oct 2026 ----
    monthly = uk[uk.Date >= "2023-01-01"][["Date", "AveragePrice", "Index"]].copy()
    monthly["change_12m_pct"] = pct(monthly.AveragePrice,
                                    monthly.AveragePrice.shift(12)).round(2)
    monthly.to_csv(CLEAN / "uk_monthly_jan2023_oct2026.csv", index=False)

    # ---- Reconciliation against the published change columns ----
    published = float(row("United Kingdom")["12m%Change"])
    kpis["reconciliation"] = {
        "published_uk_12m_pct": published,
        "calculated_uk_12m_pct": kpis["uk_change_12m_pct"],
        "difference_pp": round(kpis["uk_change_12m_pct"] - published, 3),
        "rows_in_file": int(len(df)),
        "areas_in_file": int(df.RegionName.nunique()),
        "latest_sales_volume_month": str(
            uk[uk.SalesVolume.notna()].Date.max().date()),
    }
    assert abs(kpis["reconciliation"]["difference_pp"]) < 0.05

    # ---- SQL cross-checks (see code/queries.sql) ----
    con = sqlite3.connect(":memory:")
    la.to_sql("local_authorities", con, index=False)
    places_df.to_sql("places", con, index=False)
    monthly.assign(Date=monthly.Date.dt.strftime("%Y-%m-%d")).to_sql(
        "uk_monthly", con, index=False)
    queries = (BASE / "code" / "queries.sql").read_text().split(";")
    names = ["sql_local_authority_summary", "sql_regions_ranked", "sql_uk_recent_months"]
    for name, query in zip(names, [q.strip() for q in queries if q.strip()]):
        pd.read_sql(query, con).to_csv(CLEAN / f"{name}.csv", index=False)

    (CLEAN / "kpis.json").write_text(json.dumps(kpis, indent=2, default=str))
    print(json.dumps(kpis, indent=2, default=str))


if __name__ == "__main__":
    main()
