"""NHS Talking Therapies, England, October 2026.

Reads the NHS England Digital Monthly Activity Data File and the Monthly
Time Series for Key Measures, cleans them, reconciles England totals
against ICB sums, calculates KPIs, and writes cleaned tables plus
kpis.json. SQL cross-checks run against the cleaned ICB table.
"""
import hashlib
import json
import sqlite3
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw"
CLEAN = BASE / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

ACTIVITY = RAW / "nhstalkingtherapies_month_oct_2026_activity_performance.csv"
TIMESERIES = RAW / "nhstalkingtherapies_time_series_oct_2025_oct_2026_key_measures.csv"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(path, value_col):
    df = pd.read_csv(path, low_memory=False)
    df["value"] = pd.to_numeric(df[value_col], errors="coerce")
    return df


act = load(ACTIVITY, "MEASURE_VALUE_SUPPRESSED")
ts = load(TIMESERIES, "MEASURE_VALUE")

# --- England measures, October 2026 -------------------------------------
eng = act[act.GROUP_TYPE == "England"].set_index("MEASURE_NAME")["value"]
E = lambda name: float(eng[name])

# --- Reconciliation: ICB sums (rounded to nearest 5) vs England ---------
icb_raw = act[act.GROUP_TYPE == "ICB"]
recon = {}
for measure in ["Count_ReferralsReceived", "Count_FinishedCourseTreatment",
                "Count_ReliableRecovery", "Count_EndedReferrals"]:
    icb_sum = float(icb_raw.loc[icb_raw.MEASURE_NAME == measure, "value"].sum())
    recon[measure] = {"england": E(measure), "icb_sum_rounded": icb_sum,
                      "difference": icb_sum - E(measure)}

# --- Referral sources -----------------------------------------------------
sources = {
    "Self referral": E("Count_SelfReferrals"),
    "GP": E("Count_GPReferrals"),
    "Other / not stated route": E("Count_OtherReferrals"),
    "Other primary care": E("Count_OtherPrimaryCareReferrals"),
    "Secondary care": E("Count_SecondaryCareReferrals"),
    "Internal / Talking Therapies": E("Count_InternalReferrals") + E("Count_NHSTalkingTherapiesReferrals"),
}
referrals = E("Count_ReferralsReceived")
source_table = pd.DataFrame(
    [{"source": k, "referrals": v, "share_pct": 100 * v / referrals}
     for k, v in sources.items()]).sort_values("referrals", ascending=False)
source_table["other_routes_residual"] = referrals - source_table.referrals.sum()

# --- The funnel: referrals that ended in October --------------------------
ended = E("Count_EndedReferrals")
funnel = pd.DataFrame([
    {"stage": "Ended, not seen", "count": E("Count_EndedNotSeen")},
    {"stage": "Ended after one treatment", "count": E("Count_EndedTreatedOnce")},
    {"stage": "Finished a course of treatment", "count": E("Count_FinishedCourseTreatment")},
])
funnel["share_of_ended_pct"] = 100 * funnel["count"] / ended
funnel_residual = ended - funnel["count"].sum()  # seen, not treated / other endings

