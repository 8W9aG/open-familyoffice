# The option trade that paid last month, with Treasuries on jobless claims and gold on trend, under hierarchical risk parity

Draw `draw-1229230555`: an explore draw for a weekly portfolio in the options market. This thesis is committed before any test.

The draw suggested three strategies and `hrp` weighting. I use the weighting and one of the strategies, `option-overlay-momentum-one-month`, the only one in the options market. I leave out the other two:

- `football-draw-prone-teams-long-window` is rejected, with a return of 0.6% a year, below bills.
- `ihe-vix-vol-managed-trend` is rejected, with a return of 2.9% a year. It holds a US stock fund, so it adds no second source of return.

In their place I add two weekly rules from other markets, `ief-jobless-claims-trend` and `gold-dollar-trend-12m`. No portfolio holds any of the three members yet.

## The claim

Treasuries held on labour-market news and gold held on trend give the option rule two other sources of return. At hierarchical risk parity weights, the three have a higher net Sharpe ratio over bills than the option rule alone, and less than half of its maximum drawdown.

## The mechanism

- **The option rule is paid for holding stocks.** It holds two of four Cboe indices, and each of the four holds the S&P 500. The rule only changes the option trade on top: calls sold, puts bought or VIX calls bought. So it is always in the market, and it loses in a long fall of stocks.
- **The Treasury rule is paid when growth fails.** It holds `IEF` while initial jobless claims trend up. The Federal Reserve answers a weak labour market with lower rates. Those are the months when stocks tend to fall.
- **The gold rule is paid when the dollar or real rates fall.** It holds `GLD` unless the dollar is above its trend and gold is down on the year. `docs/tickers/GLD.md` gives gold a beta to `SPY` near zero.
- **Who loses.** Nobody new. The members' write-ups say who pays each premium. The portfolio claims only that the three risks offset each other.

**Why hierarchical risk parity.** It reads variances and correlations but does not invert the covariance matrix, so a noisy correlation does not give extreme weights.

**Why a buffer.** `options-weekly-put-write-commodities-bond-trend-hrp` used the same weighting and failed. Its weights moved each week, and costs took 2.0% a year, mostly from futures. Here there are no futures, and a position stays when its target is within a quarter of its size.

**The weak points:**

- A member in bills has weight 0, and the others take its capital. While claims fall, the portfolio is the option rule and gold at full size. A crash that comes before claims rise, as in February 2020, finds no Treasuries in the portfolio.
- HRP weights by variance. While the Treasury rule is on, it can take more than half of the capital, whether or not it earns anything.
- In 2022 stocks and Treasuries fell together. If claims rose then, the Treasury rule added to the loss.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: HRP has a lower variance out of sample than minimum variance or inverse variance. The evidence is a simulation of 10 assets.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: 1/N is hard to beat out of sample. So the write-up compares HRP with 1/N.
- Ludvigson and Ng (2009), reviewed in `docs/literature/macro-factors-bond-risk-premia.md`: a factor of output and employment predicts Treasury excess returns.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the 12-month trend that the gold rule reads.

These are sources of the method or of one member. None tests this combination, so there is no source date to split the backtest at.

**Hindsight.** This is not a blind test. I know the option rule's record: a Sharpe ratio of +0.57 from 1986, before bills are taken off, with a drawdown of 37%. I chose the other two by their rules and did not open their records or their write-ups. But I know that gold rose strongly from 2005 to 2011 and again from 2023, that Treasuries rose in 2008, and that gold helped earlier option portfolios here. The gold rule is itself a revision of a rule that failed. So the spec sets `chosen_by_results`. I have not computed any return or correlation of the mix.

## What the dependency graph says

`docs/tickers/GLD.md`, section 4, says that the latest build has no usable edge into `GLD`. `IEF` and the four Cboe indices have no report. The suggested edges of the build as of 2020-01-01 hold none for these tickers. The portfolio uses no edge.

## The exact rule

- **Members:** `option-overlay-momentum-one-month` (monthly), `ief-jobless-claims-trend` (weekly) and `gold-dollar-trend-12m` (weekly), each with the parameters of its registered spec.
- **Weighting:** `hrp`, with `window: 252`, the window that the option portfolios here already use. No other window is run.
- **Buffer:** 0.25, the value that the two buffered option portfolios use. No other value is run.
- **Horizon:** weekly, the finest of the members' horizons.
- **Costs and defaults:** the harness's defaults for venue, tax and bills. Orders are netted across members before costs.

## The result expected, and what refutes it

The option rule starts in 1986, long before the funds. So I judge the claim on the **shared span**: from the first day that the gold rule holds `GLD`, on the members' returns in the same run. All Sharpe ratios are over bills.

I expect these five things on the shared span:

1. The portfolio's Sharpe ratio is 0.05 to 0.30 above the option rule's.
2. Its maximum drawdown is below half of the option rule's.
3. Its return a year is below the option rule's, because there is no leverage.
4. Its Sharpe ratio is within 0.10 of that of the three members at a third each.
5. Costs take less than 1% of capital a year.

The claim is refuted if the Sharpe ratio is not above the option rule's, or if the maximum drawdown is not below half of the option rule's. The rule will not change after the test, whatever the result.
