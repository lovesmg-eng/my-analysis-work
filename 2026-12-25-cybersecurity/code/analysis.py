"""True analysis of CISA Known Exploited Vulnerabilities (KEV) catalogue.
Raw CSV/JSON downloaded direct from cisa.gov on 2026-12-25.
Catalogue version/dateReleased are read from the JSON header and reconciled
against the CSV row count. All KPIs below are calculated here, not copied.
"""
import hashlib, json, sqlite3
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW, CLEAN = BASE/"data/raw", BASE/"data/clean"
CLEAN.mkdir(parents=True, exist_ok=True)

meta = json.loads((RAW/"known_exploited_vulnerabilities.json").read_text())
df = pd.read_csv(RAW/"known_exploited_vulnerabilities.csv", dtype=str, keep_default_na=False)
raw_rows = len(df)
# Cleaning: trim labels, parse dates, derive fields, log exclusions (none expected)
for c in ["cveID","vendorProject","product","knownRansomwareCampaignUse","cwes"]:
    df[c] = df[c].str.strip()
df["dateAdded"] = pd.to_datetime(df["dateAdded"], errors="coerce")
df["dueDate"] = pd.to_datetime(df["dueDate"], errors="coerce")
excluded = df[df["dateAdded"].isna() | df["dueDate"].isna() | (df["cveID"]=="")]
df = df.drop(index=excluded.index).drop_duplicates(subset="cveID", keep="first").copy()
df["remediation_window_days"] = (df["dueDate"]-df["dateAdded"]).dt.days
df["cve_year"] = df["cveID"].str.extract(r"CVE-(\d{4})-")[0].astype(int)
df["cve_age_years_at_add"] = df["dateAdded"].dt.year - df["cve_year"]  # proxy only
df["added_year"] = df["dateAdded"].dt.year
df["ransomware_known"] = (df["knownRansomwareCampaignUse"]=="Known").astype(int)

assert raw_rows == meta["count"] == len(df), (raw_rows, meta["count"], len(df))

def pct(n,d): return round(100*n/d,1) if d else None
y2026 = df[df.added_year==2026]; y2025 = df[df.added_year==2025]
# Like-for-like sensitivity: 1 Jan to 23 Dec each year (2026 catalogue ends 23 Dec)
def jan1_dec23(y): return df[(df.dateAdded>=f"{y}-01-01")&(df.dateAdded<=f"{y}-12-23")]
lfl = {y: len(jan1_dec23(y)) for y in range(2022,2027)}
last90 = df[df.dateAdded > df.dateAdded.max()-pd.Timedelta(days=90)]

yearly = df.groupby("added_year").agg(
    additions=("cveID","count"), vendors=("vendorProject","nunique"),
    ransomware_known=("ransomware_known","sum"),
    median_window_days=("remediation_window_days","median"),
    share_window_le_3d=("remediation_window_days", lambda s: round(100*(s<=3).mean(),1)),
    share_age_ge_5y=("cve_age_years_at_add", lambda s: round(100*(s>=5).mean(),1)),
).reset_index()
yearly["ransomware_known_pct"] = (100*yearly.ransomware_known/yearly.additions).round(1)
yearly.to_csv(CLEAN/"yearly.csv", index=False)

vendors26 = (y2026.vendorProject.value_counts().rename_axis("vendor").reset_index(name="additions_2026"))
vendors26["share_2026_pct"] = (100*vendors26.additions_2026/len(y2026)).round(1)
vendors26.to_csv(CLEAN/"vendors_2026.csv", index=False)
vendors_all = (df.vendorProject.value_counts().rename_axis("vendor").reset_index(name="additions_all"))
vendors_all["share_all_pct"] = (100*vendors_all.additions_all/len(df)).round(1)
vendors_all.to_csv(CLEAN/"vendors_all.csv", index=False)

cwe = y2026.assign(cwe=y2026.cwes.str.split(";")).explode("cwe")
cwe["cwe"] = cwe.cwe.str.strip()
cwe_counts = (cwe[cwe.cwe!=""].cwe.value_counts().rename_axis("cwe").reset_index(name="mentions_2026"))
cwe_counts.to_csv(CLEAN/"cwe_2026.csv", index=False)

monthly = (df[df.added_year>=2023].groupby(df.dateAdded.dt.to_period("M").astype(str))
           .size().rename_axis("month").reset_index(name="additions"))
