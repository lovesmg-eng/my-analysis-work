#!/usr/bin/env python3
"""Cybersecurity analysis, 27 Dec 2026: FIRST EPSS daily scores joined to CISA KEV.

Question: if a team patches only above an EPSS probability threshold, how much
of the queue remains, and how many known exploited flaws would it miss?
All figures are calculated here from the raw downloads in ../data/raw/.
"""
import gzip
import hashlib
import json
import sqlite3
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
CLEAN = BASE / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

# --- manifest of raw downloads (hashes recomputed, not trusted) ---
manifest = {}
for name in ["epss_scores-current.csv.gz",
             "known_exploited_vulnerabilities.csv",
             "known_exploited_vulnerabilities.json"]:
    p = RAW / name
    manifest[name] = {
        "bytes": p.stat().st_size,
        "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
    }
manifest["sources"] = {
    "epss_url": "https://epss.empiricalsecurity.com/epss_scores-current.csv.gz",
    "epss_page": "https://www.first.org/epss/data.html",
    "kev_csv_url": "https://www.cisa.gov/sites/default/files/csv/known_exploited_vulnerabilities.csv",
    "kev_json_url": "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json",
    "downloaded": "2026-12-27",
}
(RAW / "download-manifest.json").write_text(json.dumps(manifest, indent=2))

# --- EPSS: first line is a comment with model version and score date ---
with gzip.open(RAW / "epss_scores-current.csv.gz", "rt") as fh:
    header_comment = fh.readline().strip()
# e.g. #model_version:v2026.06.15,score_date:2026-12-26T12:00:21Z
meta = dict(part.split(":", 1) for part in header_comment.lstrip("#").split(","))
epss = pd.read_csv(RAW / "epss_scores-current.csv.gz", comment="#", dtype={"cve": str})
epss["cve"] = epss["cve"].str.strip()
assert epss["cve"].is_unique, "duplicate CVE IDs in EPSS"
assert epss[["epss", "percentile"]].notna().all().all()
assert epss["epss"].between(0, 1).all() and epss["percentile"].between(0, 1).all()

# --- KEV ---
kev_meta = json.loads((RAW / "known_exploited_vulnerabilities.json").read_text())
kev = pd.read_csv(RAW / "known_exploited_vulnerabilities.csv", dtype=str).fillna("")
for col in kev.columns:
    kev[col] = kev[col].str.strip()
assert kev["cveID"].is_unique, "duplicate CVE IDs in KEV"
assert len(kev) == kev_meta["count"], "KEV row count does not reconcile to published count"
kev["dateAdded"] = pd.to_datetime(kev["dateAdded"], format="%Y-%m-%d")

# --- join: every KEV record should carry an EPSS score ---
joined = kev.merge(epss, left_on="cveID", right_on="cve", how="left", indicator=True)
unmatched = int((joined["_merge"] != "both").sum())
joined = joined.drop(columns=["_merge", "cve"])
joined.to_csv(CLEAN / "kev_with_epss.csv", index=False)
epss.to_csv(CLEAN / "epss_clean.csv", index=False)

# --- threshold trade-off: queue share vs known-exploited coverage ---
thresholds = [0.01, 0.05, 0.10, 0.20, 0.50, 0.90]
rows = []
for t in thresholds:
    queue = int((epss["epss"] >= t).sum())
    captured = int((joined["epss"] >= t).sum())
    rows.append({
        "threshold": t,
        "queue_cves": queue,
        "queue_share_pct": round(100 * queue / len(epss), 2),
        "kev_captured": captured,
        "kev_coverage_pct": round(100 * captured / len(joined), 1),
        "kev_missed": len(joined) - captured,
        "kev_share_of_queue_pct": round(100 * captured / queue, 2),
    })
tradeoff = pd.DataFrame(rows)
tradeoff.to_csv(CLEAN / "threshold_tradeoff.csv", index=False)

# --- score bands: all CVEs vs known exploited ---
bins = [0, 0.001, 0.01, 0.05, 0.10, 0.50, 1.0001]
labels = ["Under 0.1%", "0.1 to 1%", "1 to 5%", "5 to 10%", "10 to 50%", "50% or more"]
bands = pd.DataFrame({
    "band": labels,
    "all_cves": pd.cut(epss["epss"], bins, labels=labels, right=False).value_counts().reindex(labels).values,
    "kev_cves": pd.cut(joined["epss"], bins, labels=labels, right=False).value_counts().reindex(labels).values,
})
bands["all_share_pct"] = (100 * bands["all_cves"] / len(epss)).round(2)
bands["kev_share_pct"] = (100 * bands["kev_cves"] / len(joined)).round(2)
bands.to_csv(CLEAN / "score_bands.csv", index=False)

# --- sensitivity: 2026 KEV additions and known-ransomware subset ---
recent = joined[joined["dateAdded"].dt.year == 2026]
ransom = joined[joined["knownRansomwareCampaignUse"] == "Known"]

def pct_at(frame, t):
    return round(100 * (frame["epss"] >= t).mean(), 1)

kpis = {
    "epss_model_version": meta["model_version"],
    "epss_score_date": meta["score_date"],
    "epss_cves": len(epss),
    "kev_version": kev_meta["catalogVersion"],
    "kev_released": kev_meta["dateReleased"],
    "kev_cves": len(kev),
    "kev_unmatched_in_epss": unmatched,
    "median_epss_all_pct": round(100 * epss["epss"].median(), 3),
    "median_epss_kev_pct": round(100 * joined["epss"].median(), 1),
    "median_epss_kev_2026_pct": round(100 * recent["epss"].median(), 1),
    "kev_2026_additions": len(recent),
    "kev_2026_ge_10pct": pct_at(recent, 0.10),
    "kev_ransomware_known": len(ransom),
    "kev_ransomware_ge_10pct": pct_at(ransom, 0.10),
    "kev_below_1pct": int((joined["epss"] < 0.01).sum()),
    "thresholds": rows,
}
(CLEAN / "kpis.json").write_text(json.dumps(kpis, indent=2))
print(json.dumps(kpis, indent=2))

# --- SQL cross-check of the headline threshold (10%) ---
con = sqlite3.connect(":memory:")
epss.to_sql("epss", con, index=False)
joined[["cveID", "epss"]].to_sql("kev", con, index=False)
sql = """
SELECT
  (SELECT COUNT(*) FROM epss) AS all_cves,
  (SELECT COUNT(*) FROM epss WHERE epss >= 0.10) AS queue_at_10pct,
  (SELECT COUNT(*) FROM kev) AS kev_cves,
  (SELECT COUNT(*) FROM kev WHERE epss >= 0.10) AS kev_captured_at_10pct,
  (SELECT COUNT(*) FROM kev WHERE epss < 0.10) AS kev_missed_at_10pct,
  (SELECT COUNT(*) FROM kev WHERE epss < 0.01) AS kev_below_1pct
"""
check = pd.read_sql(sql, con)
check.to_csv(CLEAN / "sql_crosscheck.csv", index=False)
print(check.to_string(index=False))
row10 = tradeoff[tradeoff["threshold"] == 0.10].iloc[0]
assert check.iloc[0]["queue_at_10pct"] == row10["queue_cves"]
assert check.iloc[0]["kev_missed_at_10pct"] == row10["kev_missed"]
print("SQL cross-check matches Python KPIs.")
