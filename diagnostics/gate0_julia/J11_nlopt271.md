# J11 — J10 rerun on the archive's NLopt pin (2.7.1)

## Question

J10 ran on NLopt 1.2.1 / NLopt_jll 2.11.0. Those versions came from our J0b
`Pkg.develop`, which re-resolved the root environment. The root
`Manifest.toml` in `agrimate-model.zip` pins NLopt 1.0.2 / NLopt_jll 2.7.1,
and Kilian ran 2.7.1. Does the vendored host still reproduce the published
wheat run on the archive pin, and how long does it take?

## Change

`agrimate_julia/Manifest.toml`: the `[[deps.NLopt]]` and `[[deps.NLopt_jll]]`
blocks replaced verbatim with the archive's (commit `d082e99`; `UPSTREAM.md`
entry). No other entry changed: MathOptInterface 1.48 and JuMP 1.29 stay as
they were for J10. No `Pkg.resolve`. Loading `AgrimateModel` reports NLopt C
library 2.7.1. The `maxeval = 116534` stop rule is unchanged.

## Run

```bash
python drivers/run.py --anomalies --restrictions --t-max 312 \
  --inputroot /Users/mjp38/GitHub/agrimate-2025/agrimate-equal-sales-penalty/data/agrimate_input_authorbase \
  --outputroot agrimate_julia/data/j10_nlopt271
```

Same inputs and scenario as J10 (author calibration, FAOsince-2005 harvest
anomalies, 2007-2011 restrictions, 312 steps). Run outside the Cursor sandbox.
Wall time **424 s**, with two rice runs sharing the CPU. J10 took about 56 h.
Log: `diagnostics/gate0_v2/logs/j10_nlopt271.log`.

## Result

Scored with `diagnostics/gate0_v2/score_gate0.py` against the published
NetCDF (Zenodo data v3, `hindcasting_analysis/raw_data`).

| Metric | Author | J10 (2.11) | J11 (2.7.1) |
|---|---|---|---|
| 2000–05 mean price | 1.0590 | 1.0589 | 1.0591 |
| 2007/08 ratio | 1.3607 | 1.3587 | 1.3617 |
| 2010/11 ratio | 1.2187 | 1.2133 | 1.2127 |
| Peak (month) | 2.223 (May 2008) | 2.216 (May 2008) | 2.305 (May 2008) |
| Monthly correlation with author | — | 0.9995 | 0.9989 |
| Worst year-end stock gap | — | within 0.5 % | +0.47 % (2011) |

Median monthly price difference from the author is 0.0011 in both runs. J11
differs from the author by more than 0.05 in two months: May 2008 is 0.08
high, and March–April 2008 are 0.03 low. J10 has one such month (May 2011,
0.063). The 2010/11 window is the same in both to three decimals.

## Verdict

Wheat Gate 0 still holds on the archive pin. Peak timing and size, the
criterion Kilian gave on 2026-11-24, are reproduced. The 12–20 h (and 56 h)
runtimes were the 2.11 library, not the model.

| Conclusion | Class | Confidence |
|---|---|---|
| The vendored host reproduces the published wheat run on NLopt 2.7.1 | **H** | 95–100 % |
| The long runtimes came from NLopt_jll 2.11, which our `Pkg.develop` pulled in | **B** (ours) | 95–100 % |
| The +0.08 May 2008 point is a different SLSQP path in the peak month (library version, and `maxeval` here against the published `maxtime = 60`), not an economic difference | **C** | 60–80 % |

The last row is below 80 %: we did not separate the library version from the
stop rule. It does not affect the Gate 0 verdict, so no further runs are
planned for it.
