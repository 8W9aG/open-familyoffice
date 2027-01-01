# A covered call sized by its variance, VIX calls on a flat curve, and trend, under hierarchical risk parity

Draw `draw-0101125201`: an explore draw for a monthly portfolio in the options market. This thesis is committed before any test.

The draw suggested four strategies and `hrp` weighting. I use the weighting and two of the strategies: `vix-calls-when-curve-flat` and `time-series-momentum-long-capped-risk-sixth`. I leave out the other two:

- `pltr-gld-btc-triad` holds a stock that was picked after its rise. Its gold and Bitcoin are in the trend rule already.
- `vnq-sell-on-stress-and-downtrend` is rejected. It is weekly, and US property falls with stocks.

I add `covered-call-variance-managed`, a monthly rule that sells options. No portfolio holds any of the three members yet.

## The claim

From the first day that all three members trade, the portfolio has a higher net Sharpe ratio over bills than each of its three members alone.

## The mechanism

Each member is paid for a different thing, and each loses in a different kind of market:

- **The seller of options** is `covered-call-variance-managed`. It holds the S&P 500 with a one-month 30-delta call sold against it (`CBOE-BXMD`), and holds less of it after a month of high variance. It is paid for stock risk and for short volatility. It loses in a crash that starts from a calm market, because it cuts only at the next month.
- **The buyer of options** is `vix-calls-when-curve-flat`. It holds the S&P 500 all the time, and adds VIX calls while the VIX curve is flat (`CBOE-VXTH` in place of `SPY`). It is paid for stock risk. Its calls pay in a fast crash and do nothing in a slow fall.
- **The trend rule** is `time-series-momentum-long-capped-risk-sixth`. It holds each of `SPY`, `TLT`, `GLD`, `USO`, `EURUSD` and `BTC-USD` that has risen over a year, at no more than a sixth each. It is paid for the slow reaction of prices to news. It loses when trends turn fast, and it leaves an asset that falls slowly.
- **Who loses.** Nobody new. The members' write-ups say who pays each premium. The portfolio claims only that the three risks are not the same one.

**Why hierarchical risk parity.** The first two members are both mostly the S&P 500. Inverse volatility would give that one risk two shares. HRP reads the correlation, so it should put the two in one cluster and give the trend rule the other half of the risk.

**The weak points:**

- Two of the three members are long US stocks nearly all the time, and the trend rule holds `SPY` too after a good year. So the three can fall together.
- The trend rule has the lowest volatility. HRP can give it most of the capital, and the portfolio is then mostly one member that is rejected.
- HRP doesn't read returns. It can't know that a member earns less than the others.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: HRP has a lower variance out of sample than minimum variance or inverse variance. The evidence is a simulation of 10 assets.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: 1/N is hard to beat out of sample. So the write-up compares HRP with a third each.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the source of the trend rule.
- Moreira and Muir (2017), reviewed in `docs/literature/volatility-managed-portfolios.md`: the source of the covered call's scale.

These are sources of the method or of one member. None tests this combination, so there is no source date to split the backtest at.

**Hindsight.** This is not a blind test. I read the results of the three members before I chose the third one. In their records, the covered call has a Sharpe ratio of +0.62 and a drawdown of 17% from 1986, the VIX-call rule +0.75 and 33% from 2009, and the trend rule +0.64 and 19% from 1994. The trend rule is rejected, after 35 trials in its family. I know that it had a Sharpe ratio of +0.94 after 2009 before bills are taken off. I know that it gained 1.4% in 2022, and that it lost 10.9% in 2018 and 2.8% in the spring of 2020. So the spec sets `chosen_by_results`. I have not computed any return or correlation of the mix.

## What the dependency graph says

The reports on `TLT`, `GLD`, `USO`, `EURUSD` and `BTC-USD` in `docs/tickers/` say that the latest build has no usable edge into any of them. `SPY`, `CBOE-BXMD` and `CBOE-VXTH` have no report. The suggested edges of the build as of 2020-01-01 are an empty list. The portfolio uses no edge.

## The exact rule

- **Members:** `covered-call-variance-managed`, `vix-calls-when-curve-flat` and `time-series-momentum-long-capped-risk-sixth`, all monthly, each with the parameters of its registered spec.
- **Weighting:** `hrp`, with `window: 252`, the window that the other option portfolios use. No other window is run.
- **Buffer:** none. All members trade once a month, so there is little turnover to save.
- **Costs and defaults:** the harness's defaults for venue, tax and bills. Orders are netted across members before costs.

## The result expected, and what refutes it

The members start in different years: the covered call in 1986, the trend rule in 1994 and the VIX-call rule in 2009. So I judge the claim on the **shared span**: from the first day that the VIX-call rule is in the market, on the members' returns in the same run. All Sharpe ratios are over bills.

I expect these five things on the shared span:

1. The portfolio's Sharpe ratio is 0.00 to 0.15 above that of the best member.
2. Its maximum drawdown is smaller than that of the covered call and that of the VIX-call rule.
3. Its return a year is below that of the VIX-call rule.
4. The mean weight of the trend rule is above a half.
5. Its Sharpe ratio is within 0.10 of that of the three members at a third each.

The claim is refuted if the portfolio's Sharpe ratio is not above that of each member. The rule will not change after the test, whatever the result.
