# Spread + sensitivity without the 'closest' snapshot rule (reviewer item 2).
# closest is the biased rule (rewards on-time predictions), so this checks what
# the headline looks like using only the two defensible rules: last_before, latest.
# Runs against the otp_specifications table already built by notebook 04.

import duckdb
from pathlib import Path
import pandas as pd

import os
PROJECT_ROOT = Path(os.environ.get('TRANSIT_KPI_ROOT', Path(__file__).resolve().parents[1]))
DB_PATH      = PROJECT_ROOT / 'data' / 'transit_kpi.duckdb'
con = duckdb.connect(str(DB_PATH))

# same reliable tier the paper reports on
BASE = "tier = 'ok' AND snapshot_rule <> 'closest'"

print('Distribution WITHOUT closest (last_before + latest only), by route:')
print(con.sql(f"""
    SELECT route_id,
           COUNT(*)                               AS n_specs,
           ROUND(MIN(otp_pct),1)                  AS min_otp,
           ROUND(QUANTILE_CONT(otp_pct,0.25),1)   AS q25,
           ROUND(MEDIAN(otp_pct),1)               AS median,
           ROUND(QUANTILE_CONT(otp_pct,0.75),1)   AS q75,
           ROUND(MAX(otp_pct),1)                  AS max_otp,
           ROUND(MAX(otp_pct)-MIN(otp_pct),1)     AS range_pp,
           ROUND(STDDEV(otp_pct),1)               AS sd
    FROM otp_specifications
    WHERE {BASE}
    GROUP BY route_id ORDER BY route_id
""").df().to_string(index=False))

# sensitivity decomposition, same method as notebook 04 cell 11, on the subset
dims = ['snapshot_rule','lateness_window','early_treatment',
        'stop_selection','time_of_day','delay_basis']
kept = con.sql(f"SELECT * FROM otp_specifications WHERE {BASE}").df()

rows = []
for d in dims:
    others = [x for x in dims if x != d] + ['route_id']
    rng = kept.groupby(others)['otp_pct'].agg(lambda s: s.max() - s.min())
    rows.append({'dimension': d,
                 'mean_range_pp':   round(rng.mean(), 2),
                 'median_range_pp': round(rng.median(), 2),
                 'max_range_pp':    round(rng.max(), 2)})
out = pd.DataFrame(rows).sort_values('mean_range_pp', ascending=False)

print('\nSensitivity by dimension, closest excluded (compare to Table 4):')
print(out.to_string(index=False))
print('\nNote: snapshot_rule now has only 2 levels, so its range is just'
      ' |last_before - latest| per combination. Watch whether lateness_window'
      ' overtakes it as the top dimension.')