# --- Waiting: first contact looks fine, second treatment does not ---------
finished = E("Count_FinishedCourseTreatment")
waiting = {
    "accessed_within_6_weeks_pct": 100 * E("Count_AccessingServices6WeeksFinishedCourseTreatment") / finished,
    "accessed_within_18_weeks_pct": 100 * E("Count_AccessingServices18WeeksFinishedCourseTreatment") / finished,
    "mean_wait_days_finished": E("Mean_WaitFinishedCourseTreatment"),
    "median_wait_days_finished": E("Median_WaitFinishedCourseTreatment"),
    "second_treatment_over_28_days_pct": E("Percentage_FirstToSecondTreatmentOver28days"),
    "second_treatment_over_90_days_pct": E("Percentage_FirstToSecondTreatmentOver90days"),
    "second_treatment_over_90_days_count": E("Count_FirstToSecondTreatmentOver90days"),
    "mean_days_between_treatments": E("Mean_DaysWaitedBetweenTreatments"),
    "high_intensity_mean_wait_days": E("Mean_Wait_AssessmentDate_HighIntensityFirstDate"),
    "low_intensity_mean_wait_days": E("Mean_Wait_AssessmentDate_LowIntensityFirstDate"),
    "step_up_mean_wait_days": E("Mean_Wait_StepUp_LastLowIntensity_FirstHighIntensity"),
    "step_up_within_28_days_pct": E("Percentage_StepUp_LastLowIntensity_FirstHighIntensity28days"),
    "waiting_for_assessment": E("Count_WaitingForAssessment"),
    "waiting_for_assessment_over_90_days": E("Count_WaitingForAssessmentOver90days"),
    "waiting_for_treatment": E("Count_WaitingForTreatment"),
    "waiting_for_treatment_over_18_weeks": E("Count_WaitingForTreatmentOver18weeks"),
    "open_no_activity_over_120_days": E("Count_OpenReferralNoActivityOver120days"),
}

# --- Appointments: attendance and mode ------------------------------------
appts = E("Count_Appointments")
appt_table = pd.DataFrame([
    {"status": "Attended", "count": E("Count_ApptsAttended")},
    {"status": "Cancelled by patient", "count": E("Count_ApptsCancelledPatient")},
    {"status": "Did not attend", "count": E("Count_ApptsDNA")},
    {"status": "Cancelled by provider", "count": E("Count_ApptsCancelledProvider")},
])
appt_table["share_pct"] = 100 * appt_table["count"] / appts
mode_table = pd.DataFrame([
    {"mode": "Telephone", "count": E("Count_TelephoneAppts")},
    {"mode": "Video consultation", "count": E("Count_ConsMediumVideoConsultAppts")},
    {"mode": "Face to face", "count": E("Count_FacetoFaceAppts")},
    {"mode": "Other / unknown", "count": E("Count_ConsMediumOtherAppts") + E("Count_ConsMediumUnknownAppts")
     + E("Count_EmailAppts") + E("Count_SMSAppts") + E("Count_InstantMessagingAppts")},
])
mode_table["share_pct"] = 100 * mode_table["count"] / mode_table["count"].sum()

# --- Outcomes --------------------------------------------------------------
at_caseness = finished - E("Count_NotAtCaseness")
outcomes = {
    "finished_course": finished,
    "mean_sessions": E("Mean_ApptsFinishedCourseTreatment"),
    "median_sessions": E("Median_ApptsFinishedCourseTreatment"),
    "reliable_recovery_count": E("Count_ReliableRecovery"),
    "reliable_recovery_pct": 100 * E("Count_ReliableRecovery") / at_caseness,
    "reliable_improvement_pct": 100 * E("Count_ReliableImprovement") / finished,
    "reliable_deterioration_pct": E("Percentage_ReliableDeterioration"),
    "no_reliable_change_count": E("Count_NoReliableChange"),
    "recovery_target_pct": 51.0,
    "extra_recoveries_needed_for_target": round(0.51 * at_caseness - E("Count_ReliableRecovery")),
    "ethnicity_reliable_recovery_pct": {
        "White": E("Percentage_ReliableRecovery_EthnicGroupWhite"),
        "Black or Black British": E("Percentage_ReliableRecovery_EthnicGroupBlackOrBlackBritish"),
        "Mixed": E("Percentage_ReliableRecovery_EthnicGroupMixed"),
        "Asian or Asian British": E("Percentage_ReliableRecovery_EthnicGroupAsianOrAsianBritish"),
        "Other": E("Percentage_ReliableRecovery_EthnicGroupOther"),
    },
}

# --- ICB variation (36 ICBs; Unknown excluded) ------------------------------
icb_measures = ["Count_ReferralsReceived", "Count_FinishedCourseTreatment",
                "Count_ReliableRecovery", "Count_NotAtCaseness",
                "Percentage_ReliableRecovery", "Percentage_ReliableImprovement",
                "Percentage_AccessingServices6WeeksFinishedCourseTreatment",
                "Count_EndedReferrals", "Count_EndedNotSeen",
                "Mean_ApptsFinishedCourseTreatment", "Count_WaitingForTreatment",
                "Count_WaitingForTreatmentOver18weeks"]
