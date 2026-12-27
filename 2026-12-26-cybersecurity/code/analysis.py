"""True analysis: CISA KEV forensic-triage era + weakness-mix shift.
Raw data downloaded direct from cisa.gov (see data/raw/download-manifest.json).
All KPIs calculated here from raw rows; SQL cross-checks in queries.sql logic below.
"""
import hashlib, json, re, sqlite3
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
RAW, CLEAN = BASE / "data/raw", BASE / "data/clean"
CLEAN.mkdir(parents=True, exist_ok=True)

meta = json.loads((RAW / "known_exploited_vulnerabilities.json").read_text())
df = pd.read_csv(RAW / "known_exploited_vulnerabilities.csv", dtype=str, keep_default_na=False)
raw_rows = len(df)
for c in df.columns:
    df[c] = df[c].str.strip()
df["dateAdded"] = pd.to_datetime(df["dateAdded"], errors="raise")
df["dueDate"] = pd.to_datetime(df["dueDate"], errors="raise")
dupes = int(df.duplicated("cveID").sum())
df = df.drop_duplicates("cveID").copy()  # 0 expected; documented, not silent
df["year_added"] = df.dateAdded.dt.year
df["month_added"] = df.dateAdded.dt.strftime("%Y-%m")
df["window_days"] = (df.dueDate - df.dateAdded).dt.days
df["cwe_ids"] = df.cwes.apply(lambda s: [int(x) for x in re.findall(r"CWE-(\d+)", s)])
df["cwe_count"] = df.cwe_ids.str.len()

FAMILIES = {
    "Memory safety": [119,120,121,122,125,190,191,415,416,476,680,770,787,843],
    "Injection and code": [77,78,79,88,89,94,95,917],
    "Identity and access": [284,287,288,306,307,425,521,522,798,862,863,1391,1392],
    "Deserialisation": [502],
    "Path traversal": [22,35,73],
    "SSRF": [918],
    "Unrestricted upload": [434],
}
for name, ids in FAMILIES.items():
    df[name] = df.cwe_ids.apply(lambda l: bool(set(l) & set(ids)))

periods = {"2021-22": df.year_added.isin([2021,2022]),
           "2023-25": df.year_added.isin([2023,2024,2025]),
           "2026": df.year_added == 2026}
fam_rows = []
for pname, mask in periods.items():
    sub = df[mask]
    for fam in FAMILIES:
        fam_rows.append({"period": pname, "family": fam, "cves": int(sub[fam].sum()),
                         "denominator": len(sub),
                         "share_pct": round(sub[fam].mean()*100, 1)})
    fam_rows.append({"period": pname, "family": "No CWE recorded",
                     "cves": int((sub.cwe_count == 0).sum()), "denominator": len(sub),
                     "share_pct": round((sub.cwe_count == 0).mean()*100, 1)})
fam = pd.DataFrame(fam_rows)
fam.to_csv(CLEAN / "cwe_family_shares.csv", index=False)

d26 = df[df.year_added == 2026].copy()
monthly = (d26.groupby("month_added")
           .agg(additions=("cveID","count"),
                forensic_yes=("forensicTriage", lambda s: (s == "Yes").sum()))
           .reset_index())
monthly["forensic_share_pct"] = (monthly.forensic_yes / monthly.additions * 100).round(1)
monthly.to_csv(CLEAN / "monthly_2026_forensic.csv", index=False)

jul_dec = d26[d26.dateAdded >= "2026-07-01"]
vendors_triage = (d26[d26.forensicTriage == "Yes"].vendorProject.value_counts()
                  .rename_axis("vendor").reset_index(name="forensic_yes"))
vendors_triage["share_of_162_pct"] = (vendors_triage.forensic_yes / len(d26[d26.forensicTriage=="Yes"]) * 100).round(1)
vendors_triage.to_csv(CLEAN / "vendors_forensic_2026.csv", index=False)

clean_out = df.drop(columns=["cwe_ids"]).copy()
clean_out["dateAdded"] = clean_out.dateAdded.dt.date
clean_out["dueDate"] = clean_out.dueDate.dt.date
clean_out.to_csv(CLEAN / "kev_clean.csv", index=False)

# --- SQL cross-checks (sqlite, same clean frame) ---
con = sqlite3.connect(":memory:")
sql_df = clean_out.rename(columns={c: c.replace(" ", "_") for c in clean_out.columns})
for c in sql_df.columns:
    if sql_df[c].dtype == bool:
        sql_df[c] = sql_df[c].astype(int)
