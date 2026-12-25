# A covered call unless banks tighten on net and its trend is down

Draw `draw-1225102938`: a revise draw for a quarterly strategy in the options market, on `covered-call-lending-standards`. I commit this thesis before any test. It is the second trial of the family `covered-call-lending-standards`.

## In brief

- **Claim:** Exiting a covered call only when banks tighten on net and its 12-month trend is down beats buy-and-hold outside 2008 and after 2009.
- **Rule:** Each quarter, hold `CBOE-BXMD` unless `DRTSCILM` is above zero and its 252-day total return is zero or less, else bills.
- **Result:** Sharpe +0.58 against CBOE-BXMD's +0.57 from 1990 to 2026, with a drawdown of 32% against 47%; candidate.

## What failed in the unit that this revises

`covered-call-lending-standards` holds `CBOE-BXMD` when the Federal Reserve's Senior Loan Officer Opinion Survey (FRED `DRTSCILM`) reports lower net tightening than in the survey before, and Treasury bills otherwise. Its verdict was `candidate`, with a Sharpe ratio of +0.601 against `CBOE-BXMD`'s +0.598 from 1990 to 2026.

Two things failed there:

1. **Too many false exits.** The survey moves 11.6 points a quarter with an autocorrelation of only 0.196 (`docs/tickers/DRTSCILM.md`). A small rise in net tightening often happens while banks still ease on net or while equities rise. The rule left `CBOE-BXMD` for 30 spells and stayed out 48% of the time. `CBOE-BXMD` trailed bills in only 6 of those spells. Outside 2007-07-01 to 2009-12-31, the rule's Sharpe ratio fell to +0.51 against +0.64 for `CBOE-BXMD`.
2. **Early re-entry in a slow contraction.** From 1998 to 2002 the rule's Sharpe ratio was −0.22 against +0.04, and its 32.0% maximum drawdown came from those years. Net tightening dipped for single quarters while banks still tightened heavily on net. Stocks kept falling, so the change rule went back in too soon.

This revision replaces the noisy quarterly change with the level of net tightening (above zero). It also requires confirmation from `CBOE-BXMD`'s own 12-month trend before leaving for bills.

## The claim

At the start of each quarter, hold `CBOE-BXMD` unless two conditions hold at once. First, the net share of US banks tightening standards on commercial and industrial loans (`DRTSCILM`, read as public then) is above zero. Second, `CBOE-BXMD`'s total return over the last 252 trading days is zero or less. Hold three-month Treasury bills only when both hold.

From 1990 to 2026, this earns a higher net Sharpe ratio over bills than `CBOE-BXMD` bought and held, with a smaller maximum drawdown. Unlike the first trial, the gain in Sharpe ratio also holds outside 2007-07-01 to 2009-12-31 and after 2009.

## The mechanism

- **Credit cycles and short-put risk.** By put-call parity, a covered call (`CBOE-BXMD`) holds equity exposure and a short-volatility exposure (Israelov and Nielsen, 2015), with downside risk like a short put. Merton (1974) models risky corporate debt as riskless debt less a put on firm assets. Lown and Morgan (2006) use the level of net tightening in their model. They find that tighter lending standards lead lower business loans and lower real output. When banks tighten on net, refinancing gets harder and downside risk rises.
- **Why level plus trend fixes both errors.** Reading the level (`DRTSCILM > 0`) instead of the quarterly change prevents early re-entry in a drawn-out contraction such as 2000 to 2002. A single-quarter pause in tightening no longer pulls the strategy back into `CBOE-BXMD`. Requiring a non-positive 12-month return (`return(252) <= 0`, Moskowitz, Ooi, and Pedersen, 2012) stops exits during normal expansions when banks tighten slightly while prices rise. It also lets the rule re-enter after a crash once the 12-month trend turns positive, without waiting for banks to ease on net.
- **Who loses.** Covered-call sellers who stay invested through a credit tightening that equity and option prices have already started to reflect. Because the call premium is steady, passive sellers absorb the large left-tail losses of sustained contractions.

Against it: the 12-month return turns negative only after a decline is underway. So the rule bears the first leg of every crash, and it can miss a fast rebound before a quarter boundary. A covered call is also mostly equity, so the combined signal may time only the stock leg and add nothing specific to the sold call.

## The sources

- Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. Read in abstract only (#1628). The abstract states no sample end. Published: 2006.
- Moskowitz, T. J., Ooi, Y. H., and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. Sample end: 2009. Published: 2012. These dates go in the spec's `source`, so the harness splits the test at 2009-12-31. The paper tests futures contracts, not a covered-call index.
- Israelov, R. and Nielsen, L. N. (2015). Covered Calls Uncovered. *Financial Analysts Journal* 71(6), 44–57. Reviewed in `docs/literature/covered-calls-uncovered.md`.
- Merton, R. C. (1974). On the pricing of corporate debt: the risk structure of interest rates. *Journal of Finance* 29(2). Cited from general knowledge for its structural model (#3898).

**Hindsight.** This is not a blind test. I read the full-sample results of `covered-call-lending-standards`, `docs/tickers/DRTSCILM.md`, and the `hyg-lending-standards` family (including `vwehx-lending-standards-trend`) before writing this thesis. The choice to pair the survey level with a 12-month trend filter comes directly from those failure modes. That is why this unit counts as the second trial in the `covered-call-lending-standards` family.

## What the dependency graph says

`CBOE-BXMD` has no report in `docs/tickers/`. The report on `DRTSCILM` (`docs/tickers/DRTSCILM.md`, section 4, `data_through: 2026-10-01`) states that the latest build has no usable edge for `DRTSCILM`. So this thesis uses no edge from the dependency graph, and the spec sets no `edges`.

## The exact rule

- Ticker: `CBOE-BXMD`. Benchmark: `CBOE-BXMD` bought and held (the default).
- Rebalance: quarterly, on daily bars. The harness reads closes through the prior day and fills at the close.
- Signal: `series(fred.DRTSCILM) <= $zero or return(price(all, reinvested), window) > $zero`. Hold 100% `CBOE-BXMD` when true, and 100% three-month Treasury bills when false.
- Parameters: `zero: 0` (the survey's balance point between tightening and easing) and `window: 252` (12 months of trading days, from Moskowitz, Ooi, and Pedersen, 2012). I do not tune either parameter, and this draw tests no other values.
- Survey timing: the store reads ALFRED vintages since April 2010. Before that, it estimates each release as the survey date plus the median lag since 2010.
- Costs: the registry's roll cost (1.1 bps a month) and entry/exit spread (3.2 bps) for `CBOE-BXMD`, measured from 2008 to 2026 option quotes.

## The result expected, and what refutes it

Expected: held in `CBOE-BXMD` far more of the time than the first trial (roughly 75% to 90% instead of 52%), with fewer switches. The annual return should stay closer to `CBOE-BXMD` bought and held. The rule should still avoid the worst of 2000 to 2002, 2008, and 2022, lifting the Sharpe ratio above `CBOE-BXMD` and cutting the maximum drawdown.

Refuted if any of these holds:

- The net Sharpe ratio over bills is at or below that of `CBOE-BXMD` bought and held.
- The maximum drawdown is not smaller than that of `CBOE-BXMD` bought and held.
- With the days from 2007-07-01 to 2009-12-31 removed, the net Sharpe ratio over bills is at or below that of `CBOE-BXMD` on the same days.
- After 2009-12-31 (the sample end of Moskowitz, Ooi, and Pedersen, 2012), the net Sharpe ratio over bills fails to beat `CBOE-BXMD`.

As a separate mechanism check, I will compare the Sharpe gain of this signal on `CBOE-BXMD` against the same signal on `SPY` over their shared span. This tests whether the option overlay adds anything beyond timing equities.

## The result

The test: `scripts/backtest.py covered-call-lending-standards-trend --family`, on Cboe's daily index values and FRED's `DRTSCILM`, from 1990-07-03 to 2026-12-24 (9,182 periods). It is the second trial in the `covered-call-lending-standards` family. Rerunning the family updated `backtests/covered-call-lending-standards.json` to count two trials, and its verdict stayed `candidate`.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, over two trials. That tests the return against bills, not against `CBOE-BXMD`. StepM does not reject zero alpha, and the shared-pool check fails (exposure-null p 0.732). After costs and UK tax, the monthly Sharpe ratio over bills trails `CBOE-BXMD` by 0.034 (one-sided p 0.79 over 438 months).

From the harness's record, net of costs and before UK tax:

| Metric | This rule | `CBOE-BXMD` held |
| --- | --- | --- |
| Total | +2,171.2% | +3,030.6% |
| A year | +8.9% | +9.9% |
| Volatility | 12.8% | 15.4% |
| Sharpe ratio | +0.583 | +0.568 |
| Max drawdown | −32.3% | −47.1% |

The rule held `CBOE-BXMD` for 86.3% of the time and switched 12 times.

**Did the thesis hold? No.** Two of the four refutation criteria came true:

| Test fixed in the thesis | Result |
| --- | --- |
| Net Sharpe ratio above `CBOE-BXMD` | Yes, by +0.015 (not separated from zero) |
| Maximum drawdown smaller | Yes, 32.3% against 47.1% |
| Sharpe ratio above it without 2007-07-01 to 2009-12-31 | **No**, +0.56 against +0.61 |
| Sharpe ratio above it after 2009-12-31 | **No**, +0.53 against +0.61 |

The figures below come from the record's daily returns, exposures, and bill rates. Their Sharpe ratios are over bills with no autocorrelation adjustment, giving +0.52 against +0.51 over the full sample.

**Every exit except 2008 missed a rebound.** The rule left `CBOE-BXMD` for six spells:

| Spell in bills | Days | `CBOE-BXMD` | Bills | `CBOE-BXMD` over bills |
| --- | ---: | ---: | ---: | ---: |
| 1990-10-02 to 1991-01-02 | 64 | +7.5% | +1.8% | +5.7% |
| 2001-04-03 to 2002-04-01 | 246 | +3.0% | +2.7% | +0.3% |
| 2002-07-02 to 2003-07-01 | 252 | +9.6% | +1.3% | +8.3% |
| 2008-04-02 to 2010-01-04 | 444 | −3.8% | +1.1% | −4.9% |
| 2020-07-02 to 2020-10-01 | 64 | +9.0% | +0.0% | +9.0% |
| 2022-10-04 to 2023-07-03 | 187 | +19.8% | +3.5% | +16.3% |

Because the 12-month return turns negative only after a decline is well underway, the quarterly rule exited near market bottoms. In 2020 it absorbed the full −32.3% crash and exited in July, missing a +9.0% rebound. In 2022 it absorbed the bear market and exited in October, missing a +19.8% rally. Even in 2008–2009, staying out through 2009 missed the recovery. Across all six spells, `CBOE-BXMD` returned +9.1% a year over bills while the rule sat in bills, against +7.7% a year on the days it held `CBOE-BXMD`.

**Sub-period breakdown.** Unadjusted Sharpe ratios over bills:

| Span | This rule | `CBOE-BXMD` held | Time in market |
| --- | ---: | ---: | ---: |
| 1990 to 2006 | +0.62 | +0.61 | 86.5% |
| 1998 to 2002 | +0.04 | +0.04 | 70.3% |
| 2007-07 to 2009-12 | −0.19 | −0.03 | 29.9% |
| 2010 to 2019 | +0.74 | +0.75 | 100.0% |
| 2020 to 2026 | +0.29 | +0.48 | 85.7% |

A circular block bootstrap (63-day blocks, 2,000 draws) gives a 95% interval of −0.18 to +0.22 for the full-sample Sharpe difference.

**After the source.** Over the 4,268 periods after 2009-12-31 (the sample end of Moskowitz, Ooi, and Pedersen, 2012), the harness reports a Sharpe ratio of +0.74 against the benchmark's +0.84. Those figures do not subtract bills. Mean excess return is −0.006% a period, so the rule did not hold after the source.

**Mechanism check against `SPY`.** On the 8,233 shared days from 1994-04-05 to 2026-12-24, the same quarterly exposure mask adds +0.017 to `CBOE-BXMD`'s unadjusted Sharpe ratio (+0.534 against +0.517). On `SPY` it adds +0.051 (+0.563 against +0.511, charging 0.5 bp a switch). Their daily correlation is 0.954. The sold call adds nothing to the timing rule.

**What I expected and what came.** Time in market (86.3%) and fewer switches (12 against 60) matched expectations. The expected outperformance outside 2008 and after 2009 did not arrive, because the 12-month confirmation delayed exits until after the sharpest losses had already happened.

## What it did without

- **Actual survey release dates before 2010.** Release dates before ALFRED's April 2010 start remain estimates. The `wanted` entry requests the Federal Reserve's archive of real release dates.
- **Pre-2008 option quotes.** The roll cost and spread come from 2008 to 2026 option quotes and understate earlier trading costs for both the rule and buy-and-hold.
- **Live index history before its start.** Early `CBOE-BXMD` values come from Cboe's back-test.

## Literature issues opened

None. Lown and Morgan (2006) has #1628, Merton (1974) has #3898, Moskowitz, Ooi, and Pedersen (2012) has `docs/literature/time-series-momentum.md`, and Israelov and Nielsen (2015) has `docs/literature/covered-calls-uncovered.md`.