icb = (icb_raw[icb_raw.MEASURE_NAME.isin(icb_measures)]
       .pivot_table(index=["ORG_CODE1", "ORG_NAME1"], columns="MEASURE_NAME",
                    values="value", aggfunc="first").reset_index())
icb = icb[icb.ORG_CODE1 != "InvalidCode"].copy()
icb["icb_short"] = (icb.ORG_NAME1.str.replace("NHS ", "", regex=False)
                    .str.replace(" INTEGRATED CARE BOARD", "", regex=False).str.title()
                    .str.replace("And", "and").str.replace("Of", "of"))
icb["not_seen_share_pct"] = 100 * icb.Count_EndedNotSeen / icb.Count_EndedReferrals
icb["finished_share_of_ended_pct"] = 100 * icb.Count_FinishedCourseTreatment / icb.Count_EndedReferrals
icb = icb.sort_values("Percentage_ReliableRecovery")
icb.to_csv(CLEAN / "icb_oct_2026.csv", index=False)

icb_summary = {
    "n_icbs": int(len(icb)),
    "recovery_min": float(icb.Percentage_ReliableRecovery.min()),
    "recovery_max": float(icb.Percentage_ReliableRecovery.max()),
    "recovery_median": float(icb.Percentage_ReliableRecovery.median()),
    "recovery_lowest_icb": icb.iloc[0].icb_short,
    "recovery_highest_icbs": icb[icb.Percentage_ReliableRecovery == icb.Percentage_ReliableRecovery.max()].icb_short.tolist(),
    "icbs_meeting_recovery_target_51": int((icb.Percentage_ReliableRecovery >= 51).sum()),
    "six_week_min": float(icb.Percentage_AccessingServices6WeeksFinishedCourseTreatment.min()),
    "six_week_max": float(icb.Percentage_AccessingServices6WeeksFinishedCourseTreatment.max()),
    "six_week_lowest_icb": icb.loc[icb.Percentage_AccessingServices6WeeksFinishedCourseTreatment.idxmin(), "icb_short"],
    "icbs_meeting_six_week_standard_75": int((icb.Percentage_AccessingServices6WeeksFinishedCourseTreatment >= 75).sum()),
    "herefordshire_worcestershire": icb[icb.ORG_CODE1 == "QGH"].iloc[0][
        ["Count_ReferralsReceived", "Percentage_ReliableRecovery",
         "Percentage_AccessingServices6WeeksFinishedCourseTreatment",
         "Percentage_ReliableImprovement", "Mean_ApptsFinishedCourseTreatment",
         "not_seen_share_pct"]].to_dict(),
}

# --- Time series, England, Oct 2025 to Oct 2026 -----------------------------
ts_eng = ts[ts.GROUP_TYPE == "England"]
series = (ts_eng.pivot_table(index="REPORTING_PERIOD_START", columns="MEASURE_NAME",
                             values="value", aggfunc="first").reset_index())
series.to_csv(CLEAN / "england_time_series_oct2025_oct2026.csv", index=False)
first, last = series.iloc[0], series.iloc[-1]
trend = {
    "six_week_oct_2025": float(first.Percentage_AccessingServices6WeeksFinishedCourseTreatment),
    "six_week_oct_2026": float(last.Percentage_AccessingServices6WeeksFinishedCourseTreatment),
    "reliable_recovery_oct_2025": float(first.Percentage_ReliableRecovery),
    "reliable_recovery_oct_2026": float(last.Percentage_ReliableRecovery),
    "referrals_oct_2025": float(first.Count_ReferralsReceived),
    "referrals_oct_2026": float(last.Count_ReferralsReceived),
    "finished_oct_2025": float(first.Count_FinishedCourseTreatment),
    "finished_oct_2026": float(last.Count_FinishedCourseTreatment),
}

