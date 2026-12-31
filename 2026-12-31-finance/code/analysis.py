"""Retail sales, Great Britain: November 2026.

Dataset source: Office for National Statistics, Retail Sales Index time
series (DRSI), released 18 December 2026.
https://www.ons.gov.uk/businessindustryandtrade/retailindustry/datasets/retailsalesindexreferencetables/current

Every figure on the dashboard and in the caption is calculated here from
the index levels in the downloaded file. Published percentage-change
series in the same file are used only as a reconciliation check.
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
       "retailindustry/datasets/retailsales/current/drsi.xlsx")
PAGE = ("https://www.ons.gov.uk/businessindustryandtrade/retailindustry/"
        "datasets/retailsalesindexreferencetables/current")

# Series used, by CDID. Volume and value are seasonally adjusted index
# levels (2024 = 100) unless the label says otherwise.
SERIES = {
    "vol_all": "J5EK",        # volume, all retailing incl. fuel
    "vol_ex_fuel": "J467",    # volume, all retailing excl. fuel
    "val_all": "J5C4",        # value, all retailing incl. fuel
    "val_ex_fuel": "J468",    # value, all retailing excl. fuel
    "defl_all": "N3DK",       # implied deflator, incl. fuel
    "defl_ex_fuel": "N3DL",   # implied deflator, excl. fuel
    "vol_food": "EAPT",
    "vol_nonfood": "EAPV",
    "vol_department": "EAPU",   # non-specialised stores
    "vol_clothing": "EAPX",     # textiles, clothing and footwear
    "vol_household": "EAPY",
    "vol_other_nonfood": "EAPW",
    "vol_nonstore": "J5DZ",
    "vol_fuel": "JO5A",
    "defl_food": "N3DM",
    "defl_nonfood": "N3DN",
    "defl_nonstore": "N3DS",
    "defl_fuel": "N3DT",
    "vol_nsa_all": "J5DD",      # volume, not seasonally adjusted
    "online_share_sa": "MS6Y",  # % of retail sales excl. fuel, SA
    "online_weekly_sa": "MZX6", # average weekly online sales, GBP m, SA
    "weekly_value_nsa": "JE4W", # average weekly value, all retailing, GBP m
    "online_share_food": "MS72",
    "online_share_nonfood": "MS73",
    "online_share_clothing": "MS76",
    "online_share_household": "MS77",
    "online_share_other": "MS74",
    "online_share_nonstore": "MS75",
}
# Published change series, reconciliation only.
CHECK = {
    "vol_all_mom_published": "J5EC",
    "vol_all_yoy_published": "J5EB",
    "vol_all_3m_published": "J5EG",
}


def download():
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / "drsi.xlsx"
    if not path.exists():
        r = requests.get(URL, timeout=120, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        path.write_bytes(r.content)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest = {
        "dataset": "ONS Retail Sales Index time series (DRSI)",
        "release_date": "18 December 2026",
        "next_release": "22 January 2027",
        "download_url": URL,
        "dataset_page": PAGE,
        "file": "drsi.xlsx",
        "bytes": path.stat().st_size,
        "sha256": digest,
        "downloaded": "31 December 2026",
    }
    (RAW / "download-manifest.json").write_text(json.dumps(manifest, indent=2))
    return path, manifest


def load(path):
    df = pd.read_excel(path, header=None)
    titles = {str(df.iloc[1, i]): str(df.iloc[0, i]) for i in range(1, df.shape[1])}
    col = {str(df.iloc[1, i]): i for i in range(1, df.shape[1])}
    labels = df.iloc[:, 0].astype(str)
    monthly = labels.str.match(r"^\d{4} (JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)$")
    out = pd.DataFrame({"period": labels[monthly].values})
    out["date"] = pd.to_datetime(out["period"], format="%Y %b")
    for name, cdid in {**SERIES, **CHECK}.items():
        out[name] = pd.to_numeric(df.iloc[monthly.values, col[cdid]].values,
                                  errors="coerce")
    out = out.sort_values("date").reset_index(drop=True)
    return out, titles, df.shape


def pct(now, before):
    return (now / before - 1) * 100


def main():
    CLEAN.mkdir(parents=True, exist_ok=True)
    path, manifest = download()
    data, titles, shape = load(path)
    data.to_csv(CLEAN / "retail_monthly_series.csv", index=False)

    nov26 = data[data.date == "2026-11-01"].iloc[0]
    oct26 = data[data.date == "2026-10-01"].iloc[0]
    nov25 = data[data.date == "2025-11-01"].iloc[0]
    nov19 = data[data.date == "2019-11-01"].iloc[0]

    def window(end, n=3):
        d = data[data.date <= end].tail(n)
        return d

    sep_nov = window("2026-11-01")
    jun_aug = window("2026-08-01")
    sep_nov25 = window("2025-11-01")

    kpis = {"manifest": manifest, "raw_shape_rows_cols": list(shape),
            "series_titles": {k: titles[v] for k, v in SERIES.items()}}
    for name in SERIES:
        kpis[name] = {
            "nov_2026": float(nov26[name]),
            "mom_pct": pct(nov26[name], oct26[name]),
            "yoy_pct": pct(nov26[name], nov25[name]),
            "vs_nov_2019_pct": pct(nov26[name], nov19[name]),
            "three_month_pct": pct(sep_nov[name].mean(), jun_aug[name].mean()),
            "three_month_yoy_pct": pct(sep_nov[name].mean(), sep_nov25[name].mean()),
        }
    # Price / volume split of the year-on-year value change, excl. fuel:
    # value growth = volume growth + price growth + interaction.
    v, q = kpis["val_ex_fuel"]["yoy_pct"], kpis["vol_ex_fuel"]["yoy_pct"]
    kpis["split_ex_fuel_yoy"] = {
        "value_pct": v, "volume_pct": q,
        "implied_price_pct": kpis["defl_ex_fuel"]["yoy_pct"],
        "check_product_pct": ((1 + q / 100) * (1 + kpis["defl_ex_fuel"]["yoy_pct"] / 100) - 1) * 100,
    }
    # 2026 year to date (Jan-Nov) against the same months of 2025.
    ytd26 = data[(data.date >= "2026-01-01") & (data.date <= "2026-11-01")]
    ytd25 = data[(data.date >= "2025-01-01") & (data.date <= "2025-11-01")]
    kpis["ytd"] = {name: {"avg_2026": float(ytd26[name].mean()),
                          "avg_2025": float(ytd25[name].mean()),
                          "pct": pct(ytd26[name].mean(), ytd25[name].mean())}
                   for name in ["vol_all", "vol_ex_fuel", "val_ex_fuel",
                                "vol_food", "vol_nonfood", "vol_nonstore",
                                "vol_fuel", "online_share_sa"]}
    # Online share points change, and Black Friday month in NSA terms.
    kpis["online_share_pp"] = {
        "mom": float(nov26.online_share_sa - oct26.online_share_sa),
        "yoy": float(nov26.online_share_sa - nov25.online_share_sa),
        "vs_2019": float(nov26.online_share_sa - nov19.online_share_sa),
    }
    # Reconciliation against the published change series in the file.
    kpis["reconciliation"] = {
        "mom_calculated": kpis["vol_all"]["mom_pct"],
        "mom_published": float(nov26.vol_all_mom_published),
        "yoy_calculated": kpis["vol_all"]["yoy_pct"],
        "yoy_published": float(nov26.vol_all_yoy_published),
        "three_month_calculated": kpis["vol_all"]["three_month_pct"],
        "three_month_published": float(nov26.vol_all_3m_published),
    }
    (CLEAN / "kpis.json").write_text(json.dumps(kpis, indent=2))

    sectors = ["vol_food", "vol_nonfood", "vol_department", "vol_clothing",
               "vol_household", "vol_other_nonfood", "vol_nonstore", "vol_fuel"]
    pd.DataFrame([{"sector": s, **kpis[s]} for s in sectors]).to_csv(
        CLEAN / "sector_volume_changes.csv", index=False)

    # SQL cross-checks on the cleaned monthly table.
    con = sqlite3.connect(":memory:")
    sql_data = data.copy()
    sql_data["date"] = sql_data["date"].dt.strftime("%Y-%m-%d")
    sql_data = sql_data.rename(columns={"date": "month_date"})
    sql_data.to_sql("retail", con, index=False)
    queries = (ROOT / "code" / "queries.sql").read_text()
    for i, stmt in enumerate([s.strip() for s in queries.split(";") if s.strip()], 1):
        pd.read_sql(stmt, con).to_csv(CLEAN / f"sql_check_{i}.csv", index=False)

    print(json.dumps({k: kpis[k] for k in
                      ["vol_all", "vol_ex_fuel", "val_ex_fuel", "defl_ex_fuel",
                       "vol_food", "vol_nonfood", "vol_nonstore", "vol_fuel",
                       "defl_food", "defl_nonfood", "defl_nonstore", "defl_fuel",
                       "online_share_sa", "online_weekly_sa", "weekly_value_nsa",
                       "vol_nsa_all", "split_ex_fuel_yoy", "online_share_pp",
                       "reconciliation"]}, indent=2))
    print("YTD", json.dumps(kpis["ytd"], indent=2))


if __name__ == "__main__":
    main()
