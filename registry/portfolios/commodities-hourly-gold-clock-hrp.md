# Three hourly gold futures rules that hold at different hours, under hierarchical risk parity

Draw `draw-1223113116`: an explore draw for an hourly portfolio in commodities. I wrote this thesis before any test.

The draw suggested `commodities-unless-unemployment-jumps` and `time-series-momentum-long-capped-trend`, with `hrp` weighting. Neither suggested strategy acts hourly. Following `futures-hourly-clock-hrp`, this portfolio keeps the suggested `hrp` weighting and holds three hourly commodity futures rules on the same CME Globex hourly calendar. Each member comes from a distinct family and trades COMEX gold futures (`MGC` or `GC`):

- `precious-metals-overnight-mgc` (`MGC`), from `precious-metals-overnight`.
- `metals-pre-fomc-gold` (`GC`), from `metals-macro-announcement`.
- `gold-follows-euro-shock-hourly` (`MGC`, reading `6E`), alone in its family.

None of the three sits in an existing portfolio. The harness rejects all three alone on Yahoo's 730-day hourly history, but each earned a positive net Sharpe ratio over cash. Selecting positive-Sharpe members from multi-trial families introduces selection bias on the 2024 to 2026 sample that a single portfolio trial does not count.

## In brief

- **Claim:** Three hourly gold futures rules under hierarchical risk parity earn a higher net Sharpe ratio over cash than the best member alone.
- **Rule:** Hold `precious-metals-overnight-mgc`, `metals-pre-fomc-gold` and `gold-follows-euro-shock-hourly`, weighted by hierarchical risk parity over 460 hourly bars.
- **Result:** Sharpe +1.44 against buy and hold's +1.03 from 2024 to 2026, with a drawdown of 14.9% against 44.5%. With price impact and the fills on bars of volume 0 (#4191), the Sharpe ratio is +1.02 and the DSR is 0.945; rejected.

## The claim

Combining three hourly COMEX gold futures rules that hold in different hours under hierarchical risk parity beats the best member alone. Specifically, it earns a higher net Sharpe ratio over cash than the best individual sleeve.

## The mechanism

Each rule holds gold futures for a distinct part of the clock and holds three-month Treasury bills (`DTB3`) otherwise:

- `precious-metals-overnight-mgc` holds `MGC` long from 16:00 to 07:00 New York time and bills during the US day.
- `metals-pre-fomc-gold` holds `GC` long from 24 hours before each scheduled FOMC statement to 2 hours before it. That window spans one night and one US day roughly eight times a year.
- `gold-follows-euro-shock-hourly` holds `MGC` long or short for one hour after a move in CME Euro FX futures (`6E`) above 2 standard deviations over the last 120 bars.

The three rules rarely fire together during US daytime hours. When `precious-metals-overnight-mgc` sits in bills during the US day, `metals-pre-fomc-gold` and `gold-follows-euro-shock-hourly` can still fire.

The portfolio harness computes each sleeve's return spread from its current holdings over the trailing window (`portfolios.weights`). A sleeve that holds only bills gets spread 0 and weight 0. As `commodities-hourly-minvar` and `futures-hourly-clock-hrp` showed, a windowed weighting therefore acts as a clock. When only one sleeve holds futures, HRP puts the full book into that sleeve. When two or three sleeves hold at once, HRP splits capital between them in inverse proportion to cluster variance. Overlapping orders on `MGC` between `precious-metals-overnight-mgc` and `gold-follows-euro-shock-hourly` net before IBKR costs.

Who loses: the counterparties of each sleeve's edge, if it exists. Overnight liquidity providers in gold, sellers of gold before scheduled FOMC statements, and slow quotes in `MGC` after a sharp `6E` move each come from separate flows. The portfolio adds no edge of its own. It keeps the book invested across more active hours while keeping idle hours in bills.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: "Building Diversified Portfolios that Outperform Out-of-Sample", *The Journal of Portfolio Management* 42(4). Its tests use simulated Gaussian returns, so it states no sample end. The journal published it in 2016, before the data starts. The spec has no `source`.
- Blose, Gondhalekar and Kort (2018), cited by `precious-metals-overnight-mgc` for the overnight return in gold. It appeared in 2018, and the spec states no sample end.
- Lucca and Moench (2015), reviewed in `docs/literature/pre-fomc-drift.md` and cited by `metals-pre-fomc-gold` (sample end `2011-03-31`, published 2015).
- Lo and MacKinlay (1990), cited by `gold-follows-euro-shock-hourly` for lead-lag across markets (sample end `1987-12-31`, published 1990).
- `futures-hourly-clock-hrp`, for the clock behaviour of hourly HRP over 460 CME bars.
- The three members' own backtests on Yahoo's hourly bars from July 2024 to December 2026 (all rejected alone):
  - `precious-metals-overnight-mgc`: net Sharpe ratio +1.29, total return +77.7%, max drawdown −12.6%.
  - `metals-pre-fomc-gold`: net Sharpe ratio +0.49, total return +15.1%, max drawdown −3.7%.
  - `gold-follows-euro-shock-hourly`: net Sharpe ratio +0.40, total return +16.2%, max drawdown −5.9%.

