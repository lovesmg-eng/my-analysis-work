"""UK consumer price inflation, November 2026.

Dataset: Office for National Statistics, Consumer price inflation time
series (MM23), released 16 December 2026.
https://www.ons.gov.uk/economy/inflationandpriceindices/datasets/consumerpriceindices/current

Every rate on the dashboard is calculated here from the published index
levels. Contribution series are taken from the same file and summed as a
reconciliation check.
"""
import csv
import hashlib
import json
import statistics
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
URL = ("https://www.ons.gov.uk/file?uri=/economy/inflationandpriceindices/"
       "datasets/consumerpriceindices/current/mm23.csv")

# CDID -> short label used in the cleaned files
SERIES = {
    "D7BT": "CPI all items",
    "L522": "CPIH all items",
    "DKC6": "Core CPI (excl. energy, food, alcohol, tobacco)",
    "D7F4": "CPI goods",
    "D7F5": "CPI services",
    "D7BU": "01 Food and non-alcoholic drinks",
    "D7BV": "02 Alcohol and tobacco",
    "D7BW": "03 Clothing and footwear",
    "D7BX": "04 Housing, water and fuels",
    "D7BY": "05 Furniture and household goods",
    "D7BZ": "06 Health",
    "D7C2": "07 Transport",
    "D7C3": "08 Communication",
    "D7C4": "09 Recreation and culture",
    "D7C5": "10 Education",
    "D7C6": "11 Restaurants and hotels",
    "D7C7": "12 Miscellaneous goods and services",
    "D7C8": "Food only",
    "D7CE": "Actual rents",
    "D7CH": "Electricity, gas and other fuels",
    "D7EC": "Vehicle fuels and lubricants",
    "CHAW": "RPI all items index",
}
DIVISIONS = [c for c in SERIES if SERIES[c][:2].isdigit()]
CONTRIBUTIONS = {
    "WUMA": "01 Food and non-alcoholic drinks",
    "WUMB": "02 Alcohol and tobacco",
    "WUMC": "03 Clothing and footwear",
    "WUMD": "04 Housing, water and fuels",
    "WUMP": "05 Furniture and household goods",
    "WUMQ": "06 Health",
    "WUMW": "07 Transport",
    "WUMX": "08 Communication",
    "WUNC": "09 Recreation and culture",
    "WUND": "10 Education",
    "WUNE": "11 Restaurants and hotels",
    "WUNG": "12 Miscellaneous goods and services",
}
MONTHS = {m: i + 1 for i, m in enumerate(
    ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
     "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"])}


