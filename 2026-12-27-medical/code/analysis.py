"""NHS diagnostics (DM01) October 2026 - calculations from NHS England files.
Provider-by-test workbook + time-series workbook, downloaded 27 Dec 2026.
All findings computed here; published headlines not copied."""
import json, sqlite3, calendar
from pathlib import Path
import pandas as pd, numpy as np

BASE = Path(__file__).resolve().parent.parent
RAW, CLEAN = BASE/'data/raw', BASE/'data/clean'
CLEAN.mkdir(parents=True, exist_ok=True)
PROV = RAW/'Monthly-Diagnostics-Provider-October-2026_HHJF49-2.xls'
TS = RAW/'Monthly-Diagnostics-Timeseries-October-2026_HHJF49-1.xls'

# ---- Provider by Test: header row 14 (1-indexed), England Total row 15 ----
raw = pd.read_excel(PROV, sheet_name='Provider by Test', header=13)
raw = raw.loc[:, ~raw.columns.astype(str).str.startswith('Unnamed')]
raw.columns = [str(c).strip().replace('\n',' ') for c in raw.columns]
print('raw shape', raw.shape); print(list(raw.columns))
total_row = raw[raw['Provider Name'].astype(str).str.strip()=='Total'].iloc[0]
# exclude per-provider 'Total' test rows (would double-count the 15 tests)
df = raw[raw['Provider Code'].notna() & raw['Diagnostic Test Name'].notna()
         & (raw['Diagnostic Test Name'].astype(str).str.strip()!='Total')].copy()
for c in df.columns[6:]:
    df[c] = pd.to_numeric(df[c], errors='coerce')
df = df.rename(columns={'Total Waiting List':'waiting','Number waiting 6+ Weeks':'wait6',
    'Number waiting 13+ Weeks':'wait13','Planned tests / procedures':'act_planned',
    'Unscheduled tests / procedures':'act_unsched'})
wl_col = [c for c in df.columns if c.startswith('Waiting list tests')][0]
df = df.rename(columns={wl_col:'act_waitlist'})
bands = [c for c in df.columns if 'weeks' in c and c not in
         ('waiting','wait6','wait13') and 'Percentage' not in c]
print('band cols', bands)
print('rows', len(df), 'providers', df['Provider Code'].nunique(),
      'tests', df['Diagnostic Test Name'].nunique(), 'dupes', df.duplicated().sum())

k = {}
# reconciliation: provider rows sum to England Total row
for col, tcol in [('waiting','Total Waiting List'),('wait6','Number waiting 6+ Weeks'),
                  ('wait13','Number waiting 13+ Weeks')]:
    k[f'recon_{col}'] = int(df[col].sum() - float(total_row[tcol]))
k['waiting'] = int(df.waiting.sum()); k['wait6'] = int(df.wait6.sum()); k['wait13'] = int(df.wait13.sum())
k['pct6'] = round(100*k['wait6']/k['waiting'],2); k['pct13'] = round(100*k['wait13']/k['waiting'],2)
k['pct_within6'] = round(100-k['pct6'],2)
k['excess_over_1pct'] = int(k['wait6'] - 0.01*k['waiting'])
k['multiple_of_standard'] = round(k['pct6']/1.0,1)
for a in ['act_planned','act_unsched','act_waitlist']:
    k[a] = int(df[a].sum())
k['activity_total'] = k['act_planned']+k['act_unsched']+k['act_waitlist']
k['stock_flow_months'] = round(k['waiting']/k['act_waitlist'],2)  # list vs monthly waiting-list activity
k['wait6_vs_monthly_wl_activity'] = round(k['wait6']/k['act_waitlist'],3)

# timeband distribution + interpolated median / percentiles (13+ open-ended: cap at 26 for mean proxy only)
band_tot = df[bands].sum()
band_tot.to_csv(CLEAN/'timebands.csv', header=['waiting'])
cum = band_tot.cumsum()/band_tot.sum()
def pctile(p):
    i = int(np.searchsorted(cum.values, p)); prev = cum.values[i-1] if i else 0
    return round(i + (p-prev)/(cum.values[i]-prev),2)
