# A covered call with a credit exit, Treasuries on unemployment and commodities on trend, under hierarchical risk parity

Draw `draw-1230073409`: an explore draw for a quarterly portfolio in the options market. This thesis is committed before any test.

The draw suggested five strategies and `hrp` weighting. I use the weighting and none of the strategies:

- `vix-calls-when-vix-is-steady` is the only one in the options market, and it acts daily. A portfolio acts at its finest member's horizon, so it would make this portfolio daily.
- `bond-etf-heavy-selling-rebound-hourly`, `fomc-eurusd-dollar-short`, `football-favourites-shin-consensus` and `kalshi-hourly-jump-fade` are rejected, and none is quarterly. The last two bet on contracts, which `hrp` cannot weigh.

In their place I use three quarterly rules: `covered-call-lending-standards-trend` in options, `tlt-unemployment-trend` in Treasuries and `commodity-momentum-tsmom` in commodity futures. No portfolio holds the three together.

## The claim

Treasuries held while unemployment rises, and commodities held while they trend up, give the covered-call rule two other sources of return. At hierarchical risk parity weights, the three have a higher net Sharpe ratio over bills than the covered-call rule alone, and a maximum drawdown at least a third smaller.

## The mechanism

- **The covered-call rule is paid for holding stocks and selling volatility.** It leaves only when banks tighten credit and its own year is down. So it takes the first part of each fall.
- **The Treasury rule is paid when growth fails.** Unemployment rises over a year when the economy weakens, and the Federal Reserve then cuts rates. Those quarters are also the ones in which the covered-call rule is in bills or loses.
- **The commodity rule is paid when prices rise for a year.** That is often an inflation shock, in which stocks and Treasuries can fall together.
- **Who loses.** Nobody new. The members' write-ups say who pays each premium. The portfolio claims only that the three risks offset each other.

**What this changes from the last quarterly option portfolio.** `options-quarterly-trend-switch-two-hedges` held a Treasury hedge and commodities while CPI was high. It was refuted, and its write-up gives two causes. CPI was still high when commodities fell in 2008, so the hedge lost 46.7% in five months. In 2022 its Treasury rule was still in the market, because it reads the correlation of bonds and stocks. Here a price trend replaces CPI, and unemployment replaces the correlation.

**Why hierarchical risk parity.** It reads variances and correlations but does not invert the covariance matrix, so a noisy correlation does not give extreme weights.

**The weak points:**

- A member in bills has weight 0, and the others take its capital. When two members are in bills, the third has all of the capital.
- Commodities peaked in July 2008. A 12-month trend read once a quarter is late at such a turn.
- Unemployment lags. In early 2020 it had not risen, so the portfolio had no Treasuries in the crash and could buy them after it, near their peak.
- The commodity futures are unadjusted front contracts (#464), so their returns include roll jumps.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: HRP has a lower variance out of sample than minimum variance or inverse variance. The evidence is a simulation of 10 assets.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: 1/N is hard to beat out of sample. So the write-up compares HRP with 1/N.
- Israelov and Nielsen (2015), reviewed in `docs/literature/covered-calls-uncovered.md`: a covered call holds stocks and sells volatility.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the 12-month trend that two members read.

These are sources of the method or of one member. None tests this combination, so there is no source date to split the backtest at.

**Hindsight.** This is not a blind test. I know the covered-call rule's record: a Sharpe ratio of +0.58 from 1990, with a drawdown of 32%. I also read the results of the two quarterly option portfolios before this one, and I chose the hedges to answer their failures in 2008 and 2022. I chose the Treasury and commodity rules by their rules, and did not open their results. But I know how `TLT` did in 2008, 2020 and 2022, and that commodities rose in 2021 and 2022. So the spec sets `chosen_by_results`. I have not computed any return or correlation of the mix.

## What the dependency graph says

`docs/tickers/TLT.md` and `docs/tickers/ZC.md`, section 4, say that the latest build has no usable edge into `TLT` or `ZC`. `CBOE-BXMD` has no report. The file of suggested edges, from the build as of 2020-01-01, is empty. The portfolio uses no edge.

## The exact rule

- **Members:** `covered-call-lending-standards-trend`, `tlt-unemployment-trend` and `commodity-momentum-tsmom`, each with the parameters of its registered spec. All three are quarterly, so the portfolio is too.
- **Weighting:** `hrp`, with `window: 252`, the window that the option portfolios here already use. No other window is run.
- **Buffer:** none. The weights change only once a quarter.
- **Costs and defaults:** the harness's defaults for venue, tax and bills. Orders are netted across members before costs.

## The result expected, and what refutes it

The covered-call rule starts in 1990, before the others. So I judge the claim on the **shared span**: from the first day that the Treasury rule holds `TLT`, on the members' returns in the same run. All Sharpe ratios are over bills.

I expect these five things on the shared span:

1. The portfolio's Sharpe ratio is 0.05 to 0.30 above the covered-call rule's.
2. Its maximum drawdown is at least a third smaller than the covered-call rule's.
3. Its return a year is below the covered-call rule's, because there is no leverage.
4. In 2022 it loses less than the covered-call rule.
5. Its Sharpe ratio is within 0.10 of that of the three members at a third each.

The claim is refuted if the Sharpe ratio is not above the covered-call rule's, or if the maximum drawdown is not at least a third smaller. The rule will not change after the test, whatever the result.