sql_df.to_sql("kev", con, index=False)
checks = {
    "sql_triage_2026": "SELECT forensicTriage, COUNT(*) n, MIN(window_days) min_w, MAX(window_days) max_w, ROUND(AVG(window_days),2) avg_w FROM kev WHERE year_added=2026 GROUP BY forensicTriage",
    "sql_jul_dec_2026": "SELECT COUNT(*) additions, SUM(forensicTriage='Yes') forensic_yes, ROUND(100.0*SUM(forensicTriage='Yes')/COUNT(*),1) share_pct FROM kev WHERE dateAdded>='2026-07-01'",
    "sql_family_identity": "SELECT CASE WHEN year_added IN (2021,2022) THEN '2021-22' WHEN year_added=2026 THEN '2026' ELSE '2023-25' END period, COUNT(*) n, SUM(Identity_and_access) identity_cves, ROUND(100.0*SUM(Identity_and_access)/COUNT(*),1) share_pct FROM kev GROUP BY period",
    "sql_family_memory": "SELECT CASE WHEN year_added IN (2021,2022) THEN '2021-22' WHEN year_added=2026 THEN '2026' ELSE '2023-25' END period, COUNT(*) n, SUM(Memory_safety) memory_cves, ROUND(100.0*SUM(Memory_safety)/COUNT(*),1) share_pct FROM kev GROUP BY period",
}
for name, q in checks.items():
    pd.read_sql(q, con).to_csv(CLEAN / f"{name}.csv", index=False)
con.close()

yes = d26[d26.forensicTriage == "Yes"]
def share(mask_df, col): return round(mask_df[col].mean()*100, 1)
kpis = {
    "catalogue_version": meta["catalogVersion"], "catalogue_released": meta["dateReleased"],
    "published_count": meta["count"], "downloaded": "2026-12-26",
    "raw_rows": raw_rows, "clean_rows": len(df), "duplicate_cve_ids": dupes, "excluded_rows": raw_rows - len(df),
    "period_added": [str(df.dateAdded.min().date()), str(df.dateAdded.max().date())],
    "additions_2026": len(d26), "forensic_yes_2026": len(yes),
    "forensic_share_2026_pct": round(len(yes)/len(d26)*100, 1),
    "first_forensic_yes": str(yes.dateAdded.min().date()),
    "jul_dec_additions": len(jul_dec), "jul_dec_forensic_yes": int((jul_dec.forensicTriage=="Yes").sum()),
    "jul_dec_forensic_share_pct": round((jul_dec.forensicTriage=="Yes").mean()*100, 1),
    "dec_additions": int((d26.month_added=="2026-12").sum()),
    "dec_forensic_share_pct": float(monthly.loc[monthly.month_added=="2026-12","forensic_share_pct"].iloc[0]),
    "forensic_window_days_all": sorted(yes.window_days.unique().tolist()),
    "non_forensic_2026_median_window": float(d26[d26.forensicTriage=="No"].window_days.median()),
    "forensic_vendors_2026": int(yes.vendorProject.nunique()),
    "top_forensic_vendors": vendors_triage.head(6).to_dict("records"),
    "family_shares": fam.to_dict("records"),
    "ransomware_known_forensic_pct": round((yes.knownRansomwareCampaignUse=="Known").mean()*100, 1),
    "ransomware_known_nonforensic_2026_pct": round((d26[d26.forensicTriage=="No"].knownRansomwareCampaignUse=="Known").mean()*100, 1),
}
(CLEAN / "kpis.json").write_text(json.dumps(kpis, indent=2))
manifest = {"_source": {"publisher": "Cybersecurity and Infrastructure Security Agency (CISA)",
    "dataset": "Catalog of Known Exploited Vulnerabilities (KEV)",
    "csv_url": "https://www.cisa.gov/sites/default/files/csv/known_exploited_vulnerabilities.csv",
    "json_url": "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json",
    "downloaded": "2026-12-26", "catalogue_version": meta["catalogVersion"],
    "catalogue_released": meta["dateReleased"], "published_count": meta["count"],
    "note": "Same catalogue release as 2026-12-25 dashboard; this run asks a different question of the raw data."}}
for f in ["known_exploited_vulnerabilities.csv", "known_exploited_vulnerabilities.json"]:
    b = (RAW / f).read_bytes()
    manifest[f] = {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
(RAW / "download-manifest.json").write_text(json.dumps(manifest, indent=2))
print(json.dumps(kpis, indent=2))