## What the dependency graph says

Neither `MGC` nor `GC` has a ticker report in `docs/tickers/` yet. In `registry/graphs/suggested-edges.json` (`all-2020-01-01`, built on daily and monthly series through 2020-01-01), five incoming Granger edges point to `GC=F` or `MGC=F`:

- `yahoo-finance/GLD` to `yahoo-finance/GC=F` at lag 5 days, sign +1.
- `yahoo-finance/SLV` to `yahoo-finance/GC=F` at lag 1 day, sign +1.
- `fred/CP0000EZ19M086NEST` (Euro-area HICP) to `yahoo-finance/GC=F` at lag 2 months, sign −1.
- `fred/DGS5` and `fred/DGS3` (US Treasury yields) to `yahoo-finance/MGC=F` at lag 3 days, sign −1.

This portfolio uses none of those daily or monthly edges. Its sleeves act at hourly horizons on the session clock, the FOMC calendar, and one-hour `6E` shocks. The negative daily edges from US Treasury yields (`DGS3`, `DGS5`) to `MGC=F` align with gold's macro rate sensitivity behind `metals-pre-fomc-gold`. Even so, that sleeve acts on the scheduled announcement clock rather than lagged yield changes.

## The exact rule

- Strategies: `precious-metals-overnight-mgc`, `metals-pre-fomc-gold` and `gold-follows-euro-shock-hourly`, each run with its own spec and parameters.
- Weighting: `hrp`, with `window: 460` (about 20 trading days of 23-hour CME Globex sessions). HRP reads each sleeve's book returns over the last 460 hourly bars from its current holdings, using past closes only.
- A sleeve that holds only bills gets weight 0. When no sleeve holds futures, weights are equal and the book holds bills.
- Rebalance: at each hourly bar in the portfolio harness. Overlapping orders on `MGC` net before costs.
- Costs: Interactive Brokers' futures fees and spreads (quoted 1 bp on `MGC`, range-estimated on `GC`), with idle cash earning `DTB3`.
- Benchmark: the portfolio harness's default, 1/N buy and hold of the members' tickers (`GC` and `MGC`).

## The result expected, and what refutes it

Expected: a positive net Sharpe ratio over cash, near or modestly above `precious-metals-overnight-mgc`'s +1.29. The daytime FOMC and euro-shock sleeves can add return when the overnight sleeve sits in bills. Even so, the harness will likely reject the portfolio. The 2024 to 2026 sample is a strong gold bull market where 1/N buy and hold of `GC` and `MGC` sets a high bar. Yahoo's 730-day hourly history also gives too few FOMC cycles and no bear market for high DSR or StepM power.

Refuted if the portfolio's net Sharpe ratio over cash is at or below the best member's on the same bars. It also fails if its excess return over the 1/N benchmark after costs is at or below 0.

## The result

The test ran `scripts/backtest_portfolios.py --pull --only commodities-hourly-gold-clock-hrp` on 2026-12-23, with Interactive Brokers' costs and the UK tax regime. The run covers 14,107 hourly bars from 2024-07-11 to 2026-12-23 (2.45 years) on Yahoo's hourly `MGC`, `GC` and `6E` bars, the FOMC calendar and FRED's `DTB3`.

**Verdict label: candidate.** The harness caught the look-ahead oracle. The deflated Sharpe ratio is 0.988 against 0.95 over 1 trial, and StepM rejects a zero alpha at 10% family-wise error. Maximum drawdown is 14.9% (cap 50%), mean gross exposure is 62.19%, and costs take 20% of the Sharpe ratio before costs. Two non-blocking checks failed. First, `excess after costs and tax` failed: the monthly Sharpe ratio beats buy and hold by 0.1542 (`p = 0.1460` over 30 months). Mean excess return over buy and hold is −0.000013 a bar. Second, `pool candidate` failed (`null p = 0.328` over 8,978 in-market periods). Warnings cover four limits: short positions leave the run before tax, and shorts pay a flat 0.20% annual borrow fee. Also, no crisis window falls in the span, and the lower tail exponent is 2.13 ± 0.08.