def download():
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / "mm23.csv"
    if not path.exists():
        urllib.request.urlretrieve(URL, path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest = {
        "dataset": "ONS Consumer price inflation time series (MM23)",
        "dataset_page": "https://www.ons.gov.uk/economy/inflationandpriceindices/"
                        "datasets/consumerpriceindices/current",
        "download_url": URL,
        "downloaded": date.today().isoformat(),
        "file": "mm23.csv",
        "bytes": path.stat().st_size,
        "sha256": digest,
    }
    (RAW / "download-manifest.json").write_text(json.dumps(manifest, indent=2))
    return path


def load(path):
    """Return {cdid: {(year, month): value}}, titles and release dates."""
    wanted = set(SERIES) | set(CONTRIBUTIONS)
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        titles = next(reader)
        cdids = next(reader)
        meta = [next(reader) for _ in range(5)]  # PreUnit, Unit, Release, Next, Notes
        col = {c: i for i, c in enumerate(cdids) if c in wanted}
        missing = wanted - set(col)
        if missing:
            raise SystemExit(f"CDIDs not found in file: {sorted(missing)}")
        data = {c: {} for c in wanted}
        for row in reader:
            label = row[0].strip()
            parts = label.split()
            if len(parts) != 2 or parts[1] not in MONTHS:
                continue  # annual and quarterly rows
            key = (int(parts[0]), MONTHS[parts[1]])
            for c, i in col.items():
                if i < len(row) and row[i].strip():
                    try:
                        data[c][key] = float(row[i])
                    except ValueError:
                        pass
    title_of = {cdids[i]: titles[i] for i in range(len(cdids)) if cdids[i] in wanted}
    release = meta[2][col["D7BT"]]
    nxt = meta[3][col["D7BT"]]
    return data, title_of, release, nxt


def pct(new, old):
    return (new / old - 1) * 100


def shift(key, months):
    y, m = key
    total = y * 12 + (m - 1) + months
    return total // 12, total % 12 + 1


def main():
    CLEAN.mkdir(parents=True, exist_ok=True)
    path = download()
    data, titles, release, nxt = load(path)
    latest = max(data["D7BT"])
    assert latest == (2026, 11), latest

    def rate(cdid, months_back, at=latest):
        return pct(data[cdid][at], data[cdid][shift(at, -months_back)])

    def annualised(cdid, months, at=latest):
        """Annualised change over the last `months`, from index levels."""
        return ((data[cdid][at] / data[cdid][shift(at, -months)]) ** (12 / months) - 1) * 100

    # Clean monthly file, January 2019 onwards
    keys = sorted(k for k in data["D7BT"] if k >= (2019, 1))
    with open(CLEAN / "cpi_monthly_series.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year", "month"] + [SERIES[c] for c in SERIES])
        for k in keys:
            w.writerow([k[0], k[1]] + [data[c].get(k, "") for c in SERIES])

    # Division table: 12-month rate, contribution, cumulative since Nov 2019
    div_rows = []
    for c in DIVISIONS:
        contrib_cdid = [k for k, v in CONTRIBUTIONS.items() if v == SERIES[c]][0]
        div_rows.append({
            "division": SERIES[c],
            "index_nov_2026": data[c][latest],
            "rate_12m_pct": round(rate(c, 12), 2),
            "rate_12m_oct_2026_pct": round(rate(c, 12, shift(latest, -1)), 2),
            "contribution_pp": data[contrib_cdid][latest],
            "change_since_nov_2019_pct": round(pct(data[c][latest], data[c][(2019, 11)]), 1),
            "change_since_nov_2021_pct": round(pct(data[c][latest], data[c][(2021, 11)]), 1),
        })
    div_rows.sort(key=lambda r: -r["contribution_pp"])
    with open(CLEAN / "division_rates_and_contributions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(div_rows[0]))
        w.writeheader()
        w.writerows(div_rows)

    # Monthly CPI 12-month rate history for the chart, Jan 2019 to Nov 2026
    hist = []
    for k in keys:
        if shift(k, -12) in data["D7BT"]:
            hist.append({"year": k[0], "month": k[1],
                         "cpi_12m_pct": round(pct(data["D7BT"][k],
                                                  data["D7BT"][shift(k, -12)]), 2),
                         "core_12m_pct": round(pct(data["DKC6"][k],
                                                   data["DKC6"][shift(k, -12)]), 2)})
    with open(CLEAN / "cpi_annual_rate_history.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(hist[0]))
        w.writeheader()
        w.writerows(hist)

    rates_12m = {SERIES[c]: round(rate(c, 12), 2) for c in SERIES}
    div_rates = [r["rate_12m_pct"] for r in div_rows]
    peak = max(hist, key=lambda r: r["cpi_12m_pct"])
    # Months in a row above the 2% target, counting back from Nov 2026
    above = 0
    for r in reversed(hist):
        if r["cpi_12m_pct"] > 2.0:
            above += 1
        else:
            break
    contrib_total = round(sum(r["contribution_pp"] for r in div_rows), 2)

    def avg_yoy(cdid, end, months=3):
        now = statistics.mean(data[cdid][shift(end, -i)] for i in range(months))
        then = statistics.mean(data[cdid][shift(end, -12 - i)] for i in range(months))
        return round(pct(now, then), 2)

    kpis = {
        "dataset": "ONS Consumer price inflation time series (MM23)",
        "release_date": release,
        "next_release": nxt,
        "latest_month": "2026-11",
        "series_titles": {c: titles[c] for c in SERIES},
        "index_levels_nov_2026": {SERIES[c]: data[c][latest] for c in SERIES},
        "rates_12m_pct_nov_2026": rates_12m,
        "rates_12m_pct_oct_2026": {SERIES[c]: round(rate(c, 12, shift(latest, -1)), 2)
                                   for c in SERIES},
        "cpi_1m_pct_nov_2026": round(rate("D7BT", 1), 2),
        "cpi_annualised_3m_pct": round(annualised("D7BT", 3), 2),
        "cpi_annualised_6m_pct": round(annualised("D7BT", 6), 2),
        "core_annualised_3m_pct": round(annualised("DKC6", 3), 2),
        "services_annualised_3m_pct": round(annualised("D7F5", 3), 2),
        "goods_annualised_3m_pct": round(annualised("D7F4", 3), 2),
        "peak_12m_rate_since_2019": peak,
        "months_above_2pct_target": above,
        "divisions_above_2pct": sum(1 for r in div_rates if r > 2.0),
        "divisions_above_3_6pct": sum(1 for r in div_rates if r > 3.6),
        "median_division_rate_pct": round(statistics.median(div_rates), 2),
        "contributions_sum_pp": contrib_total,
        "cpi_3m_average_yoy_pct_sep_nov_2026": avg_yoy("D7BT", latest),
        "cpi_3m_average_yoy_pct_jun_aug_2026": avg_yoy("D7BT", shift(latest, -3)),
        "core_3m_average_yoy_pct_sep_nov_2026": avg_yoy("DKC6", latest),
        "transport_plus_housing_contribution_pp": round(
            sum(r["contribution_pp"] for r in div_rows
                if r["division"].startswith(("04", "07"))), 2),
        "change_since_nov_2019_pct": {SERIES[c]: round(pct(data[c][latest],
                                                           data[c][(2019, 11)]), 1)
                                      for c in SERIES},
        "change_since_nov_2021_pct": {SERIES[c]: round(pct(data[c][latest],
                                                           data[c][(2021, 11)]), 1)
                                      for c in SERIES},
        "basket_100_gbp_nov_2019_now_gbp": round(100 * data["D7BT"][latest]
                                                 / data["D7BT"][(2019, 11)], 2),
        "purchasing_power_100_gbp_held_since_nov_2019_gbp": round(
            100 * data["D7BT"][(2019, 11)] / data["D7BT"][latest], 2),
        "divisions": div_rows,
    }
    (CLEAN / "kpis.json").write_text(json.dumps(kpis, indent=2))
    print(json.dumps({k: v for k, v in kpis.items()
                      if k not in ("series_titles", "divisions",
                                   "index_levels_nov_2026")}, indent=2))
    print("\nDivisions by contribution:")
    for r in div_rows:
        print(r)


if __name__ == "__main__":
    main()
