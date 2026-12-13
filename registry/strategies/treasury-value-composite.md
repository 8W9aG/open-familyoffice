# Treasury futures when two of three bond value measures say cheap

Draw `draw-1213120832`: a revise draw for a quarterly strategy in the futures market, on `treasury-value-5y`. This thesis was written before any test.

## The claim

One measure of bond value is noisy. Three measures that agree are less noisy. So at the start of each quarter, hold 10-year and 30-year Treasury futures (ZN and ZB) in equal shares while at least two of three value measures say that Treasuries are cheap, and bills otherwise. The book earns more per unit of risk than the parent, `treasury-value-5y`, and more than holding the two futures throughout.

## What failed in the parent

`treasury-value-5y` used only the five-year change in the 10-year yield. It was rejected: a net Sharpe ratio of about 0.09 against the level, a DSR of 0.67, and costs that took 48% of the Sharpe ratio before costs. The source's own Sharpe ratio for that measure is 0.07. The review of the source (`docs/literature/value-momentum-everywhere.md`) gives 0.70 for the real yield and 1.10 for a composite of three measures. This trial addresses the weak measure. It doesn't address the costs, except that a vote of three measures that move slowly should switch less often than one.

## The mechanism

A bond is cheap when its yield is high against its own past (the yield has risen), when its yield is high after inflation (the real yield), or when its yield is high against the short rate (the term spread). Each says that the holder is paid more than usual for duration risk. Each also has its own noise: the five-year change moves with the level of rates, the TIPS yield carries a liquidity premium, and the term spread moves with the policy rate. When two of them agree, the premium is more likely to be real. The ones who lose are the sellers of duration when it is cheap, such as investors who extrapolate a rise in rates.

## The sources

- Asness, Moskowitz and Pedersen (2013), reviewed in `docs/literature/value-momentum-everywhere.md`. Sample end: July 2011, as the review states. Published: 2013. The review gives the composite's Sharpe ratio, 1.10, but doesn't name its three measures, and the authors chose the other measures after the first one failed. So this trial doesn't claim to copy the paper's composite. It uses the paper's stated measure, the real yield that the review names, and the term spread, which `zb-term-spread` uses after Campbell and Shiller (1991).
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