k['median_weeks_interp'] = pctile(0.5); k['p75_weeks_interp'] = pctile(0.75); k['p90_weeks_interp'] = pctile(0.9)
k['share_under_2wk_pct'] = round(100*band_tot.iloc[:2].sum()/band_tot.sum(),1)
k['share_13plus_of_6plus_pct'] = round(100*k['wait13']/k['wait6'],1)

# ---- by test ----
bt = df.groupby('Diagnostic Test Name').agg(waiting=('waiting','sum'),wait6=('wait6','sum'),
    wait13=('wait13','sum'),act_waitlist=('act_waitlist','sum'),
    activity=('act_planned','sum')).reset_index()
bt['activity'] = bt.activity + df.groupby('Diagnostic Test Name')[['act_unsched','act_waitlist']].sum().sum(axis=1).values
bt['pct6'] = (100*bt.wait6/bt.waiting).round(1); bt['pct13'] = (100*bt.wait13/bt.waiting).round(1)
bt['share_of_wait6_pct'] = (100*bt.wait6/bt.wait6.sum()).round(1)
bt['share_of_list_pct'] = (100*bt.waiting/bt.waiting.sum()).round(1)
bt['stock_flow'] = (bt.waiting/bt.act_waitlist).round(2)
bt = bt.sort_values('pct6', ascending=False); bt.to_csv(CLEAN/'by_test.csv', index=False)
k['worst_test'] = bt.iloc[0]['Diagnostic Test Name']; k['worst_test_pct6'] = float(bt.iloc[0].pct6)
k['best_test'] = bt.iloc[-1]['Diagnostic Test Name']; k['best_test_pct6'] = float(bt.iloc[-1].pct6)
top3 = bt.nlargest(3,'wait6')
k['top3_wait6_share_pct'] = round(100*top3.wait6.sum()/k['wait6'],1)
k['top3_wait6_tests'] = ', '.join(top3['Diagnostic Test Name'])
k['tests_above_5pct'] = int((bt.pct6>5).sum()); k['n_tests'] = int(len(bt))

# ---- by region ----
rg = df.groupby('Regional Team Name').agg(waiting=('waiting','sum'),wait6=('wait6','sum'),
    wait13=('wait13','sum')).reset_index()
rg['pct6'] = (100*rg.wait6/rg.waiting).round(1)
rg = rg.sort_values('pct6', ascending=False); rg.to_csv(CLEAN/'by_region.csv', index=False)
k['worst_region'] = rg.iloc[0]['Regional Team Name']; k['worst_region_pct6'] = float(rg.iloc[0].pct6)
k['best_region'] = rg.iloc[-1]['Regional Team Name']; k['best_region_pct6'] = float(rg.iloc[-1].pct6)

# ---- by provider (min 5,000 waiting for rate extremes) ----
pv = df.groupby(['Provider Code','Provider Name','Regional Team Name']).agg(
    waiting=('waiting','sum'),wait6=('wait6','sum'),wait13=('wait13','sum')).reset_index()
pv['pct6'] = (100*pv.wait6/pv.waiting).round(1)
pv.to_csv(CLEAN/'by_provider.csv', index=False)
big = pv[pv.waiting>=5000].sort_values('pct6', ascending=False)
k['n_providers'] = int(len(pv)); k['providers_meeting_1pct'] = int((pv.pct6<=1).sum())
k['providers_meeting_1pct_min5000'] = int((big.pct6<=1).sum()); k['n_providers_min5000'] = int(len(big))
k['worst_provider'] = big.iloc[0]['Provider Name']; k['worst_provider_pct6'] = float(big.iloc[0].pct6)
k['worst_provider_waiting'] = int(big.iloc[0].waiting)
k['best_provider'] = big.iloc[-1]['Provider Name']; k['best_provider_pct6'] = float(big.iloc[-1].pct6)
k['median_provider_pct6'] = round(float(big.pct6.median()),1)
top10 = pv.nlargest(10,'wait6')
k['top10_providers_wait6_share_pct'] = round(100*top10.wait6.sum()/k['wait6'],1)

# ---- time series (England Total row) ----
def ts_total(sheet):
    d = pd.read_excel(TS, sheet_name=sheet, header=14)
    d = d.loc[:, ~d.columns.astype(str).str.startswith('Unnamed')]
    row = d[d.iloc[:,1].astype(str).str.strip()=='Total'].iloc[0]
    import datetime as _dt
    s = pd.Series({pd.Timestamp(c): pd.to_numeric(row[c], errors='coerce')
                   for c in d.columns[2:] if isinstance(c, _dt.datetime)}).dropna()
    return s.sort_index()
