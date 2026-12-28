#!/usr/bin/env python3
"""Age of known exploited vulnerabilities, CISA KEV catalogue 2026.12.23.

Question: how old are flaws when they enter the known exploited list, and
are old flaws still arriving in 2026?

Age proxy = year added to the catalogue minus the year in the CVE ID.
This is an approximation: the CVE ID year is the assignment year, not
always the disclosure year, and the catalogue date is when CISA listed
the flaw, not when exploitation started.
"""
import hashlib
import json
import sqlite3
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
CLEAN = BASE / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

# --- load and clean ---
df = pd.read_csv(RAW / "known_exploited_vulnerabilities.csv", dtype=str).fillna("")
for col in df.columns:
    df[col] = df[col].str.strip()

catalogue = json.loads((RAW / "known_exploited_vulnerabilities.json").read_text())
assert len(df) == catalogue["count"], (len(df), catalogue["count"])
assert df["cveID"].is_unique
assert df["cveID"].str.match(r"CVE-\d{4}-\d+").all()

df["dateAdded"] = pd.to_datetime(df["dateAdded"])
df["dueDate"] = pd.to_datetime(df["dueDate"])
df["cve_year"] = df["cveID"].str.extract(r"CVE-(\d{4})-").astype(int)
df["added_year"] = df["dateAdded"].dt.year
df["age_years"] = df["added_year"] - df["cve_year"]
assert (df["age_years"] >= 0).all()

bands = [(-1, 0, "Same year"), (0, 1, "1 year"), (1, 2, "2 years"),
         (2, 4, "3-4 years"), (4, 9, "5-9 years"), (9, 200, "10+ years")]

def band(age):
    for lo, hi, label in bands:
        if lo < age <= hi:
            return label
    raise ValueError(age)

df["age_band"] = df["age_years"].map(band)
order = [b[2] for b in bands]

clean = df[["cveID", "vendorProject", "product", "dateAdded", "dueDate",
            "cve_year", "added_year", "age_years", "age_band",
            "knownRansomwareCampaignUse", "forensicTriage", "cwes"]]
clean.to_csv(CLEAN / "kev_with_age.csv", index=False)

def summarise(frame):
    n = len(frame)
    return {
        "n": n,
        "same_year": int((frame.age_years == 0).sum()),
        "same_year_pct": round((frame.age_years == 0).mean() * 100, 1),
        "age_2plus": int((frame.age_years >= 2).sum()),
        "age_2plus_pct": round((frame.age_years >= 2).mean() * 100, 1),
        "age_5plus": int((frame.age_years >= 5).sum()),
        "age_5plus_pct": round((frame.age_years >= 5).mean() * 100, 1),
        "age_10plus": int((frame.age_years >= 10).sum()),
        "age_10plus_pct": round((frame.age_years >= 10).mean() * 100, 1),
        "median_age": float(frame.age_years.median()),
        "max_age": int(frame.age_years.max()),
    }

overall = summarise(df)
y2026 = summarise(df[df.added_year == 2026])
recent = summarise(df[df.added_year >= 2023])  # after the 2022 backfill

# age bands: all catalogue vs 2026 additions
rows = []
for label in order:
    rows.append({
        "age_band": label,
        "all_n": int((df.age_band == label).sum()),
        "all_pct": round((df.age_band == label).mean() * 100, 1),
        "added_2026_n": int(((df.added_year == 2026) & (df.age_band == label)).sum()),
        "added_2026_pct": round(
            ((df[df.added_year == 2026].age_band == label).mean()) * 100, 1),
    })
pd.DataFrame(rows).to_csv(CLEAN / "age_bands.csv", index=False)

# by year added: shows the 2022 backfill effect
yearly = (df.groupby("added_year")
          .apply(lambda g: pd.Series({
              "n": len(g),
              "age_5plus": int((g.age_years >= 5).sum()),
              "age_5plus_pct": round((g.age_years >= 5).mean() * 100, 1),
              "age_10plus": int((g.age_years >= 10).sum()),
              "median_age": float(g.age_years.median()),
          }))
          .reset_index())
yearly.to_csv(CLEAN / "by_year_added.csv", index=False)

# oldest 2026 additions and their vendors
old2026 = (df[(df.added_year == 2026) & (df.age_years >= 5)]
           .sort_values(["age_years", "dateAdded"], ascending=[False, True])
           [["cveID", "vendorProject", "product", "dateAdded", "age_years"]])
old2026.to_csv(CLEAN / "old_flaws_added_2026.csv", index=False)
vendors_old2026 = (old2026.vendorProject.value_counts()
                   .rename_axis("vendorProject").reset_index(name="n"))
vendors_old2026.to_csv(CLEAN / "vendors_old_2026.csv", index=False)

# --- SQL cross-check (sqlite, queries in queries.sql) ---
con = sqlite3.connect(":memory:")
clean.assign(dateAdded=clean.dateAdded.dt.strftime("%Y-%m-%d")).to_sql(
    "kev", con, index=False)
sql = pd.read_sql(
    """SELECT COUNT(*) AS n,
              SUM(CASE WHEN age_years >= 5 THEN 1 ELSE 0 END) AS age_5plus,
              SUM(CASE WHEN age_years >= 10 THEN 1 ELSE 0 END) AS age_10plus
       FROM kev WHERE added_year = 2026""", con)
sql.to_csv(CLEAN / "sql_crosscheck.csv", index=False)
assert int(sql.n[0]) == y2026["n"]
assert int(sql.age_5plus[0]) == y2026["age_5plus"]
assert int(sql.age_10plus[0]) == y2026["age_10plus"]

kpis = {
    "catalogue_version": catalogue["catalogVersion"],
    "catalogue_released": catalogue["dateReleased"],
    "overall": overall,
    "added_2026": y2026,
    "added_2023_to_2026": recent,
    "microsoft_share_old_2026": int((old2026.vendorProject == "Microsoft").sum()),
    "oldest_2026": old2026.head(3).assign(
        dateAdded=old2026.head(3).dateAdded.dt.strftime("%Y-%m-%d")).to_dict("records"),
}
(CLEAN / "kpis.json").write_text(json.dumps(kpis, indent=2))

manifest = {
    "downloaded": "2026-12-28",
    "sources": [
        {"url": "https://www.cisa.gov/sites/default/files/csv/known_exploited_vulnerabilities.csv",
         "file": "known_exploited_vulnerabilities.csv"},
        {"url": "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json",
         "file": "known_exploited_vulnerabilities.json"},
    ],
    "catalogue_version": catalogue["catalogVersion"],
    "catalogue_released": catalogue["dateReleased"],
    "published_count": catalogue["count"],
    "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
               for p in sorted(RAW.glob("known_exploited*"))},
}
(RAW / "download-manifest.json").write_text(json.dumps(manifest, indent=2))
print(json.dumps(kpis, indent=2))
