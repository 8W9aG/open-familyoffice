# The option trade that paid last month, with Treasuries on jobless claims and gold on trend, under hierarchical risk parity

Draw `draw-1229230555`: an explore draw for a weekly portfolio in the options market. This thesis is committed before any test.

The draw suggested three strategies and `hrp` weighting. I use the weighting and one of the strategies, `option-overlay-momentum-one-month`, the only one in the options market. I leave out the other two:

- `football-draw-prone-teams-long-window` is rejected, with a return of 0.6% a year, below bills.
- `ihe-vix-vol-managed-trend` is rejected, with a return of 2.9% a year. It holds a US stock fund, so it adds no second source of return.

In their place I add two weekly rules from other markets, `ief-jobless-claims-trend` and `gold-dollar-trend-12m`. No portfolio holds any of the three members yet.

## In brief

- **Claim:** Treasuries held on jobless claims and gold held on trend lift the option rule's Sharpe ratio and more than halve its drawdown.
- **Rule:** Each week, hold the three rules at hierarchical risk parity weights from their last 252 daily returns, with no capital for a rule in bills.
- **Result:** Sharpe +0.62 against buy and hold's +0.54 from 1986 to 2026, with a drawdown of 32% against 36%; candidate.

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

## The result

The test: `scripts/backtest_portfolios.py --only options-weekly-overlay-claims-gold-hrp`, once, so the ledger counts 1 trial. The data is as known at 2026-12-29T23:09:38Z, from 1986-06-23 to 2026-12-28 (10,205 daily periods). The benchmark is the six tickers bought and held. The record is `backtests/portfolios/options-weekly-overlay-claims-gold-hrp.json`.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, over 1 trial. Two checks keep the portfolio from "paper trade":

- **The excess check.** The monthly Sharpe ratio over bills, after costs and tax, is 0.016 below the benchmark's (one-sided p 0.72).
- **The member selection check.** Gold was chosen with knowledge of its rise, and no period ends after the choice on 2026-12-29.

**Did the thesis hold? No. It is refuted, by the drawdown.** The claim had two parts, and it needed both. They are judged on the shared span, from 2005-11-22, the first day that the gold rule holds `GLD` (5,306 periods).

| Claim, on the shared span | Needed | Result |
| --- | --- | --- |
| Sharpe ratio over bills against the option rule's | above +0.58 | Yes, +0.81 |
| Maximum drawdown | below 18.5%, half of 37.0% | **No**, 19.8% |

All rows are net of costs and before UK tax, and come from the same record.

| From 2005-11-22 | Total | A year | Volatility | Sharpe over bills | Max drawdown |
| --- | ---: | ---: | ---: | ---: | ---: |
| **The portfolio** | **+575.4%** | **+9.5%** | **9.6%** | **+0.81** | **−19.8%** |
| The option rule alone | +602.3% | +9.7% | 14.8% | +0.58 | −37.0% |
| The Treasury rule alone | +61.6% | +2.3% | 4.3% | +0.14 | −12.2% |
| The gold rule alone | +302.1% | +6.8% | 16.8% | +0.37 | −45.9% |
| The members at a third each | +303.7% | +6.8% | 7.6% | +0.68 | −18.0% |
| The benchmark | +385.2% | +7.8% | 9.9% | +0.63 | −23.6% |
| Bills (`DTB3`) | +45.6% | +1.8% | | | 0.0% |

The row of a third each resets each day and pays no extra cost for that. It explains the result, and no choice was made from it.

The five expectations:

| Expected | Result |
| --- | --- |
| Sharpe ratio 0.05 to 0.30 above the option rule's | Yes, 0.23 above |
| Drawdown below half of the option rule's | **No**, 19.8% against 18.5% |
| Return a year below the option rule's | Yes, +9.5% against +9.7% |
| Sharpe ratio within 0.10 of a third each | **No**, 0.13 above |
| Costs below 1% a year | Yes, but only just: 0.98% |

**The gain in the Sharpe ratio is not certain.** Each gap has a 95% interval from a circular block bootstrap, with 5,000 draws in blocks of 63 days:

| The portfolio's Sharpe ratio less that of | Gap | 95% interval |
| --- | ---: | --- |
| The option rule alone | +0.23 | −0.14 to +0.57 |
| The members at a third each | +0.13 | −0.15 to +0.40 |
| The benchmark | +0.18 | −0.13 to +0.47 |

**Against 1/N.** The harness's own 1/N run keeps an idle member's share in bills. Over the full record its Sharpe ratio over bills is +0.59 against +0.62 here, with a drawdown of 18% against 32%. So HRP gave no clear gain in the Sharpe ratio, and a larger drawdown.

**Where the gain came from: 2008.** From 2007-10-10 to 2009-03-09 the option rule lost 37.0% and the portfolio gained 4.6%. Jobless claims were rising, so the Treasury rule had 0.75 of the capital on average and gained 17.0%. From 2020 the portfolio has no advantage:

| Sharpe over bills | 2005 to 2009 | 2010 to 2019 | From 2020 |
| --- | ---: | ---: | ---: |
| **The portfolio** | **+0.82** | **+0.86** | **+0.74** |
| The option rule alone | +0.17 | +0.77 | +0.75 |
| The Treasury rule alone | +0.45 | +0.52 | −0.52 |
| The gold rule alone | +0.51 | +0.10 | +0.58 |
| A third each | +0.61 | +0.67 | +0.77 |

**Where the drawdown came from: 2022.** It ran from 2021-12-27 to 2022-10-14. The thesis named this weak point. From 2022-01-03 to 2022-10-12 the option rule lost 20.1%, the gold rule 10.2% and the Treasury rule 7.3%, and the portfolio lost 19.1%. The Treasury rule had 0.31 of the capital in those months. Claims were rising while the Federal Reserve raised rates, so the news that should lift Treasuries did not.

**February 2020 was not the weak point that I expected.** The Treasury rule was in bills from 2020-02-20 to 2020-03-23, as the thesis feared. But the portfolio gained 4.7%, because the option rule itself gained 7.5%.

**The weights jump with the claims signal.** The Treasury rule went in or out of the market 110 times on the span. While it was in, on 35% of the days, it had 0.70 of the capital on average and the option rule had 0.20. While it was out, the option rule had 0.70. Those days of change carry 64% of the trading costs. The buffer can't stop these trades, because they are far larger than a quarter of a position.

**The costs are probably too high, but they do not decide the result.** `IEF` has no registered spread, so the harness estimates one from daily price ranges. #1838 plans to register the quoted spread. After I saw the result, I ran the portfolio again with `TLT`'s registered spread of 1 bp on `IEF`. On the shared span, costs fall from 0.98% to 0.73% a year and the Sharpe ratio rises from +0.81 to +0.83. The drawdown is 19.5%, still above the 18.5% that the claim needed. This run changes no record and no verdict.

**A limit of the weighting in 2006 and 2007.** HRP reads the last 252 closes of each index that a member holds now. `CBOE-VXTH` starts on 2006-03-31. So in its first year, the option rule had weight 0 whenever it held that index: 147 days, the last on 2007-04-09. The portfolio was then in gold and Treasuries alone. In the longest such spell, from 2006-09-06 to 2007-03-05, it lost 3.0% and the option rule gained 6.3%. The refutation does not depend on this. From 2007-06-01 the Sharpe ratio is +0.82 against +0.56, and the two drawdowns are the same as in the table.

**Before the shared span** the portfolio is mostly the option rule alone, so the record's drawdown of 32% is not a test of the mix.

**What could come next.** Two changes come from this result, and each would be a new trial in this line. Neither was run:

- `ief-jobless-claims-easing` also asks that the 2-year yield is falling. It could keep Treasuries out of the portfolio while the Federal Reserve raises rates.
- Fixed weights, with an idle member's share in bills, would end the jumps in the weights.

## What it had to do without

- **A quoted spread for `IEF` (#1838).** The recorded costs use an estimate.
- **Options data before 1986, and VIX calls before 2006.** The shared span has one long bear market in stocks, and the result rests on it. `option-overlay-momentum-one-month` lists VIX option quotes under `wanted`.

The portfolio adds no `wanted` entry of its own. The thesis cites no source without a review here. The search for ideas found one work to review: Devanathan, Tzikas and Boyd (2026), on simple stock, bond and gold portfolios (#4920).