series = {name: ts_total(sheet) for name, sheet in
          [('waiting','Total Waiting List'),('activity','Total Activity'),
           ('wait6','6+ Week Waits'),('wait13','13+ Week Waits')]}
ts = pd.DataFrame(series); ts['pct6'] = 100*ts.wait6/ts.waiting
ts.loc['2023-01':].to_csv(CLEAN/'england_monthly_2023_2026.csv')
oct26, sep26, oct25 = ts.loc['2026-10-01'], ts.loc['2026-09-01'], ts.loc['2025-10-01']
for lbl, base in [('yoy',oct25),('mom',sep26)]:
    k[f'waiting_{lbl}_pct'] = round(100*(oct26.waiting/base.waiting-1),1)
    k[f'waiting_{lbl}_abs'] = int(oct26.waiting-base.waiting)
    k[f'wait6_{lbl}_pct'] = round(100*(oct26.wait6/base.wait6-1),1)
    k[f'pct6_{lbl}_pp'] = round(oct26.pct6-base.pct6,1)
    k[f'activity_{lbl}_pct'] = round(100*(oct26.activity/base.activity-1),1)
k['oct25_waiting'] = int(oct25.waiting); k['oct25_pct6'] = round(float(oct25.pct6),1)
k['sep26_waiting'] = int(sep26.waiting); k['sep26_pct6'] = round(float(sep26.pct6),1)
# weekday-adjusted activity YoY
wd = lambda y,m: sum(1 for d in range(1,calendar.monthrange(y,m)[1]+1)
                     if calendar.weekday(y,m,d)<5)
k['weekdays_oct26'], k['weekdays_oct25'] = wd(2026,10), wd(2025,10)
k['activity_per_weekday_yoy_pct'] = round(100*((oct26.activity/k['weekdays_oct26'])/
                                               (oct25.activity/k['weekdays_oct25'])-1),1)
# ranks since Jan 2023 / pre-pandemic Feb 2020
recent = ts.loc['2023-01':'2026-10']
k['pct6_rank_since_2023'] = int((recent.pct6>oct26.pct6).sum()+1); k['months_since_2023'] = int(len(recent))
k['feb20_waiting'] = int(ts.loc['2020-02-01'].waiting); k['feb20_pct6'] = round(float(ts.loc['2020-02-01'].pct6),1)
k['waiting_vs_feb20_pct'] = round(100*(oct26.waiting/ts.loc['2020-02-01'].waiting-1),1)
k['ts_recon_waiting'] = int(oct26.waiting - k['waiting'])
k['ts_recon_activity'] = int(oct26.activity - k['activity_total'])

# ---- SQL cross-checks ----
con = sqlite3.connect(':memory:'); df.to_sql('dm01', con, index=False)
checks = {
 'sql_check_1_totals': "SELECT COUNT(*) rows_, SUM(waiting) waiting, SUM(wait6) wait6, "
   "ROUND(100.0*SUM(wait6)/SUM(waiting),2) pct6 FROM dm01",
 'sql_check_2_worst_tests': 'SELECT "Diagnostic Test Name" test, SUM(waiting) waiting, '
   'ROUND(100.0*SUM(wait6)/SUM(waiting),1) pct6 FROM dm01 GROUP BY 1 ORDER BY pct6 DESC LIMIT 5',
 'sql_check_3_regions': 'SELECT "Regional Team Name" region, SUM(waiting) waiting, '
   'ROUND(100.0*SUM(wait6)/SUM(waiting),1) pct6 FROM dm01 GROUP BY 1 ORDER BY pct6 DESC',
}
for name, q in checks.items():
    pd.read_sql(q, con).to_csv(CLEAN/f'{name}.csv', index=False)

json.dump(k, open(CLEAN/'kpis.json','w'), indent=1, default=str)
print(json.dumps(k, indent=1, default=str)); print(bt.to_string()); print(rg.to_string())
print(big.head(3).to_string()); print(big.tail(3).to_string())