| Portfolio, sleeve or benchmark (net, 2024-07-11 to 2026-12-23) | Total return | A year | Volatility | Sharpe over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- |
| **`commodities-hourly-gold-clock-hrp`** | **+90.9%** | **+30.2%** | **16.9%** | **+1.44** | **−14.9%** |
| `precious-metals-overnight-mgc` alone | +78.5% | +26.7% | 16.5% | +1.27 | −12.6% |
| `gold-follows-euro-shock-hourly` alone | +15.9% | +6.2% | 5.6% | +0.36 | −5.9% |
| `metals-pre-fomc-gold` alone | +15.2% | +5.9% | 3.5% | +0.49 | −3.7% |
| Buy and hold, 1/N of `GC` and `MGC` | +111.3% | +35.7% | 31.1% | +1.03 | −44.5% |
| Cash (`DTB3`) | +10.7% | +4.2% | | | |

Each sleeve row shows that sleeve alone on the portfolio's 14,107 hourly bars (`cash.excess_sharpe` gives `+1.40 ± 0.64` for the portfolio, while `strategy, net.sharpe` reports `+1.44`). By calendar year, the portfolio returned +8.1% in 2024 (from July), +37.8% in 2025 and +28.2% in 2026. Buy and hold returned +16.8%, +104.2% and −11.3%, and bills returned +2.3%, +4.2% and +3.8%.

**The primary Sharpe claim held, while the benchmark-excess clause refuted full outperformance.** The portfolio raised the net Sharpe ratio over cash from +1.27 (`precious-metals-overnight-mgc` alone) to +1.44, with volatility nearly unchanged (16.9% against 16.5%). Pairwise correlations of hourly excess returns between the sleeves are small: +0.129 between `precious-metals-overnight-mgc` and `metals-pre-fomc-gold`, −0.039 between `precious-metals-overnight-mgc` and `gold-follows-euro-shock-hourly`, and −0.009 between `metals-pre-fomc-gold` and `gold-follows-euro-shock-hourly`. Mean HRP weights were 69.2% on `precious-metals-overnight-mgc`, 16.4% on `gold-follows-euro-shock-hourly` and 14.4% on `metals-pre-fomc-gold`. Every sleeve contributed positively: `+4.37e-05` a bar from the overnight sleeve, `+8.0e-06` from the euro-shock sleeve and `+2.4e-06` from the pre-FOMC sleeve. Even so, mean excess return over 1/N buy and hold was −0.000013 a bar, which triggers the thesis's second refutation clause. The 2025 gold surge lifted buy and hold to +104.2% against the portfolio's +37.8%. In 2026, the portfolio protected capital (+28.2% against −11.3%) and cut maximum drawdown by two-thirds.

**Selection bias remains uncounted.** Because all three sleeves failed on their own and two came from multi-trial families, the 1-trial DSR of 0.988 overstates statistical significance. The `equal-1-over-n` baseline over the same three sleeves also earned a `candidate` verdict with lower volatility (6.0%). Its excess Sharpe ratio was lower (+1.12 against +1.40 under `cash.excess_sharpe`), showing that HRP's clock concentration drove the higher return.

The spec has no `source` with a sample end, so there is no `after the source` check. All cited papers appeared before the 2024 start date.

## What it did without

- **Long hourly history.** Yahoo keeps about 730 days of hourly futures bars, giving 2.45 years with no crisis window and only about 20 scheduled FOMC windows.
- **Contract-level futures data and quoted `GC` spreads.** The series are Yahoo's continuous front months with unadjusted rolls (#464). `MGC` uses a quoted 1 bp spread, while `GC` still uses range-estimated spreads.
- **Short-side tax and borrow rules.** `gold-follows-euro-shock-hourly` holds short positions, so the harness reports returns before tax with a flat 0.20% borrow fee.
- **Multi-trial family accounting across sleeves.** Portfolio DSR counts 1 trial, not the prior trials inside `precious-metals-overnight` and `metals-macro-announcement`.

**Note, 2026-12-25 (#4191): the verdict is now "rejected", not "candidate".** Yahoo gives some hourly bars of `MGC` and `GC` a volume of 0, although the price moved. The harness made no fill on such a bar. Now it reads the volume as unknown and makes the fill. On the same bars, the Sharpe ratio is +1.02, against +1.11 with the old reading. The deflated Sharpe ratio is 0.945 over 1 trial, under the level of 0.95. The total return is +61.4% and the largest drawdown is 15.2%. The +1.44 above is older than the charge for price impact.

## Literature issues

All four cited sources already have coverage in this repo:

- López de Prado (2016): `docs/literature/hierarchical-risk-parity.md`.
- Lucca and Moench (2015): `docs/literature/pre-fomc-drift.md` (#407).
- Blose, Gondhalekar and Kort (2018): issue #1165.
- Lo and MacKinlay (1990): issue #402.
