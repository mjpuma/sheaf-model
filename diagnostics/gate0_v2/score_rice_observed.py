"""Compare rice runs with the observed Thai 5% price (World Bank CMO, CPI-U deflated).

    python diagnostics/gate0_v2/score_rice_observed.py [RUN_LABEL ...]

RUN_LABEL is the suffix of diagnostics/gate0_v2/runs/rice_t312_kilian_v2_<label>
(default: default g1 g1z). Model price metrics are the J10 ones from score_gate0.py.
Correlation is over monthly levels 2000-01..2012-12. "Near empty" is Southeast
Asia supplier storage below 1 % of its run maximum.
"""

import csv
import glob
import os
import sys

import netCDF4
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score_gate0 as s  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OBS = os.path.join(ROOT, "inputs", "observed_prices_kilian")
RUNS = os.path.join(ROOT, "diagnostics", "gate0_v2", "runs")


def observed():
    cpi = {(int(r["year"]), int(r["month"])): float(r["cpi"])
           for r in csv.DictReader(open(os.path.join(OBS, "historical_CPI-U.csv")))}
    rows = list(csv.DictReader(open(os.path.join(OBS, "historical_rice_thai_price_based_on_cmo_calendar_year.csv"))))
    col = [c for c in rows[0] if "price" in c][0]
    return {(int(r["year"]), int(r["month"])): float(r[col]) / cpi[(int(r["year"]), int(r["month"]))]
            for r in rows if r[col] and 2000 <= int(r["year"]) <= 2012}


def main():
    labels = sys.argv[1:] or ["default", "g1", "g1z"]
    obs = observed()
    om = s.price_metrics(obs)
    print(f"{'observed':10s} 07/08 {om['r0708']:.2f}  10/11 {om['r1011']:.2f}  "
          f"peak {om['peak'] / om['base']:.2f}x base in {om['peak_month']}")
    for lab in labels:
        f = glob.glob(os.path.join(RUNS, f"rice_t312_kilian_v2_{lab}", "netcdf", "*.nc"))[0]
        run = s.load(f)
        t_max = len(run["times"])
        m = s.monthly_world_price(run, t_max)
        pm = s.price_metrics(m)
        keys = [k for k in m if k in obs]
        a = np.array([m[k] for k in keys])
        b = np.array([obs[k] for k in keys])
        ok = np.isfinite(a)
        r = np.corrcoef(a[ok], b[ok])[0, 1]
        ds = netCDF4.Dataset(f)
        st = s._axis_first(ds.variables["supplier storage"], "time")[:, run["regions"].index("Southeast Asia")]
        ds.close()
        print(f"{lab:10s} 07/08 {pm['r0708']:.2f}  10/11 {pm['r1011']:.2f}  "
              f"peak {pm['peak'] / pm['base']:.2f}x base in {pm['peak_month']}  "
              f"corr {r:.2f}  price range {np.nanmin(a):.2f}-{np.nanmax(a):.2f}  "
              f"SE Asia stock median {np.nanmedian(st) / 1e3:.1f} Mt, "
              f"near empty {int(np.sum(st < 0.01 * np.nanmax(st)))}/{t_max}")
        stocks = s.year_end_stocks(run, t_max)
        print(f"{'':10s} world year-end stocks {min(stocks)}: {stocks[min(stocks)]:.0f} Mt, "
              f"{max(stocks)}: {stocks[max(stocks)]:.0f} Mt")


if __name__ == "__main__":
    main()
