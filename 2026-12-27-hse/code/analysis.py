"""HSE Costs to Britain 2024/25 (2025 prices) - analysis by Emmanuel Chukwukereuba.

Dataset source: Health and Safety Executive, Costs to Britain tables
(COST01, COST02, COST03, COSTIND, COSTREG), published November 2026.
https://www.hse.gov.uk/statistics/assets/docs/costs_tables.xlsx

Question: who bears the cost of workplace injury and new cases of
work-related ill health, and is the mix shifting between injury and
ill health?

Steps: read each sheet, standardise year labels (strip r/p suffixes),
treat '*' suppressed cells as missing (never zero), order confidence
intervals as min/max (COST03 lists them high then low), keep totals
and component rows separate, reconcile totals across sheets, then
calculate shares, changes and confidence-interval overlap tests.
"""
import csv, hashlib, json, pathlib, sqlite3

BASE = pathlib.Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw" / "costs_tables.xlsx"
CLEAN = BASE / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

import openpyxl
wb = openpyxl.load_workbook(RAW, data_only=True)

def num(v):
    if v is None or v == "*" or v == "..":
        return None
    return float(v)

def rows(sheet):
    out = []
    for r in wb[sheet].iter_rows(values_only=True):
        vals = [v for v in r if v is not None]
        if vals:
            out.append(vals)
    return out

# COST02: by incident type, 2004/05-2024/25
incident = []
for v in rows("COST02 - 2004_05-2024_25"):
    if len(v) == 5 and "/" in str(v[0]) and isinstance(v[2], (int, float)):
        incident.append({"year": str(v[0]).rstrip("rp"), "incident_type": str(v[1]).strip(),
                         "central_gbp_m": num(v[2]), "ci_low_gbp_m": min(num(v[3]), num(v[4])),
                         "ci_high_gbp_m": max(num(v[3]), num(v[4]))})

# COST03: by cost bearer (CI columns are listed high then low in the sheet)
bearer = []
for v in rows("COST03 - 2004_05-2024_25"):
    if len(v) == 5 and "/" in str(v[0]) and isinstance(v[2], (int, float)):
        bearer.append({"year": str(v[0]).rstrip("rp"), "cost_bearer": str(v[1]).strip(),
                       "central_gbp_m": num(v[2]), "ci_low_gbp_m": min(num(v[3]), num(v[4])),
                       "ci_high_gbp_m": max(num(v[3]), num(v[4]))})

# COSTIND / COSTREG: 2024/25 breakdowns ('*' = suppressed, kept missing)
def breakdown(sheet, key):
    out = []
    for v in rows(sheet):
        if len(v) == 5 and v[0] in ("Ill health", "Injury", "Ill health and injury"):
            out.append({"cost_due_to": v[0], key: str(v[1]).strip(),
                        "central_gbp_m": num(v[2]),
                        "ci_low_gbp_m": min(num(v[3]), num(v[4])) if num(v[3]) is not None else None,
                        "ci_high_gbp_m": max(num(v[3]), num(v[4])) if num(v[3]) is not None else None})
    return out

industry = breakdown("COSTIND 2024_25", "industry")
region = breakdown("COSTREG - 2024_25", "region")

# COST01: detailed cost-type breakdown, 2024/25 (negatives = cost)
ws = wb["COST01- 2024_25"]
detail = []
for r in range(7, 22):
    detail.append({"cost_type": str(ws.cell(r, 2).value).replace("\n", " ").strip(),
                   "individuals_gbp_m": num(ws.cell(r, 5).value),
                   "employers_gbp_m": num(ws.cell(r, 7).value),
                   "government_gbp_m": num(ws.cell(r, 9).value),
                   "society_gbp_m": num(ws.cell(r, 10).value)})

def write_csv(name, data):
    with open(CLEAN / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0].keys()))
        w.writeheader(); w.writerows(data)

write_csv("incident_type_trend.csv", incident)
write_csv("cost_bearer_trend.csv", bearer)
write_csv("industry_2024_25.csv", industry)
write_csv("region_2024_25.csv", region)
write_csv("cost_type_detail_2024_25.csv", detail)

def get(data, year, label, field):
    return next(d for d in data if d["year"] == year and d[field] == label)

latest, base_year = "2024/25", "2019/20"
total = get(incident, latest, "Total costs of injury and ill health", "incident_type")
ill = get(incident, latest, "Ill health - All", "incident_type")
inj = get(incident, latest, "Injury- Fatalility and Non-fatal", "incident_type")
ill0 = get(incident, base_year, "Ill health - All", "incident_type")
inj0 = get(incident, base_year, "Injury- Fatalility and Non-fatal", "incident_type")
tot0 = get(incident, base_year, "Total costs of injury and ill health", "incident_type")
bearers = {b: get(bearer, latest, b, "cost_bearer")["central_gbp_m"]
           for b in ("Individuals", "Employers", "Government / taxpayer")}
bearer_total = get(bearer, latest, "Total costs to society", "cost_bearer")["central_gbp_m"]
human = next(d for d in detail if "Human" in d["cost_type"])
named_industry = sorted([d for d in industry if d["cost_due_to"] == "Ill health and injury"
                         and "not known" not in d["industry"]],
                        key=lambda d: -d["central_gbp_m"])