monthly.to_csv(CLEAN/"monthly_2023_2026.csv", index=False)
df.drop(columns=["shortDescription","requiredAction","notes"]).to_csv(CLEAN/"kev_clean.csv", index=False)

# SQL cross-checks on the cleaned table (queries also saved in queries.sql)
con = sqlite3.connect(":memory:"); df.to_sql("kev", con, index=False)
sql_yearly = pd.read_sql("""SELECT added_year, COUNT(*) additions,
  SUM(ransomware_known) ransomware_known, COUNT(DISTINCT vendorProject) vendors
  FROM kev GROUP BY added_year ORDER BY added_year""", con)
sql_yearly.to_csv(CLEAN/"sql_yearly_check.csv", index=False)
assert sql_yearly.additions.tolist() == yearly.additions.tolist()

kpis = {
 "catalogue_version": meta["catalogVersion"], "catalogue_released": meta["dateReleased"],
 "downloaded": "2026-12-25", "raw_rows": raw_rows, "clean_rows": len(df),
 "excluded_rows": int(len(excluded)), "duplicate_cve_ids": int(raw_rows-len(df)-len(excluded)),
 "period_added": [str(df.dateAdded.min().date()), str(df.dateAdded.max().date())],
 "vendors_all": int(df.vendorProject.nunique()), "products_all": int(df["product"].nunique()),
 "additions_2026_to_23dec": len(y2026), "additions_2025_full": len(y2025),
 "like_for_like_jan1_dec23": lfl,
 "lfl_change_2026_vs_2025_pct": pct(lfl[2026]-lfl[2025], lfl[2025]),
 "median_window_2026_days": float(y2026.remediation_window_days.median()),
 "median_window_2025_days": float(y2025.remediation_window_days.median()),
 "share_2026_window_le_3d_pct": pct((y2026.remediation_window_days<=3).sum(), len(y2026)),
 "share_2026_window_14d_pct": pct((y2026.remediation_window_days==14).sum(), len(y2026)),
 "vendors_2026": int(y2026.vendorProject.nunique()), "vendors_2025": int(y2025.vendorProject.nunique()),
 "top5_vendor_share_2026_pct": pct(vendors26.head(5).additions_2026.sum(), len(y2026)),
 "top5_vendor_share_all_pct": pct(vendors_all.head(5).additions_all.sum(), len(df)),
 "microsoft_all": int((df.vendorProject=="Microsoft").sum()),
 "microsoft_share_all_pct": pct((df.vendorProject=="Microsoft").sum(), len(df)),
 "ransomware_known_all": int(df.ransomware_known.sum()),
 "ransomware_known_all_pct": pct(df.ransomware_known.sum(), len(df)),
 "ransomware_known_2026_pct": pct(y2026.ransomware_known.sum(), len(y2026)),
 "ransomware_known_last90_pct": pct(last90.ransomware_known.sum(), len(last90)),
 "additions_last90": len(last90),
 "share_age_ge_5y_all_pct": pct((df.cve_age_years_at_add>=5).sum(), len(df)),
 "share_age_ge_5y_2026_pct": pct((y2026.cve_age_years_at_add>=5).sum(), len(y2026)),
 "missing_cwe_all": int((df.cwes=="").sum()), "missing_cwe_2026": int((y2026.cwes=="").sum()),
 "top_cwe_2026": cwe_counts.head(8).to_dict("records"),
 "top_vendors_2026": vendors26.head(8).to_dict("records"),
}
(CLEAN/"kpis.json").write_text(json.dumps(kpis, indent=2))
manifest = {p.name: {"bytes": p.stat().st_size,
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
            for p in sorted(RAW.iterdir()) if p.is_file()}
manifest["_source"] = {
 "publisher": "Cybersecurity and Infrastructure Security Agency (CISA)",
 "dataset": "Catalog of Known Exploited Vulnerabilities (KEV)",
 "csv_url": "https://www.cisa.gov/sites/default/files/csv/known_exploited_vulnerabilities.csv",
 "json_url": "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json",
 "downloaded": "2026-12-25", "catalogue_version": meta["catalogVersion"],
 "catalogue_released": meta["dateReleased"], "published_count": meta["count"]}
(RAW/"download-manifest.json").write_text(json.dumps(manifest, indent=2))
print(json.dumps(kpis, indent=2))