# --- Save cleaned tables ----------------------------------------------------
source_table.to_csv(CLEAN / "referral_sources_oct_2026.csv", index=False)
funnel.to_csv(CLEAN / "ended_referrals_funnel_oct_2026.csv", index=False)
appt_table.to_csv(CLEAN / "appointment_status_oct_2026.csv", index=False)
mode_table.to_csv(CLEAN / "appointment_mode_oct_2026.csv", index=False)
pd.DataFrame([{"measure": k, "value": v} for k, v in waiting.items()]).to_csv(
    CLEAN / "waiting_measures_oct_2026.csv", index=False)

# --- SQL cross-checks on the cleaned ICB table ------------------------------
con = sqlite3.connect(":memory:")
icb.to_sql("icb", con, index=False)
queries = {
    "sql_check_1_icb_totals": """
        SELECT COUNT(*) AS icbs, SUM(Count_ReferralsReceived) AS referrals,
               SUM(Count_FinishedCourseTreatment) AS finished,
               SUM(Count_ReliableRecovery) AS reliable_recoveries
        FROM icb""",
    "sql_check_2_targets": """
        SELECT SUM(CASE WHEN Percentage_ReliableRecovery >= 51 THEN 1 ELSE 0 END) AS icbs_at_recovery_target,
               SUM(CASE WHEN Percentage_AccessingServices6WeeksFinishedCourseTreatment >= 75 THEN 1 ELSE 0 END) AS icbs_at_six_week_standard,
               MIN(Percentage_ReliableRecovery) AS recovery_min,
               MAX(Percentage_ReliableRecovery) AS recovery_max
        FROM icb""",
    "sql_check_3_local": """
        SELECT icb_short, Count_ReferralsReceived, Percentage_ReliableRecovery,
               Percentage_AccessingServices6WeeksFinishedCourseTreatment,
               ROUND(not_seen_share_pct, 1) AS not_seen_share_pct
        FROM icb WHERE ORG_CODE1 IN ('QGH', 'QHL', 'QUA')""",
}
for name, sql in queries.items():
    pd.read_sql(sql, con).to_csv(CLEAN / f"{name}.csv", index=False)

kpis = {
    "period": "October 2026",
    "referrals_received": referrals,
    "accessed_services": E("Count_AccessingServices"),
    "ended_referrals": ended,
    "funnel_residual_seen_not_treated": funnel_residual,
    "appointments": appts,
    "reconciliation_icb_vs_england": recon,
    "waiting": waiting,
    "outcomes": outcomes,
    "icb": icb_summary,
    "trend": trend,
    "raw_rows_activity": int(len(act)),
    "raw_rows_timeseries": int(len(ts)),
    "measures_in_activity_file": int(act.MEASURE_NAME.nunique()),
}
with open(CLEAN / "kpis.json", "w") as fh:
    json.dump(kpis, fh, indent=2, default=float)

manifest = {
    "downloaded": "2026-12-31",
    "publication": "NHS Talking Therapies Monthly Statistics Including Employment Advisors, Performance October 2026",
    "publication_date": "2026-12-10",
    "publication_url": "https://digital.nhs.uk/data-and-information/publications/statistical/nhs-talking-therapies-monthly-statistics-including-employment-advisors/performance-october-2026",
    "files": [
        {"file": ACTIVITY.name, "sha256": sha256(ACTIVITY), "bytes": ACTIVITY.stat().st_size,
         "url": "https://files.digital.nhs.uk/64/6911EE/nhstalkingtherapies_month_oct_2026_activity_performance.csv"},
        {"file": TIMESERIES.name, "sha256": sha256(TIMESERIES), "bytes": TIMESERIES.stat().st_size,
         "url": "https://files.digital.nhs.uk/FE/9249B3/nhstalkingtherapies_time_series_oct_2025_oct_2026_key_measures.csv"},
    ],
}
with open(RAW / "download-manifest.json", "w") as fh:
    json.dump(manifest, fh, indent=2)

print(json.dumps(kpis, indent=2, default=float))
