# A covered call with a credit exit, Treasuries on unemployment and commodities on trend, under hierarchical risk parity

Draw `draw-1230073409`: an explore draw for a quarterly portfolio in the options market. This thesis is committed before any test.

The draw suggested five strategies and `hrp` weighting. I use the weighting and none of the strategies:

- `vix-calls-when-vix-is-steady` is the only one in the options market, and it acts daily. A portfolio acts at its finest member's horizon, so it would make this portfolio daily.
- `bond-etf-heavy-selling-rebound-hourly`, `fomc-eurusd-dollar-short`, `football-favourites-shin-consensus` and `kalshi-hourly-jump-fade` are rejected, and none is quarterly. The last two bet on contracts, which `hrp` cannot weigh.

In their place I use three quarterly rules: `covered-call-lending-standards-trend` in options, `tlt-unemployment-trend` in Treasuries and `commodity-momentum-tsmom` in commodity futures. No portfolio holds the three together.

## In brief

- **Claim:** Treasuries held on unemployment and commodities held on trend raise the covered-call rule's Sharpe ratio and cut its drawdown by a third.
- **Rule:** Each quarter, hold the three rules at hierarchical risk parity weights from their last 252 daily returns, with no capital for a rule in bills.
- **Result:** Sharpe +0.55 against buy and hold's +0.51 from 1986 to 2026, with a drawdown of 22% against 39%; candidate.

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

## The result

The test: `scripts/backtest_portfolios.py --only options-quarterly-credit-exit-unemployment-trend-hrp`, once, so the ledger counts 1 trial. The data is as known at 2026-12-30T07:36:41Z, from 1986-06-23 to 2026-12-29 (10,220 daily periods). The benchmark is the nine tickers held from the start and reset each quarter. The record is `backtests/portfolios/options-quarterly-credit-exit-unemployment-trend-hrp.json`.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, over 1 trial. Three checks fail:

- **The excess check.** The monthly Sharpe ratio over bills, after costs and tax, is 0.002 below the benchmark's (one-sided p 0.53).
- **The member selection check.** No period ends after the choice on 2026-12-30.
- **The pool check.** The portfolio does no better than random timing at the same exposure (p 0.47), so it does not qualify for the shared pool.

**Did the thesis hold? Yes, but only just, and not by enough to act on.** Both parts are judged on the shared span, from 2002-10-02, the first day that the Treasury rule holds `TLT` (6,109 periods).

| Claim, on the shared span | Needed | Result |
| --- | --- | --- |
| Sharpe ratio over bills against the covered-call rule's | above +0.51 | Yes, +0.53 |
| Maximum drawdown | at most 21.5%, two thirds of 32.3% | Yes, 20.8% |

All rows are net of costs and before UK tax, and come from the same record. The Sharpe ratios are the mean daily return over bills, divided by its standard deviation and annualised.

| From 2002-10-02 | Total | A year | Volatility | Sharpe over bills | Max drawdown |
| --- | ---: | ---: | ---: | ---: | ---: |
| **The portfolio** | **+320.1%** | **+6.1%** | **8.5%** | **+0.53** | **−20.8%** |
| The covered-call rule alone | +511.7% | +7.8% | 12.9% | +0.51 | −32.3% |
| The Treasury rule alone | +50.5% | +1.7% | 8.4% | +0.03 | −26.8% |
| The commodity rule alone | +365.7% | +6.6% | 10.3% | +0.49 | −37.1% |
| The members at a third each | +282.7% | +5.7% | 6.5% | +0.62 | −15.0% |
| The benchmark | +309.1% | +6.0% | 12.7% | +0.38 | −39.3% |
| Bills (`DTB3`) | +53.8% | +1.8% | | | |

The row of a third each resets each day and pays no extra cost for that. It explains the result, and no choice was made from it.

The five expectations:

| Expected | Result |
| --- | --- |
| Sharpe ratio 0.05 to 0.30 above the covered-call rule's | **No**, 0.03 above |
| Drawdown at least a third smaller | Yes, 36% smaller |
| Return a year below the covered-call rule's | Yes, +6.1% against +7.8% |
| A smaller loss in 2022 | Yes, −3.8% against −18.9% |
| Sharpe ratio within 0.10 of a third each | Yes, 0.08 below |

**The gain in the Sharpe ratio is noise.** Each gap has a 95% interval from a circular block bootstrap, with 5,000 draws in blocks of 63 days. All three hold zero:

