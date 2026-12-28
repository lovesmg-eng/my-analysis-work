"""Cancer Waiting Times analysis, England, October 2026 (provisional).

Source files are in data/raw (see download-manifest.json). Every figure in
data/clean and kpis.json is calculated here from the downloaded rows:
provider-based records only, England Total rows separated for reconciliation,
aggregate rows (ALL CANCERS / ALL ROUTES / ALL MODALITIES) never summed
together with their breakdowns.
"""
import json
import sqlite3
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data/raw/2026-27-Apr-Oct-Monthly-Combined-CSV-Provisional.csv"
CLEAN = BASE / "data/clean"
CLEAN.mkdir(parents=True, exist_ok=True)

STANDARDS = {"FDS": 0.80, "31D": 0.96, "62D": 0.85}
LABELS = {
    "FDS": "28-day Faster Diagnosis",
    "31D": "31-day decision to treat",
    "62D": "62-day referral to treatment",
}
# Aggregate-row definition for each standard (England and provider level)
AGG = {
    "FDS": ("ALL CANCERS", "ALL ROUTES", None),
    "31D": ("ALL CANCERS", "ALL STAGES", "ALL MODALITIES"),
    "62D": ("ALL CANCERS", "ALL ROUTES", "ALL MODALITIES"),
}


def agg_rows(df, std, org=None):
    cancer, route, modality = AGG[std]
    g = df[(df.Standard_or_Item == std) & (df.Cancer_Type == cancer)
           & (df.Referral_Route_or_Stage == route)]
    if modality:
        g = g[g.Treatment_Modality == modality]
    if org is not None:
        g = g[g.Org_Code == org]
    return g


