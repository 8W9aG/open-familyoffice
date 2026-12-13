# Treasury futures when two of three bond value measures say cheap

Draw `draw-1213120832`: a revise draw for a quarterly strategy in the futures market, on `treasury-value-5y`. This thesis was written before any test.

## In brief

- **Claim:** Treasury futures are cheap, and earn more, when two of three bond value measures agree.
- **Rule:** Each quarter, hold ZN and ZB in equal shares while two of the yield's five-year rise, the TIPS yield and the term spread are high, else bills.
- **Result:** Sharpe +0.01 against buy and hold's +0.09 from 2008 to 2026, with a drawdown of 17% against 30%; rejected.

## The claim

One measure of bond value is noisy. Three measures that agree are less noisy. So at the start of each quarter, hold 10-year and 30-year Treasury futures (ZN and ZB) in equal shares while at least two of three value measures say that Treasuries are cheap, and bills otherwise. The book earns more per unit of risk than the parent, `treasury-value-5y`, and more than holding the two futures throughout.

## What failed in the parent

`treasury-value-5y` used only the five-year change in the 10-year yield. It was rejected: a net Sharpe ratio of about 0.09 against the level, a DSR of 0.67, and costs that took 48% of the Sharpe ratio before costs. The source's own Sharpe ratio for that measure is 0.07. The review of the source (`docs/literature/value-momentum-everywhere.md`) gives 0.70 for the real yield and 1.10 for a composite of three measures. This trial addresses the weak measure. It doesn't address the costs, except that a vote of three measures that move slowly should switch less often than one.

## The mechanism

A bond is cheap when its yield is high against its own past (the yield has risen), when its yield is high after inflation (the real yield), or when its yield is high against the short rate (the term spread). Each says that the holder is paid more than usual for duration risk. Each also has its own noise: the five-year change moves with the level of rates, the TIPS yield carries a liquidity premium, and the term spread moves with the policy rate. When two of them agree, the premium is more likely to be real. The ones who lose are the sellers of duration when it is cheap, such as investors who extrapolate a rise in rates.

## The sources

- Asness, Moskowitz and Pedersen (2013), reviewed in `docs/literature/value-momentum-everywhere.md`. Sample end: July 2011, as the review states. Published: 2013. The review gives the composite's Sharpe ratio, 1.10, but doesn't name its three measures, and the authors chose the other measures after the first one failed. So this trial doesn't claim to copy the paper's composite. It uses the paper's stated measure, the real yield that the review names, and the term spread, which `bond-futures-term-spread` uses after Campbell and Shiller (1991).
- The parent `treasury-value-5y` and the real-yield trials on IEF, `ief-real-yield-value` and `ief-real-yield-cpi`. Each single measure was rejected there.

## What the dependency graph says

`docs/tickers/ZB.md`, section 4: the latest build has no usable edge for ZB. No report exists for ZN. The thesis uses no edge.

## The exact rule

- Tickers: ZN and ZB, Yahoo's continuous front-month futures.
- Horizon: quarterly.
- Measures, each with `window: 1260` daily values (about five years), the parent's window, not tuned:
  - A, the stated measure: `difference(series(fred.DGS10), lag(series(fred.DGS10), window)) > $zero`, with `zero: 0`.
  - B, the real yield: `series(fred.DFII10) > mean(series(fred.DFII10), window)`.
  - C, the term spread: `series(fred.T10Y3M) > mean(series(fred.T10Y3M), window)`.
- Signal: hold while `(A and B) or (A and C) or (B and C)`, that is, two of three or more.
- Sizing: equal shares of the two, long only, else bills.
- Family: `treasury-value-5y`, so the DSR counts every trial.
- Source: Asness, Moskowitz and Pedersen (2013), `sample_end: 2011-07-31`, `published: 2013`.
- Benchmark: the default, 1/N of the two held long.

The TIPS yield starts in 2003, so with a five-year window the vote can use B only from about 2008.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the parent's and above 1/N's, with fewer switches than the parent, but likely a DSR under the level, since each single measure failed alone and the family now has two trials.

Refuted if the net Sharpe ratio is at or below 1/N's, or at or below the parent's, or the deflated Sharpe ratio is below the harness's level. Yahoo's continuous futures carry roll jumps (#464).

## The result

The test: `scripts/backtest.py treasury-value-composite`, on Yahoo's continuous ZN and ZB futures, with FRED's DGS10, DFII10 and T10Y3M as known then, idle cash at the three-month bill rate and UK tax. The five-year mean of the TIPS yield needs data from 2003, so the record runs from 2008-04-02 to 2026-12-11 (4,705 periods). The family now has two trials, and `--family` reran the parent.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.403 against the level 0.95, over 2 trials. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.000033 a period.

| Metric | Strategy, net | Buy and hold | 1/N |
| --- | --- | --- | --- |
| A year | +1.3% | +1.8% | +1.6% |
| Volatility | 5.3% | 8.1% | |
| Sharpe ratio | +0.01 | +0.09 | +0.05 |
| Max drawdown | −17.3% | −30.4% | −31.1% |

The book held the futures 41% of the time, in four spells. Costs came to 8.0% of capital, 19% of the Sharpe ratio before costs, against 48% in the parent: the vote switched less often, as expected. In the market, its return was no better than the futures' (in-market PSR 0.51; the exposure-matched null puts it at the 43rd percentile).

**After the source.** After the source's sample end, 2011-07-31, the rule's Sharpe ratio was +0.16 against the benchmark's +0.17 over 3,865 periods. The vote added nothing out of sample.

**The thesis did not hold.** It named three refutations: a net Sharpe ratio at or below 1/N's, at or below the parent's, or a DSR under the level. The first and third apply. The Sharpe ratio, +0.01, is above the parent's −0.04 after the family rerun, but the two cover different years (from 2008 here, from 2000 there), so that comparison is weak. The vote cut the drawdown and the costs, but it didn't earn the duration premium better than holding the futures. Like the single measures in the parent and in `ief-real-yield-value` and `ief-real-yield-cpi`, the composite in time-series form gives no edge on US Treasuries. The source's composite was a cross-section of ten countries, which this trial doesn't test.

The parent's verdict stays rejected after the rerun, so its write-up needs no dated note.

## What it did without

- **The paper's composite.** The review doesn't name its three measures or how it combines them. This trial votes on three measures chosen from the review and the repo, with equal weight.
- **A survey inflation forecast.** The TIPS yield stands in for the paper's real yield. It carries a liquidity premium, and it starts in 2003, which cuts seven years from the parent's record.
- **A cross-section.** Two contracts on one curve, against the paper's ten government bond markets.
- **Adjusted futures.** The returns include Yahoo's roll jumps (#464).

## Literature issues opened

None. The main source is reviewed in `docs/literature/value-momentum-everywhere.md`. Campbell and Shiller (1991), cited through `bond-futures-term-spread`, has an open review issue, #1332.
