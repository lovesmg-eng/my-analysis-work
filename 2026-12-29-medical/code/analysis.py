"""Acute discharge delays analysis, England, November 2026.

Source files are in data/raw (see download-manifest.json). Every figure in
data/clean and kpis.json is calculated here from the downloaded rows.
National, region, ICB and provider rows are kept separate and never summed
together. Pathway totals are used as published; sub-pathways are not added
to their totals. Delay-reason weekly snapshot values are daily averages
over the month as published in the file.
"""
import json
import re
import sqlite3
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data/raw"
CLEAN = BASE / "data/clean"
CLEAN.mkdir(parents=True, exist_ok=True)

NOV = RAW / "Daily-discharge-sitrep-monthly-data-webfile-8-CSV-nov26.csv"
OCT = RAW / "Daily-discharge-sitrep-monthly-data-webfile-7-CSV-oct26.csv"
TS = RAW / "Daily-discharge-sitrep-timeseries-data-webfile-April2021-November2026.xlsx"


def load(path, month):
    df = pd.read_csv(path, encoding="cp1252", dtype=str, low_memory=False)
    df["month"] = month
    df["date"] = pd.to_datetime(df["Period"], format="%d/%m/%Y", errors="coerce")
    df["value"] = pd.to_numeric(df["Value"], errors="coerce")
    return df


def nat(df, group, metric_contains=None):
    g = df[(df.Level == "National") & (df["Metric Group"] == group)]
    if metric_contains:
        g = g[g.Metric.str.contains(metric_contains, case=False, na=False)]
    return g