unknown_industry = next(d for d in industry if d["cost_due_to"] == "Ill health and injury"
                        and "not known" in d["industry"])
west_mids = next(d for d in region if d["cost_due_to"] == "Ill health and injury"
                 and d["region"] == "England- West Midlands")

kpis = {
    "period": "2024/25, 2025 prices, Great Britain",
    "total_gbp_m": total["central_gbp_m"],
    "total_ci_gbp_m": [total["ci_low_gbp_m"], total["ci_high_gbp_m"]],
    "ill_health_gbp_m": ill["central_gbp_m"],
    "ill_health_share_pct": round(100 * ill["central_gbp_m"] / total["central_gbp_m"], 1),
    "injury_gbp_m": inj["central_gbp_m"],
    "injury_share_pct": round(100 * inj["central_gbp_m"] / total["central_gbp_m"], 1),
    "ill_health_change_vs_2019_20_pct": round(100 * (ill["central_gbp_m"] / ill0["central_gbp_m"] - 1), 1),
    "injury_change_vs_2019_20_pct": round(100 * (inj["central_gbp_m"] / inj0["central_gbp_m"] - 1), 1),
    "total_change_vs_2019_20_pct": round(100 * (total["central_gbp_m"] / tot0["central_gbp_m"] - 1), 1),
    "ill_health_ci_overlap_2019_20": ill["ci_low_gbp_m"] <= ill0["ci_high_gbp_m"],
    "injury_ci_overlap_2019_20": inj["ci_high_gbp_m"] >= inj0["ci_low_gbp_m"],
    "total_ci_overlap_2019_20": total["ci_low_gbp_m"] <= tot0["ci_high_gbp_m"],
    "bearer_gbp_m": bearers,
    "bearer_share_pct": {k: round(100 * v / bearer_total, 1) for k, v in bearers.items()},
    "individuals_to_employers_ratio": round(bearers["Individuals"] / bearers["Employers"], 2),
    "human_costs_gbp_m": abs(human["society_gbp_m"]),
    "human_costs_share_pct": round(100 * abs(human["society_gbp_m"]) / total["central_gbp_m"], 1),
    "top_named_industry": named_industry[0],
    "second_named_industry": named_industry[1],
    "industry_not_known_gbp_m": unknown_industry["central_gbp_m"],
    "industry_not_known_share_pct": round(100 * unknown_industry["central_gbp_m"] / total["central_gbp_m"], 1),
    "west_midlands_gbp_m": west_mids["central_gbp_m"],
    "reconciliation_gbp_m": {
        "COST02_total": total["central_gbp_m"], "COST03_total": bearer_total,
        "COST01_total": abs(detail[-1]["society_gbp_m"])},
}
assert abs(sum(bearers.values()) - bearer_total) <= 2
assert abs(ill["central_gbp_m"] + inj["central_gbp_m"] - total["central_gbp_m"]) <= 1
(CLEAN / "kpis.json").write_text(json.dumps(kpis, indent=2))

# SQL cross-checks (see code/queries.sql)
con = sqlite3.connect(":memory:")
for name, data in [("incident", incident), ("bearer", bearer), ("industry", industry)]:
    cols = list(data[0].keys())
    con.execute(f"CREATE TABLE {name} ({', '.join(cols)})")
    con.executemany(f"INSERT INTO {name} VALUES ({','.join('?' * len(cols))})",
                    [[d[c] for c in cols] for d in data])
checks = {
    "sql_bearer_shares_2024_25": con.execute(
        "SELECT cost_bearer, central_gbp_m, ROUND(100.0*central_gbp_m/"
        "(SELECT central_gbp_m FROM bearer WHERE year='2024/25' AND cost_bearer='Total costs to society'),1) "
        "FROM bearer WHERE year='2024/25' AND cost_bearer != 'Total costs to society'").fetchall(),
    "sql_ill_vs_injury_2024_25": con.execute(
        "SELECT incident_type, central_gbp_m FROM incident WHERE year='2024/25' "
        "AND incident_type IN ('Ill health - All','Injury- Fatalility and Non-fatal')").fetchall(),
    "sql_top_industries": con.execute(
        "SELECT industry, central_gbp_m FROM industry WHERE cost_due_to='Ill health and injury' "
        "ORDER BY central_gbp_m DESC LIMIT 4").fetchall(),
}
(CLEAN / "sql_crosscheck.json").write_text(json.dumps(checks, indent=2, default=str))

manifest = {"source_url": "https://www.hse.gov.uk/statistics/assets/docs/costs_tables.xlsx",
            "downloaded": "2026-12-27", "file": RAW.name, "bytes": RAW.stat().st_size,
            "sha256": hashlib.sha256(RAW.read_bytes()).hexdigest(),
            "sheets_used": ["COST01- 2024_25", "COST02 - 2004_05-2024_25",
                            "COST03 - 2004_05-2024_25", "COSTIND 2024_25", "COSTREG - 2024_25"]}
(BASE / "data" / "raw" / "download-manifest.json").write_text(json.dumps(manifest, indent=2))
print(json.dumps(kpis, indent=2))
print(json.dumps(checks, indent=2, default=str))
