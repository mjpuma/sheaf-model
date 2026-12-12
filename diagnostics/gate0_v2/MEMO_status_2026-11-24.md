# Agrimate-SHEAF status after Kilian's 24 Nov reply

24 November 2026 · Michael Puma

**Summary.** Most of the questions we sent Kilian are answered or turned out to be problems on our side. Two things matter. First, our 12–20 hour runs came from a solver library we upgraded by accident. Second, our rice runs used the wheat calibration instead of the rice one. Both are now understood. Two items are still open and need work before Gate 1 (§§2 and 9), and two are waiting on Kilian (§§7 and 8).

## Update, 10 December 2026

1. **Runtime fixed in the SHEAF host.** `agrimate_julia/Manifest.toml` now carries the archive's NLopt 1.0.2 / NLopt_jll 2.7.1 (commit `d082e99`, `UPSTREAM.md` entry). Wheat Gate 0 rerun on it (J11, `diagnostics/gate0_julia/J11_nlopt271.md`): **424 s instead of ~56 h**, and it still reproduces the published run. Base price 1.0591 against 1.0590, 2007/08 ratio 1.362 against 1.361, 2010/11 ratio 1.213 against 1.219, peak 2.305 against 2.223, both in May 2008. Year-end stocks are within 0.5 %. The peak is 0.08 high in that single month; every other month is within about 0.03.
2. **ζ mapping corrected.** The code weights the sales penalty by \(1-ζ\). The published sensitivity runs labelled "ζ=0.0" and "ζ=0.5" store `ζ = 1.0` and `0.5`, and the main run stores `ζ = 0`. So paper ζ₀ = 1 − code `ζ`, and the caption's ζ₀ = 0.3 is code `ζ = 0.7`, not 0.3 as used on 24 Nov. Rerun with 0.7 (set `g1z`): 2007/08 1.23, 2010/11 1.12, peak 1.82× base in July 2008, correlation with observed 0.69. That is almost the same as the 0.3 run, so ζ does not explain the size or timing gap. No shocks: price 0.94–1.07.
3. **Stock-to-use: Kilian's explanation does not fit the files we have.** In both the old and new packages, wheat STU equals USDA PSD ending stocks ÷ consumption for **2007/08 alone** in 77 of 77 areas checked (old) and 76 of 77 (new). Maize is about 90 %. Only 2–4 areas per crop changed, and none moved to the 2007–09 mean: Egypt wheat 0.276 → 0.229 (PSD 2007–09 mean 0.309), Paraguay rice 1.222 → 0.229 (mean 0.99). So the files we have don't yet reflect the three-year-mean fix. Either his fix came after these files, or it uses a different source. Ask him. Class F/G, 80 %: we assume he uses PSD; the near-exact 2007/08 match supports that.

4. **The rice 2008 rise comes from the export restrictions alone.** G.1 settings (`g1z`), `score_rice_observed.py`:

| Rice, G.1 settings | 2007/08 | 2010/11 | Peak (× 2000–05 mean) |
|---|---|---|---|
| Both shocks | 1.23 | 1.12 | 1.82, Jul 2008 |
| Restrictions only | 1.21 | 1.15 | 1.83, Jul 2008 |
| Harvest anomalies only | 1.01 | 0.98 | 1.06, no 2008 rise |
| Observed (Thai 5 %, CPI-U) | 2.01 | 1.91 | 3.61, Apr 2008 |

   The restriction file has the bans that mattered (VNM from Jul 2007, IND from Oct 2007, THA, KHM, MMR, PAK, EGY, BGD, CHN in 2008). The model's response is half the observed size and peaks three months late. Importer panic buying (e.g. the Philippine tenders of 2008) is not in the model. Question for Kilian; do not tune. Class D (economic simplification), 60–80 %.