| The portfolio's Sharpe ratio less that of | Gap | 95% interval |
| --- | ---: | --- |
| The covered-call rule alone | +0.03 | −0.30 to +0.33 |
| The members at a third each | −0.08 | −0.24 to +0.08 |
| The benchmark | +0.15 | −0.16 to +0.48 |

**HRP did not beat equal shares.** A third each has a higher Sharpe ratio and a smaller drawdown on the shared span. The harness's own 1/N run keeps an idle member's share in bills. Over the full record its Sharpe ratio over bills is +0.56 against +0.54 here, with a drawdown of 15% against 22%.

**The weights went to the member that holds the most bills.** A least-squares fit of the portfolio's daily returns on its members' gives the weights in each quarter. On average the commodity rule had 0.64 of the capital, the covered-call rule 0.29 and the Treasury rule 0.07. In 26 of 97 quarters the commodity rule had 0.80 or more. That rule caps each future at 20% and keeps the rest in bills: its own record has a mean gross exposure of 59%. So when few commodities trend up, its volatility is low and HRP gives it more capital, most of which is then in bills. From 2010 to 2019 its volatility in the market was 7.9%, against 12.6% for the covered-call rule. The thesis did not name this weak point.

**That is why the middle decade failed:**

| Sharpe over bills | 2002 to 2009 | 2010 to 2019 | From 2020 |
| --- | ---: | ---: | ---: |
| **The portfolio** | **+0.92** | **+0.39** | **+0.37** |
| The covered-call rule alone | +0.48 | +0.74 | +0.29 |
| The Treasury rule alone | +0.12 | +0.44 | −0.31 |
| The commodity rule alone | +0.82 | −0.06 | +0.70 |
| A third each | +0.83 | +0.70 | +0.41 |

From 2010 to 2019 the commodity rule lost 1.5% with two thirds of the capital, and the portfolio returned 3.2% a year against the covered-call rule's 9.6%. The gain over the covered-call rule comes from the first years, when commodities rose.

**The two changes from the last quarterly option portfolio did what they should, in part:**

| | Portfolio | Covered-call rule | Treasury rule | Commodity rule |
| --- | ---: | ---: | ---: | ---: |
| 2007-10-10 to 2009-03-09 | +6.4% | −6.3% | +15.3% | +2.5% |
| 2008-07-02 to 2008-12-05 | −6.3% | +0.5% | +22.2% | −20.8% |
| 2020-02-20 to 2020-03-23 | −18.7% | −32.3% | +0.1% | −11.1% |
| 2022 | −3.8% | −18.9% | +2.0% | +5.9% |
| 2025-02-19 to 2025-04-08 | −7.2% | −17.3% | +0.9% | −2.1% |

- **2008.** The price trend was late, as the thesis feared. The commodity rule lost 20.8% in five months, against 46.7% for the CPI rule in the earlier portfolio. Treasuries made up for part of it.
- **2022.** Unemployment was falling, so the Treasury rule was in bills for the whole year. The earlier portfolio lost 9.8% that year.
- **February 2020 is the largest drawdown.** Unemployment had not risen yet, so the portfolio held no Treasuries. Commodities fell with stocks.

**The Treasury rule added little.** It was in the market on 34% of the days. Its Sharpe ratio is +0.03, and its worst loss came from December 2008 to June 2009, when it bought after yields had already fallen. Unemployment lags, so it is late at both ends.

**Costs** take 10% of the Sharpe ratio before costs, within the harness's limit of a third.

**Before the shared span** the portfolio is mostly the covered-call rule alone, then commodities from October 2001. So the record's full-span figures are not a test of the mix.

**What could come next.** Two changes come from this result, and each would be a new trial in this line. Neither was run:

- Weigh each member by the volatility of what it holds, not of its book with bills in it. Then a member that is partly in bills gets no extra capital.
- Equal shares, with an idle member's share in bills.

## What it had to do without

- **Futures prices without roll jumps (#464).** The commodity rule reads Yahoo's unadjusted front contracts, and it has most of the capital. `commodity-momentum-tsmom` lists contract-level data under `wanted`.
- **A growth signal that leads.** `tlt-unemployment-trend` lists the Survey of Professional Forecasters under `wanted`.
- **A second long bear market in stocks.** The shared span starts at the end of the fall of 2000 to 2002, so it has only that of 2007 to 2009.

The portfolio adds no `wanted` entry of its own.

## Literature

Reviews in `docs/literature/` cover all four sources that the thesis cites. So I opened no literature issue. This was an unattended run, and no new source was read.