def main():
    df = pd.read_csv(RAW, low_memory=False)
    df["Period"] = pd.to_datetime(df.Period, dayfirst=True)
    prov = df[df.Basis == "Provider"].copy()
    october = prov[prov.Period == "2026-10-01"].copy()
    kpis = {"rows_total": int(len(df)), "rows_provider": int(len(prov)),
            "periods": sorted(df.Period.dt.strftime("%Y-%m").unique())}

    # --- England headline KPIs, October 2026, calculated from counts ---
    england = []
    for std in ["FDS", "31D", "62D"]:
        r = agg_rows(october, std, org="Total").iloc[0]
        total, within, after = float(r.Total), float(r.Within), float(r.After)
        perf = within / total
        needed = max(0.0, STANDARDS[std] * total - within)
        england.append({
            "standard": std, "label": LABELS[std], "total": total,
            "within": within, "after": after, "performance_pct": perf * 100,
            "standard_pct": STANDARDS[std] * 100,
            "gap_pp": (perf - STANDARDS[std]) * 100,
            "extra_patients_to_standard": needed,
            "file_performance_pct": float(r.Performance) * 100,
        })
    eng = pd.DataFrame(england)
    eng.to_csv(CLEAN / "england_october_2026.csv", index=False)
    kpis["england_october"] = england

    # --- Reconciliation: provider rows sum to the England Total row ---
    recon = {}
    for std in ["FDS", "31D", "62D"]:
        providers = agg_rows(october, std)
        providers = providers[providers.Org_Code != "Total"]
        total_row = agg_rows(october, std, org="Total").iloc[0]
        recon[std] = {
            "providers": int(providers.Org_Code.nunique()),
            "provider_total": float(providers.Total.sum()),
            "england_total": float(total_row.Total),
            "difference": float(providers.Total.sum() - total_row.Total),
            "within_difference": float(providers.Within.sum() - total_row.Within),
        }
    kpis["reconciliation"] = recon

    # --- Monthly trend April to October 2026 (England) ---
    trend = []
    for std in ["FDS", "31D", "62D"]:
        g = agg_rows(prov, std, org="Total").sort_values("Period")
        for _, r in g.iterrows():
            trend.append({"month": r.Period.strftime("%Y-%m"), "standard": std,
                          "total": float(r.Total), "within": float(r.Within),
                          "after": float(r.After),
                          "performance_pct": float(r.Within) / float(r.Total) * 100})
    trend = pd.DataFrame(trend)
    trend.to_csv(CLEAN / "england_monthly_apr_oct_2026.csv", index=False)
    cum = trend.groupby("standard")[["total", "within", "after"]].sum()
    cum["performance_pct"] = cum.within / cum.total * 100
    kpis["cumulative_apr_oct"] = cum.reset_index().to_dict("records")
    for std in ["FDS", "31D", "62D"]:
        g = trend[trend.standard == std]
        kpis[f"trend_{std}"] = {
            "apr_pct": float(g.iloc[0].performance_pct),
            "oct_pct": float(g.iloc[-1].performance_pct),
            "best_month": g.loc[g.performance_pct.idxmax(), "month"],
            "best_pct": float(g.performance_pct.max()),
            "change_pp": float(g.iloc[-1].performance_pct - g.iloc[0].performance_pct),
        }

    # --- 62-day by cancer type, route and modality (England, October) ---
    def breakdown(std, cancer="ALL CANCERS", route="ALL ROUTES",
                  modality="ALL MODALITIES", vary="Cancer_Type"):
        g = october[(october.Basis == "Provider") & (october.Org_Code == "Total")
                    & (october.Standard_or_Item == std)]
        if vary != "Cancer_Type":
            g = g[g.Cancer_Type == cancer]
        if vary != "Referral_Route_or_Stage":
            g = g[g.Referral_Route_or_Stage == route]
        if vary != "Treatment_Modality" and modality:
            g = g[g.Treatment_Modality == modality]
        g = g.copy()
        g["performance_pct"] = g.Within / g.Total * 100
        g["breach_share_pct"] = g.After / g.After.sum() * 100
        cols = [vary, "Total", "Within", "After", "performance_pct",
                "breach_share_pct", "After_104_days"]
        return g[cols].sort_values("performance_pct")

    c62 = breakdown("62D")
    c62 = c62[c62.Cancer_Type != "ALL CANCERS"]
    # breach share must exclude the aggregate row from the denominator
    c62["breach_share_pct"] = c62.After / c62.After.sum() * 100
    c62.to_csv(CLEAN / "62d_by_cancer_type.csv", index=False)
    kpis["62d_cancer_worst"] = c62.head(5).to_dict("records")
    kpis["62d_cancer_best"] = c62.tail(3).to_dict("records")
    top_breach = c62.nlargest(4, "After")
    kpis["62d_top4_breach_types"] = top_breach.Cancer_Type.tolist()
    kpis["62d_top4_breach_share_pct"] = float(top_breach.After.sum() / c62.After.sum() * 100)
    kpis["62d_cancer_total_check"] = float(c62.Total.sum())

    routes = breakdown("62D", vary="Referral_Route_or_Stage")
    routes = routes[routes.Referral_Route_or_Stage != "ALL ROUTES"]
    routes["breach_share_pct"] = routes.After / routes.After.sum() * 100
    routes.to_csv(CLEAN / "62d_by_route.csv", index=False)
    kpis["62d_by_route"] = routes.to_dict("records")

    modalities = breakdown("62D", vary="Treatment_Modality")
    modalities = modalities[modalities.Treatment_Modality != "ALL MODALITIES"]
    modalities["breach_share_pct"] = modalities.After / modalities.After.sum() * 100
    modalities.to_csv(CLEAN / "62d_by_modality.csv", index=False)
    kpis["62d_by_modality"] = modalities.to_dict("records")

    m31 = breakdown("31D", route="ALL STAGES", vary="Treatment_Modality")
    m31 = m31[m31.Treatment_Modality != "ALL MODALITIES"]
    m31["breach_share_pct"] = m31.After / m31.After.sum() * 100
    m31.to_csv(CLEAN / "31d_by_modality.csv", index=False)
    kpis["31d_by_modality"] = m31.to_dict("records")

    # --- Faster Diagnosis by suspected cancer type ---
    fds = breakdown("FDS", modality=None)
    fds = fds[fds.Cancer_Type != "ALL CANCERS"].copy()
    fds["breach_share_pct"] = fds.After / fds.After.sum() * 100
    fds.to_csv(CLEAN / "fds_by_suspected_cancer.csv", index=False)
    kpis["fds_worst"] = fds.head(5).to_dict("records")
    kpis["fds_top_breach"] = fds.nlargest(3, "After").to_dict("records")
    kpis["fds_top3_breach_share_pct"] = float(
        fds.nlargest(3, "After").After.sum() / fds.After.sum() * 100)

    # --- Waiting-time bands, England October ---
    bands = {}
    r = agg_rows(october, "62D", org="Total").iloc[0]
    bands["62d"] = {c: float(r[c]) for c in
                    ["Within_31_days", "In_32_to_38_days", "In_39_to_48_days",
                     "In_49_to_62_days", "In_63_to_76_days", "In_77_to_90_days",
                     "In_91_to_104_days", "After_104_days"]}
    bands["62d_after_104_share_pct"] = bands["62d"]["After_104_days"] / float(r.Total) * 100
    bands["62d_after_104_share_of_breaches_pct"] = (
        bands["62d"]["After_104_days"] / float(r.After) * 100)
    r = agg_rows(october, "FDS", org="Total").iloc[0]
    bands["fds"] = {c: float(r[c]) for c in
                    ["Within_14_days", "In_15_to_28_days", "In_29_to_42_days",
                     "In_43_to_62_days", "After_62_days"]}
    bands["fds_after_62_share_pct"] = bands["fds"]["After_62_days"] / float(r.Total) * 100
    kpis["time_bands"] = bands

    # --- Provider spread, 62-day (providers treating 50+ in the month) ---
    providers = agg_rows(october, "62D")
    providers = providers[providers.Org_Code != "Total"].copy()
    providers["performance_pct"] = providers.Within / providers.Total * 100
    providers[["Org_Code", "Org_Name", "Parent_Org", "Total", "Within",
               "After", "performance_pct", "After_104_days"]].sort_values(
        "performance_pct").to_csv(CLEAN / "62d_by_provider.csv", index=False)
    big = providers[providers.Total >= 50]
    kpis["providers_62d"] = {
        "all_providers": int(len(providers)),
        "providers_50_plus": int(len(big)),
        "meeting_85": int((big.performance_pct >= 85).sum()),
        "meeting_80": int((big.performance_pct >= 80).sum()),
        "median_pct": float(big.performance_pct.median()),
        "q1_pct": float(big.performance_pct.quantile(0.25)),
        "q3_pct": float(big.performance_pct.quantile(0.75)),
        "worst": big.nsmallest(5, "performance_pct")[
            ["Org_Code", "Org_Name", "Parent_Org", "Total", "After",
             "performance_pct"]].to_dict("records"),
        "best": big.nlargest(5, "performance_pct")[
            ["Org_Code", "Org_Name", "Parent_Org", "Total", "After",
             "performance_pct"]].to_dict("records"),
    }
    worcs = providers[providers.Org_Name.str.contains("WORCESTERSHIRE", na=False)]
    kpis["worcestershire_62d"] = worcs[["Org_Code", "Org_Name", "Total", "Within",
                                        "After", "performance_pct"]].to_dict("records")

    # --- Regions (Parent_Org), 62-day and Faster Diagnosis ---
    for std, name in [("62D", "62d"), ("FDS", "fds")]:
        g = agg_rows(october, std)
        g = g[(g.Org_Code != "Total") & (g.Parent_Org != "England")]
        reg = g.groupby("Parent_Org")[["Total", "Within", "After"]].sum().reset_index()
        reg["performance_pct"] = reg.Within / reg.Total * 100
        reg = reg.sort_values("performance_pct")
        reg.to_csv(CLEAN / f"{name}_by_region.csv", index=False)
        kpis[f"{name}_by_region"] = reg.to_dict("records")

    # --- SQL cross-checks on the cleaned provider extract ---
    extract = october[october.Standard_or_Item.isin(["FDS", "31D", "62D"])][
        ["Org_Code", "Org_Name", "Parent_Org", "Standard_or_Item", "Cancer_Type",
         "Referral_Route_or_Stage", "Treatment_Modality", "Total", "Within", "After"]]
    extract.to_csv(CLEAN / "october_provider_extract.csv", index=False)
    con = sqlite3.connect(":memory:")
    extract.to_sql("october", con, index=False)
    sql = (BASE / "code/queries.sql").read_text()
    for i, stmt in enumerate([s.strip() for s in sql.split(";") if s.strip()], 1):
        pd.read_sql(stmt, con).to_csv(CLEAN / f"sql_check_{i}.csv", index=False)

    (CLEAN / "kpis.json").write_text(json.dumps(kpis, indent=1, default=str))
    print(json.dumps(kpis, indent=1, default=str))


if __name__ == "__main__":
    main()