5. **Maize at default settings misbehaves the way rice did** (existing `agrimate/data/gate0_v2/maize_t312_kilian_v2*` runs, against Kilian's CMO corn price deflated by CPI-U). No shocks: the price wanders 0.96–1.63 instead of staying flat. Both shocks: 2007/08 1.24, 2010/11 1.07, peak 3.38× base in Oct 2011, correlation 0.22. Observed: 1.75, 2.13, 2.69× in Jul 2012. Do not use maize results until we have the Fig. G.2 parameters.

6. **Gate 1 ξ = 0 identity passes for wheat + rice with crop-specific settings.** `drivers/run.py --figure-settings` (rice on Fig. G.1, wheat on defaults), Kilian's inputs, SHEAF host on NLopt 2.7.1. Coupled ξ = 0 against single-crop: zero difference in monthly price, quantities and stocks over all 312 steps, for both crops (bar was 0.5 %). Rice on the published SHEAF code gives 1.231 / 1.118 / 1.81× in Jul 2008, the same as on Kilian's host (1.23 / 1.12 / 1.82×). Coupled wheat + rice: 450 s.
7. **Maize stops in baseline initialization on the published 2024 code; Kilian's current code has the fix.** On Kilian's maize inputs, one supplier's periodic-sales SLSQP solve fails in Nash iteration 150 ("bug: more than iter SQP iterations", line-search mode 9) from all three published starts, and the run aborts. The same failure happens in Kilian's current code (`agrimate` @ `2807556`, `maize_t312_kilian_v2.log`): supplier Western Africa, Nash iteration 150/750. His `supplier_initialization.jl` catches it, keeps that supplier's previous best response, and converges (also used once in his rice run). The published `producer_initialization.jl` has no catch.
   - Not a local problem. The untouched archive code with its own pinned Manifest (NLopt 2.7.1, MOI 1.31, JuMP 1.22; only the `AgrimateModel` path changed from `/home/kikuhla/...`) fails identically. Removing our evaluation cap (`maxeval = 10^9`) fails identically. Two runs (single-crop, coupled) agree to the last digit, so it is deterministic.
   - The 2.11 test (`maize_t0_sheaf_nl211.log`) finished initialization and then stopped at the NetCDF save with `KeyError: :gitcommit`, because the throwaway `/tmp` environment is not a git repo. That error is from the test setup, not the model.
   - NLopt 2.11 avoids it only by taking a different rounding path (values differ from the 8th digit at log value 67); it is not a fix. The uninitialized `xnorm` that 2.11 fixed is output-only and not involved.
   - Fix: port Kilian's catch into `producer_initialization.jl` (one block, `UPSTREAM.md` entry). Class B (robustness bug in the published code, fixed upstream), 95–100 %.
   Logs: `g1fig_single_maize.log`, `maize_t0_archive_nl271.log`, `maize_t0_sheaf_nl271_maxeval1e9.log`, `maize_t0_sheaf_nl211.log`.
   - **Ported (commit `db4da13`).** The fallback fires once, for Western Africa at Nash iteration 150/750, as in Kilian's run. Maize then converges in iteration 475, the same count as on Kilian's host. Wheat and rice never trigger it.
8. **Gate 1 ξ = 0 identity passes for all three crops.** Coupled wheat + rice + maize (rice on G.1, wheat and maize on defaults) against the three single-crop runs: zero difference in monthly price, quantities and stocks over 312 steps for each crop (`g1fig_coupled_xi0_catch.log`). Maize on default settings is still not usable as a result: on the SHEAF host, 2007/08 1.21, 2010/11 1.05, peak 2.32× in Oct 2001, price range 0.52–2.92. Kilian's host gives a different but also poor path (peak 3.38× in Oct 2011; correlation between the two 0.43). The two code versions differ in more than this catch. Waiting for Fig. G.2 settings.

9. **Gate 1 ξ > 0 code-path check (11 Dec). This is not a Gate 1 result: maize is still on default settings.** No-shock reference runs per crop with `--figure-settings`, then coupled crisis runs at ξ = 0.3 and 0.6 (outputs `agrimate_julia/data/g1_figset*/`).
   - **Three crops.** Maize swings −94 % to +136 % against ξ = 0 and its 2000–05 base shifts (1.258 → 1.185 at ξ = 0.3). That feeds back into wheat: at ξ = 0.6 the wheat peak moves to Apr 2011 (2.35×). Not interpretable until maize has Fig. G.2 settings.
   - **Wheat + rice only** (maize excluded; the factor skips crops not in the run). Against the single-crop runs:

| | ξ = 0 | ξ = 0.3 | ξ = 0.6 |
|---|---|---|---|
| Wheat 07/08, 10/11, peak | 1.362, 1.214, 2.09× May 2008 | 1.355, 1.240, 2.08× May 2008 | 1.359, 1.278, 2.05× May 2008 |
| Rice 07/08, 10/11, peak | 1.231, 1.118, 1.81× Jul 2008 | 1.241, 1.126, 1.83× Jul 2008 | 1.251, 1.134, 1.86× Jun 2008 |
| Rice 07/08 window, mean change | 0 | +0.7 % | +1.4 % |
| Rice lowest 07/08 month | 0 | −1.0 % (Nov 2007) | −0.8 % (Nov 2007) |

   - Hard bar 1 (ξ = 0 identity): **pass**, exact. Hard bar 3 (wheat keeps its Gate 0 story): **pass**; the 2008 peak and the 07/08 > 10/11 ordering hold at both ξ. Hard bar 2 (a 2007/08 wheat rise does not lower rice): **fails as written**, by about 1 % in one month (Nov 2007); the window mean is positive. The bar was fixed before the runs and is not reinterpreted here. Hard bar 4: see item 10.
10. **Gate 1 hard bar 4 at ξ > 0 (11 Dec): rice export bans still carry most of the 2008 rice spike. Pass.** Wheat + rice coupled, `--figure-settings`, Kilian inputs; crisis (anomalies + restrictions) vs restrictions-only, same ξ. Outputs `agrimate_julia/data/g1_figset_wr/` and `g1_figset_wr_restr/`. Share = (metric − 1) on restrictions-only, divided by the same excess on the crisis run.

| ξ | Crisis rice 07/08, peak | Restrictions-only 07/08, peak | Share of (peak/base−1) | Share of (07/08−1) |
|---|---|---|---|---|
| 0 | 1.231, 1.81× Jul 2008 | 1.209, 1.83× Jul 2008 | 102 % | 91 % |
| 0.3 | 1.241, 1.83× Jul 2008 | 1.213, 1.83× Jul 2008 | 100 % | 88 % |
| 0.6 | 1.251, 1.86× Jun 2008 | 1.216, 1.84× Jul 2008 | 98 % | 86 % |

   At ξ = 0.6 the crisis peak is one month earlier than the restrictions-only peak; magnitudes match. "Most" holds at both ξ > 0 values. Wheat on restrictions-only alone does not reproduce its crisis 2007/08 (1.11 against 1.36), which is the expected Gate 0 story and is not this bar.
11. **Maize Fig. G.2 settings (11–12 Dec).** Caption (`Kuhla_2025_AgrimateSupplement.pdf`): α = 1.5, α_I = 2.7, ζ₀ = 0.5, τ_exp = 0.8 (xmin not changed). Code: `α = 1.5`, `α_foreign = 2.7`, `ζ = 0.5` (= 1 − ζ₀), `τ_exp = 0.8`. In `FIGURE_SETTINGS` / `--figure-settings`. Against Kilian's CPI-U-deflated CMO corn (no retune):

| Maize | 07/08 | 10/11 | Peak | Price range | Corr. w/ observed |
|---|---|---|---|---|---|
| Observed | 1.75 | 2.13 | 2.69× Jul 2012 | — | — |
| Default settings (crisis) | 1.21 | 1.05 | 2.32× Oct 2001 | 0.52–2.92 | 0.15 |
| G.2 settings (crisis) | 1.11 | 1.04 | 1.39× Jul 2000 | 1.07–1.62 | 0.15 |
| G.2 undisturbed | 0.98 | 1.01 | 1.41× Jul 2000 | 1.07–1.65 | −0.03 |

   G.2 removes the wild 0.52–2.92 swings but does **not** reproduce the 2008/2011 peaks (peak remains in 2000; 07/08 only 1.11 vs 1.75 observed). Three-crop coupled with figure settings: ξ = 0 identity exact for wheat, rice and maize; at ξ = 0.3 wheat 1.364 / 1.267 / 2.03× Apr 2008, rice 1.245 / 1.121 / 1.82× Jul 2008, maize 1.110 / 1.064 / 1.53× Oct 2000. Outputs `agrimate_julia/data/g1_g2/`. Class F (empirical / calibration gap vs Fig. G.2), 80–95 %: same caption mapping as rice; residual may be inputs, host code, or τ_exp units — not retuned.
12. **November 2007 rice dip (bar 2), explanation only.** Wheat + rice at ξ = 0.3 vs ξ = 0: monthly rice world price −1.03 % in Nov 2007; the second biweekly step is −2.01 % (1.148 → 1.125). Neighbouring months are flat or up. Mechanism: \(M^{\mathrm{rice}}_s = (P^{\mathrm{wheat}}_s / \bar P^{\mathrm{wheat}}_s)^{\xi \rho \varepsilon_d}\). In the undisturbed wheat reference, India's purchaser index spikes to 8–13 through Nov–Dec 2007 (no crisis forces), while crisis wheat in India is only ~1.7. So \(P/\bar P \approx 0.21\)–0.26 and \(M^{\mathrm{rice}}_{\mathrm{India}} \approx 0.94\) at ξ = 0.3 (η ≈ 0.041). That scales down rice \(A_d\) / \(A_c^*\) relative to ξ = 0 while rice's own restriction-led rise continues (India ban from Oct 2007), so the ξ > 0 path rises less steeply in late November. Largest regional consumer-price drops: Kazakhstan −25 %, Ukraine −17 %; world trade-weighted price still −2 % in that step. Not a coding bug; a consequence of the undisturbed reference choice when some regions' undisturbed indices spike. Bar 2 remains a fail as written; not retuned or reinterpreted.
   - Spillover into rice is small: +1.4 % on the 07/08 window at ξ = 0.6. The factor scales with each crop's own `ε_d`, so rice on G.1 (1/2.2) responds about 36 % more than it would on wheat's 1/3.

| # | Issue | Status |
|---|---|---|
| 1 | Runs take 12–20 hours | **Resolved and fixed** (10 Dec): SHEAF host on 2.7.1, wheat Gate 0 holds (J11) |
| 2 | Rice has no 2008 spike, collapses after 2008 | **Mostly resolved**: wrong parameters; spike still ~half observed size and 3 months late, also with corrected ζ |
| 3 | Southeast Asia rice stocks run empty | **Resolved**: expected behaviour, much rarer with rice parameters |
| 4 | Rice units | **Resolved**: paddy equivalents |
| 5 | Thailand export restriction 2008–09 | **Resolved**: intentional (AMIS) |
| 6 | Observed prices and CPI deflator | **Resolved** (wheat series missing, minor) |
| 7 | Stock-to-use and A_d changed between input versions | **Open**: files still use 2007/08 STU, not the 3-yr mean (10 Dec); A_d open on Kilian's side |
| 8 | Gate 0 tolerance; consumer-split differences | **Resolved**: criterion is peak timing and size |
| 9 | Crop-specific parameters for maize and soybean | **Open**: new, follows from item 2 |
| 10 | Model test suite | **Resolved**: unmaintained, not used |
| 11 | Our own process: Julia runs inside Cursor's sandbox | **Resolved**: noted so it does not recur |

---

## 1. Runtime (12–20 hour runs)

**Plain language.** The model itself is not slow. When we set up the published code, a package-management step quietly upgraded the optimization library to a newer version. That newer version keeps searching where the older one stops, so each solve runs to the 60-second limit, many times a month. Kilian's runs and your student's runs use the older library and take minutes.

**Technical.**
- The original Zenodo zip (`agrimate-2025/agrimate-model.zip`) has a root `Manifest.toml` that pins `NLopt 1.0.2` / `NLopt_jll 2.7.1`. The nested `src/AgrimateModel/Manifest.toml` pins `NLopt_jll 2.7.0`. Julia started with `--project=.` uses the root Manifest; the nested one is never loaded.
- Our J0b step ran `Pkg.develop(path="src/AgrimateModel")`, which re-resolved the root environment and moved it to `NLopt 1.2.1` / `NLopt_jll 2.11.0`. The file date (29 Sep) matches. The vendored SHEAF host `agrimate_julia/Manifest.toml` inherited 2.11.
- Same-code library swap (October log, published host and inputs): on 2.11, 331 SLSQP solves in the first 88 months hit `maxtime = 60` after 1.8–5.4 million evaluations, about 4 minutes of solver time per month. On 2.7.1, all 432 solves through month 16 converged on the first try (largest 356 evaluations). That swap test covered 16 months, not the full run.
- On the 2.7.1 host, full 312-month runs take 178 s (wheat) and 235–256 s (rice).

**Status.** The cause is understood. It is not yet fixed in `agrimate_julia/`, which still pins 2.11. The accepted wheat Gate 0 (J10) was produced on 2.11, with our `maxeval = 116534` stop in place of `maxtime = 60`. It matched the author run, but on a different library from the authors'.

**Next step.**
1. Approve a departure: restore the root Manifest's NLopt / NLopt_jll entries to the archive's 1.0.2 / 2.7.1, with an `UPSTREAM.md` entry. This is not `Pkg.update`/`Pkg.resolve`; it reverts to the archived pin.
2. Rerun wheat J10 on 2.7.1 (about 3 minutes) and score it against the author file. If it still passes, note it in the Gate 0 record.
3. Reply to Kilian: 2.11 came from our own `Pkg.develop` re-resolve of the root environment. His Manifests are correct.

## 2. Rice hindcast (no 2008 spike, collapse after 2008)

**Plain language.** We ran rice with the wheat settings. The rice paper figure uses different settings for how strongly sellers think prices respond to supply. With the rice settings, the strange 12-fold price jumps disappear, prices stay steady when there are no shocks, and a 2008 price rise appears at the right time. It is still only about half as large as the real one.

**Technical.** Driver `diagnostics/gate0_v2/gate0_rice_siG1.jl`, inputs `kilian_v2` (18 Nov), host `agrimate` @ `2807556`, NLopt 2.7.1. Mapping from caption to code: α → `α`, α_I → `α_foreign`, ζ₀ → `ζ`, x_min → `x_minimum`. `α_domestic` is left at default (`α_adj = true` rescales it per region). The default-parameter control run reproduces the 18 Nov run exactly, with zero difference in quantities, prices and stocks.

| Rice, 2000–2012 | Default parameters | Fig. G.1 parameters | Observed Thai 5% (CPI-U deflated) |
|---|---|---|---|
| 2007/08 price ÷ 2000–05 mean | 0.99 | 1.26 | 2.01 |
| 2010/11 price ÷ 2000–05 mean | 0.29 | 1.15 | 1.91 |
| Peak price ÷ 2000–05 mean (month) | 12.3 (Jun 2010) | 1.88 (Jul 2008) | 3.61 (Apr 2008) |
| Correlation with observed, monthly | −0.06 | 0.71 | — |

With the G.1 parameters and no shocks, the world price stays between 0.87 and 1.00 and world stocks drift from 298 to 274 Mt over 13 years.

**Status.** The main rice failure is resolved; it was a parameter mismatch. The default-parameter rice results in the 18 Nov memos should be withdrawn. Still open: the spike is about half the observed size and three months late. The ζ₀ → `ζ` mapping is our reading; the extracted paper text lost its Greek letters, so the supplement could not confirm it.

**Next step.** Ask Kilian to confirm the code names for α, α_I and ζ₀, and whether α_domestic was set. Compare our G.1 run with Fig. G.1 by eye, applying the Gate 0 criterion in item 8. Do not tune further to close the magnitude gap (CLAUDE.md: a failed match stays a failed match).

## 3. Southeast Asia supplier stocks running empty

**Plain language.** Kilian says this is normal: holding grain costs money, so sellers plan to run down stocks just before the next harvest, and run out early if demand is higher than expected. With the rice settings it happens much less.

**Technical.** Southeast Asia supplier storage: median 1.2 Mt and near empty (<1 % of its maximum) in 130 of 312 steps with default parameters. With the G.1 parameters: median 6.0 Mt, near empty in 33 of 312 steps.

**Status.** Resolved. This is model behaviour, not a bug. Close.

## 4. Rice units

**Plain language.** Rice quantities are in unmilled (paddy) rice, which explains the large world totals.

**Technical.** Older FAOSTAT food balance sheets: milled converted to paddy by dividing by 2/3. Newer "Rice and products" sheets are already paddy. Processed products in trade use product-specific factors (Supplement §E.1.2). World baseline use of 663.6 Mt is consistent with paddy.

**Status.** Resolved. Close.

## 5. Thailand export restriction, May 2008 – Oct 2009

**Plain language.** Intended. It comes from the AMIS policy database.

**Status.** Resolved. Close. (Thailand sits in "Southeast Asia" in the model, and Fig. G.1 groups it under Mainland Southeast Asia.)

## 6. Observed prices and CPI

**Plain language.** We now have Kilian's own price and inflation files, so our comparison lines match his.

**Technical.** `inputs/observed_prices_kilian/`: `historical_CPI-U.csv`, plus CMO monthly price series for Thai 5% rice, US maize and soybean. The share has no wheat series.

**Status.** Resolved. Wheat is minor: keep the World Bank US HRW series we already use, or ask Kilian for his. Kilian could not find the output files for the rice, maize and soybean runs; Figures G.1–G.3 are the reference.

## 7. Input changes between versions (stock-to-use, A_d)

**Plain language.** Some country inputs changed between Kilian's two input packages. He fixed a bug: stock-to-use used to come from the first baseline year only and now uses the three-year average. That likely explains the stock changes. He does not yet know why A_d (the share of purchaser budget spent on the crop) changed.

**Technical.** Examples: wheat Turkmenistan A_d 0.075 → 0.105; rice Paraguay stock-to-use 1.222 → 0.229 (`G0v2_kilian_inputs.md`).

**Status.** Stock-to-use: plausibly explained. We can check it by recomputing the 2007–2009 mean from his food balance file. A_d: open, on Kilian's side.

**Next step.** Recompute stock-to-use for a few regions from both versions to confirm the mean-versus-first-year explanation (quick, Python only). Wait for Kilian on A_d.

## 8. Gate 0 criterion and consumer-split test

**Plain language.** Kilian has no fixed numerical tolerance. He compares the main world price dynamics, especially when the big peaks happen and how large they are. The small differences we saw when splitting one consumer into two identical half-size consumers are fine in his view.

**Status.** Resolved. Use peak timing and size of the world price as the Gate 0 criterion. Treat the ±0.01 ratio and ±0.5 % stock bars as diagnostics, not pass/fail. Kilian's multi-consumer calibration with realistic consumer inputs is in progress; he will tell us when it is done.

## 9. Crop-specific parameters for maize and soybean (new)

**Plain language.** If rice needs its own settings, maize and soybean (Figures G.2–G.3) probably do too. Gate 1 couples wheat, rice and maize, so each crop has to run with its own calibrated settings.

**Status.** Open, and it blocks Gate 1.

**Next step.** Read the Fig. G.2 and G.3 captions for their parameter values, or ask Kilian. Rerun maize the same way as rice (default control plus caption set). Then update `GATE1_DESIGN.md` so each crop carries its own α, α_I, ζ and x_min. That is a design change, so put it in the Gate 1 coauthor questions (§8).

## 10. Test suite

**Plain language.** The tests that ship with the code are left over from early development and nobody uses them.

**Status.** Resolved. Do not rely on `src/AgrimateModel/test`. Our own checks (bookkeeping residuals, repeatability, author-file comparison) stay the evidence.

## 11. Process note: runs inside Cursor's sandbox

**Plain language.** One of my earlier conclusions ("the rice settings break the model") was wrong. It came from running Julia inside a restricted environment that hides basic system information.

**Technical.** The sandbox blocks `sysctl`/`sysconf`. The baseline-trade solve then threw `DivideError`, and the host's `catch` (non-`AssertionError` falls through) turned it into `iterate(::Nothing)`. The same runs outside the sandbox complete normally.

**Status.** Resolved. Run Julia from a normal terminal, or with the sandbox off.

---

## Should these run locally now?

**Yes, on the 2.7.1 environment.** A 312-month single-crop run takes 3–4 minutes on this Mac, and a Gate 1 coupled run should take about the sum of its three crops (roughly 12 minutes). Gate 0 and Gate 1 do not need the cluster. Use it only for ensembles or parameter sweeps.

Two conditions:
1. **The SHEAF host is now fine** (10 Dec): `agrimate_julia/` pins 2.7.1 and wheat Gate 0 runs in about 7 minutes (J11).
2. **From a normal terminal.** Example:

```bash
cd /Users/mjp38/GitHub/agrimate
arch -x86_64 /Users/mjp38/GitHub/agrimate-2025/julia/julia-1.6.5/bin/julia \
  --project=/Users/mjp38/GitHub/agrimate \
  /Users/mjp38/GitHub/sheaf-model/diagnostics/gate0_v2/gate0_rice_siG1.jl g1 crisis
```

## Reply items for Kilian

1. NLopt 2.11 came from our own `Pkg.develop` re-resolving the root environment. The archive root pins 2.7.1. With it our runs take minutes. Thanks for checking.
2. With the Fig. G.1 parameters, rice behaves: steady with no shocks, and a 2008 rise in July 2008 at 1.9× the 2000–05 level. Please confirm the code names for α, α_I and ζ₀, and whether α_domestic was set.
3. What parameters did maize and soybean use (Figures G.2–G.3)?
4. Units, Thailand, empty stocks, test suite and the Gate 0 criterion: understood, no further questions.
5. We will check the stock-to-use change against the three-year-mean fix and wait for news on A_d and the multi-consumer calibration.