def main():
    nov, oct_ = load(NOV, "2026-11"), load(OCT, "2026-10")
    both = pd.concat([oct_, nov], ignore_index=True)
    kpis = {"rows_nov": int(len(nov)), "rows_oct": int(len(oct_)),
            "non_numeric_nov": int(nov.value.isna().sum()),
            "providers_nov": int(nov[nov.Level == "PROVIDER"]["Org Code"].nunique())}

    # --- Daily flow: NCTR, discharged, remaining (national, daily rows) ---
    flow = {}
    for label, df in [("nov", nov), ("oct", oct_)]:
        rows = {}
        for group, key in [("NCTR", "nctr"), ("Discharges", "discharged"),
                           ("NCTR not discharged", "remaining")]:
            s = nat(df, group).sort_values("date")
            rows[key] = s
        daily = pd.DataFrame({
            "date": rows["nctr"].date.values,
            "nctr": rows["nctr"].value.values,
            "discharged": rows["discharged"].value.values,
            "remaining": rows["remaining"].value.values})
        daily["remaining_share"] = daily.remaining / daily.nctr
        daily["weekday"] = daily.date.dt.day_name()
        daily["weekend"] = daily.date.dt.dayofweek >= 5
        daily.to_csv(CLEAN / f"daily_flow_{label}2026.csv", index=False)
        flow[label] = daily
        kpis[label] = {
            "days": int(len(daily)),
            "nctr_mean": round(daily.nctr.mean(), 1),
            "discharged_mean": round(daily.discharged.mean(), 1),
            "remaining_mean": round(daily.remaining.mean(), 1),
            "remaining_min": int(daily.remaining.min()),
            "remaining_max": int(daily.remaining.max()),
            "remaining_share": round(daily.remaining.sum() / daily.nctr.sum(), 4),
            "check_nctr_equals_dis_plus_rem": bool(
                (daily.nctr == daily.discharged + daily.remaining).all()),
            "discharged_weekday_mean": round(daily[~daily.weekend].discharged.mean(), 1),
            "discharged_weekend_mean": round(daily[daily.weekend].discharged.mean(), 1),
            "remaining_weekday_mean": round(daily[~daily.weekend].remaining.mean(), 1),
            "remaining_weekend_mean": round(daily[daily.weekend].remaining.mean(), 1),
        }
    kpis["remaining_change_oct_to_nov_pct"] = round(
        100 * (kpis["nov"]["remaining_mean"] / kpis["oct"]["remaining_mean"] - 1), 2)
    kpis["weekend_discharge_gap_pct"] = round(100 * (
        kpis["nov"]["discharged_weekend_mean"] / kpis["nov"]["discharged_weekday_mean"] - 1), 1)

    # --- Pathways: patients delayed, days delayed, average delay ---
    pathways = []
    for label, df in [("2026-10", oct_), ("2026-11", nov)]:
        for p in ["All pathways Total", "Pathway 0 Total", "Pathway 1 Total",
                  "Pathway 2 Total", "Pathway 3 Total"]:
            def val(group):
                g = df[(df.Level == "National") & (df["Metric Group"] == group)
                       & (df.Metric == p)]
                return float(g.value.iloc[0])
            pathways.append({"month": label, "pathway": p,
                             "patients_delayed": val("Patients delayed"),
                             "days_delayed": val("Days delayed"),
                             "avg_delay_published": val("Average delay")})
    pw = pd.DataFrame(pathways)
    for m in pw.month.unique():
        tot_p = pw[(pw.month == m) & (pw.pathway == "All pathways Total")].patients_delayed.iloc[0]
        tot_d = pw[(pw.month == m) & (pw.pathway == "All pathways Total")].days_delayed.iloc[0]
        pw.loc[pw.month == m, "patient_share"] = pw[pw.month == m].patients_delayed / tot_p
        pw.loc[pw.month == m, "day_share"] = pw[pw.month == m].days_delayed / tot_d
    pw["avg_delay_calculated"] = pw.days_delayed / pw.patients_delayed
    pw.to_csv(CLEAN / "pathways.csv", index=False)
    nov_pw = pw[pw.month == "2026-11"].set_index("pathway")
    kpis["pathways_nov"] = {
        p: {"patients": int(nov_pw.loc[p].patients_delayed),
            "days": int(nov_pw.loc[p].days_delayed),
            "avg_days": round(float(nov_pw.loc[p].avg_delay_calculated), 2),
            "patient_share": round(float(nov_pw.loc[p].patient_share), 4),
            "day_share": round(float(nov_pw.loc[p].day_share), 4)}
        for p in nov_pw.index}
    # New care home sub-pathway (longest average)
    sub = nov[(nov.Level == "National") & (nov["Metric Group"] == "Average delay")
              & nov.Metric.str.contains("new admission$", na=False)]
    kpis["new_care_home_avg_delay"] = float(sub.value.iloc[0])

    # --- Delay reasons, LOS 7+ weekly snapshot (daily averages) ---
    reasons = nat(nov, "Delay reason LOS 7+")[["Metric", "value"]].copy()
    reasons.columns = ["reason", "patients_daily_avg"]
    clean_reason = reasons.reason.str.replace("\u00a0", " ", regex=False)
    reasons["category"] = clean_reason.str.split(r"\s[–-]\s|\s–\s|–\s", n=1).str[0].str.strip()
    reasons["category"] = reasons.category.str.replace(
        "Care transfer hub process– Awaiting necessary referrals by care transfer hub",
        "Care transfer hub process")
    reasons["share"] = reasons.patients_daily_avg / reasons.patients_daily_avg.sum()
    reasons = reasons.sort_values("patients_daily_avg", ascending=False)
    reasons.to_csv(CLEAN / "delay_reasons_los7_nov2026.csv", index=False)
    cats = reasons.groupby("category").patients_daily_avg.sum().sort_values(ascending=False)
    cats = (cats / cats.sum()).rename("share").reset_index()
    cats.to_csv(CLEAN / "delay_reason_categories_los7_nov2026.csv", index=False)
    kpis["delay_reasons_total_daily_avg"] = round(float(reasons.patients_daily_avg.sum()), 1)
    kpis["delay_reason_categories"] = {r.category: round(float(r.share), 4)
                                       for r in cats.itertuples()}
    kpis["top_reasons"] = [{"reason": r.reason, "daily_avg": float(r.patients_daily_avg),
                            "share": round(float(r.share), 4)}
                           for r in reasons.head(6).itertuples()]

    # --- Cost of delayed bed days (as published in the file) ---
    costs = nat(nov, "Delay reason LOS 7+ Costs").set_index("Metric").value
    total_cost = float(costs["Total cost of delayed bed days in the month"])
    total_days = float(costs["Total number of delayed bed days in the month"])
    kpis["delayed_bed_days_nov"] = int(total_days)
    kpis["delayed_bed_day_cost_gbp"] = int(total_cost)
    kpis["implied_cost_per_day_gbp"] = round(total_cost / total_days, 2)
    oct_costs = nat(oct_, "Delay reason LOS 7+ Costs").set_index("Metric").value
    kpis["delayed_bed_days_oct"] = int(oct_costs["Total number of delayed bed days in the month"])
    kpis["delayed_bed_day_cost_oct_gbp"] = int(oct_costs["Total cost of delayed bed days in the month"])

    # --- Additional bed days, weekly snapshot ---
    abd = nat(nov, "Additional bed days lost")
    kpis["additional_bed_days"] = {
        m: {"snapshots": int(len(g)), "mean": round(float(g.value.mean()), 1),
            "latest": float(g.sort_values("date").value.iloc[-1])}
        for m, g in abd.groupby("Metric")}

    # --- Regions: remaining share of NCTR, November daily means ---
    reg_rows = []
    for region, g in nov[nov.Level == "Region"].groupby("Region"):
        def mean_of(group):
            return g[g["Metric Group"] == group].value.mean()
        reg_rows.append({"region": region.title(), "nctr_mean": mean_of("NCTR"),
                         "discharged_mean": mean_of("Discharges"),
                         "remaining_mean": mean_of("NCTR not discharged")})
    reg = pd.DataFrame(reg_rows)
    reg["remaining_share"] = reg.remaining_mean / reg.nctr_mean
    reg = reg.sort_values("remaining_share", ascending=False)
    reg.to_csv(CLEAN / "regions_nov2026.csv", index=False)
    kpis["regions"] = reg.round(4).to_dict("records")

    # --- Providers: remaining share, minimum daily NCTR volume 100 ---
    prov_rows = []
    for (code, name, region), g in nov[nov.Level == "PROVIDER"].groupby(
            ["Org Code", "Org Name", "Region"]):
        def mean_of(group):
            s = g[g["Metric Group"] == group].value
            return s.mean() if len(s) else None
        nctr_m, rem_m = mean_of("NCTR"), mean_of("NCTR not discharged")
        if nctr_m and rem_m is not None:
            prov_rows.append({"org_code": code, "org_name": name.title(),
                              "region": region.title(), "nctr_mean": nctr_m,
                              "remaining_mean": rem_m,
                              "remaining_share": rem_m / nctr_m})
    prov = pd.DataFrame(prov_rows).sort_values("remaining_share", ascending=False)
    prov.to_csv(CLEAN / "providers_nov2026.csv", index=False)
    big = prov[prov.nctr_mean >= 100]
    kpis["providers_total"] = int(len(prov))
    kpis["providers_nctr100plus"] = int(len(big))
    kpis["provider_remaining_share_median"] = round(float(big.remaining_share.median()), 4)
    kpis["provider_remaining_share_p10"] = round(float(big.remaining_share.quantile(0.10)), 4)
    kpis["provider_remaining_share_p90"] = round(float(big.remaining_share.quantile(0.90)), 4)
    kpis["providers_highest_remaining_share"] = big.head(5).round(4).to_dict("records")
    kpis["providers_lowest_remaining_share"] = big.tail(5).round(4).to_dict("records")
    # Reconciliation: provider remaining sum vs national, daily mean
    kpis["provider_remaining_sum_mean"] = round(float(prov.remaining_mean.sum()), 1)

    # --- National timeseries: monthly remaining mean, Nov 2025 vs Nov 2026 ---
    ts = pd.read_excel(TS, sheet_name="Daily Series", header=4)
    ts.columns = [str(c).strip() for c in ts.columns]
    date_col = ts.columns[1]
    rem_col = [c for c in ts.columns if "remaining in hospital" in c][0]
    ts = ts[[date_col, rem_col]].copy()
    ts.columns = ["date", "remaining"]
    ts["date"] = pd.to_datetime(ts.date, errors="coerce")
    ts["remaining"] = pd.to_numeric(ts.remaining, errors="coerce")
    ts = ts.dropna().sort_values("date")
    monthly = ts.groupby(ts.date.dt.to_period("M")).remaining.agg(["mean", "count"])
    monthly.index = monthly.index.astype(str)
    monthly.to_csv(CLEAN / "timeseries_monthly_remaining.csv")
    kpis["timeseries"] = {
        "nov2025_remaining_mean": round(float(monthly.loc["2025-11", "mean"]), 1),
        "nov2026_remaining_mean": round(float(monthly.loc["2026-11", "mean"]), 1),
        "oct2026_remaining_mean": round(float(monthly.loc["2026-10", "mean"]), 1),
        "recent_months": {m: round(float(monthly.loc[m, "mean"]), 1)
                          for m in monthly.index[-14:] if m >= "2025-10"},
    }
    kpis["timeseries"]["nov_yoy_pct"] = round(100 * (
        kpis["timeseries"]["nov2026_remaining_mean"]
        / kpis["timeseries"]["nov2025_remaining_mean"] - 1), 2)

    # --- SQL cross-checks on the cleaned November rows ---
    con = sqlite3.connect(":memory:")
    nov_sql = nov[["Level", "Region", "Org Code", "Org Name", "Metric",
                   "Metric Group", "value"]].copy()
    nov_sql.columns = ["level", "region", "org_code", "org_name", "metric",
                       "metric_group", "value"]
    nov_sql.to_sql("sitrep", con, index=False)
    queries = Path(__file__).with_name("queries.sql").read_text()
    for i, q in enumerate([s.strip() for s in queries.split(";") if s.strip()], 1):
        pd.read_sql(q, con).to_csv(CLEAN / f"sql_check_{i}.csv", index=False)

    (CLEAN / "kpis.json").write_text(json.dumps(kpis, indent=1, default=str))
    print(json.dumps(kpis, indent=1, default=str))


if __name__ == "__main__":
    main()
