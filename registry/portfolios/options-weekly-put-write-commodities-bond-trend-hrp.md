# Put-writing with a commodity index and bond trend, under hierarchical risk parity

Draw `draw-1224170930`: an explore draw for a weekly portfolio in the options market. This thesis was written before any test.

The draw suggested five strategies and `hrp` weighting. I use the weighting and two of the strategies: `put-write-variance-ratio`, the only one in the options market, and `commodity-futures-equal-weight-index`. The other three are a crypto calendar rule, a Filecoin rule and a stock-news rule. Their records start in 2021 or later, so they would cut the test to a few years. In their place I add one weekly bond rule, `bond-etf-tsmom-12m`. No portfolio in the registry holds a put-writing rule yet.

## In brief

- **Claim:** A commodity index and a bond trend rule give put-writing a higher Sharpe ratio and less than half of its drawdown.
- **Rule:** Each week, hold the three rules at hierarchical risk parity weights from their last 252 daily returns, with no capital for a rule in bills.
- **Result:** Sharpe +0.30 against buy and hold's +0.15 from 1997 to 2026, with a drawdown of 16% against 48%, and a DSR of 0.949 (#4191); rejected.

## The members

- `put-write-variance-ratio` (weekly): holds `CBOE-PUT`, which is Treasury bills with a one-month at-the-money S&P 500 put sold each month, at a share of min(1, VIX² / RV²). RV is `SPY`'s realised volatility over 21 days. The rest is in bills.
- `commodity-futures-equal-weight-index` (monthly): holds 15 commodity futures long in equal shares.
- `bond-etf-tsmom-12m` (weekly): holds, in equal shares, each of `AGG`, `IEF`, `HYG` and `TLT` whose 12-month total return is above that of bills, and bills otherwise.

I chose the third member by what its rule does: it is long bonds only while they rise. Several other weekly bond rules have about the same description, and I did not compare portfolios of them.

**Hindsight.** Each member's own result was known when this thesis was written. The put rule is a candidate, with a Sharpe ratio over bills of +0.54 from 2007. The other two are rejected: +0.13 from 1997 for commodities, and +0.19 from 2003 for bonds. It is also well known that bonds rose in 2008, and that commodities rose and bonds fell in 2021 and 2022. I have not computed any return or correlation of the mix.

## The claim

From the first day that the put rule holds `CBOE-PUT`, the portfolio has a higher net Sharpe ratio over bills than the put rule alone, and less than half of its maximum drawdown.

## The mechanism

Each member is paid for a different risk, by a different group of people:

- **Put-writing sells insurance against a crash in stocks.** Investors who hold stocks pay more for puts than the puts pay back on average. The seller loses when stocks fall fast.
- **Commodity futures take price risk from producers who hedge.** The holder is hurt by a fall in world demand, and is paid when inflation surprises upwards.
- **Bond trend takes the term premium while it is being paid.** When growth fails, yields fall and long bonds rise for months. When inflation rises, bonds fall for months, and the rule goes to bills.

So the three rules should seldom have their worst year together. A growth shock hurts the first two and helps the third. An inflation shock hurts the first, helps the second, and moves the third to bills. Three weakly related sources of return have a higher Sharpe ratio together than the mean of the three.

**Why hierarchical risk parity.** The put rule and the commodity index both fall when world demand fails. HRP can put them in one cluster and give the bond rule its own branch. It does not invert the covariance matrix, so a noisy correlation does not give extreme weights.

**The weak points:**

- Two of the three members have a low Sharpe ratio alone. The mix is better than the put rule only if the correlations are low enough to pay for that.
- HRP weights by variance, not by expected return. Bonds have the lowest variance, so the weakest premium since 2020 can get most of the capital.
- A member in bills gets weight 0, and its capital moves to the other two. So when the bond rule goes to bills, the portfolio holds only the put rule and commodities, at full size. `options-quarterly-trend-switch-bond-hedge-invvol` had its largest drawdown on such days.

## The sources

- Bollerslev, Tauchen and Zhou (2009), reviewed in `docs/literature/expected-stock-returns-variance-risk-premia.md`: implied variance above realised variance predicts higher stock returns. Their sample ends in December 2007.
- Gorton and Rouwenhorst (2006), reviewed in `docs/literature/commodity-futures-facts.md`: an equal-weighted commodity index earned 5.23% a year over bills from 1959 to 2004, with a monthly correlation of 0.05 with stocks. Against the thesis, the authors' follow-up finds a correlation of 0.52 from 2005 to 2014.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the last 12 months' excess return predicts the next month's, in bonds as in other markets. Their sample ends in 2009.
- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: HRP has a lower variance out of sample than minimum variance or inverse variance. The evidence is a simulation of 10 assets.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: 1/N is hard to beat out of sample. So the write-up compares HRP with 1/N.

No source tests this combination, so there is no `after the source` split.

## What the dependency graph says

The suggested edges of the build as of 2020-01-01 hold none at all. The reports of `TLT` and `ZC` say that the latest build has no usable edge into either ticker, and so does the report of `NG`. `CBOE-PUT` has no report in `docs/tickers/`. The portfolio uses no graph edge.

## The exact rule

- **Members:** the three strategies above, each with the parameters of its registered spec.
- **Weighting:** `hrp`, with `window: 252`. The covariance is that of the members' book returns over the last 252 daily bars. One year is the window of the bond rule itself. No other window is run.
- **Horizon:** weekly, the finest of the members' horizons.
- **Costs and defaults:** the harness's defaults for venue, tax regime and three-month Treasury bills (`DTB3`). Orders are netted across members before costs.

## The result expected, and what refutes it

The commodity rule can trade from 1997, the bond rule from 2003 and the put rule from February 2007. The claim is judged from the first day that the put rule holds `CBOE-PUT`, on the members' returns in the same run.

I expect these five things:

1. While all three are held, the mean weight of the bond rule is above 0.5.
2. The Sharpe ratio over bills on the claim's span is 0.05 to 0.30 above the put rule's.
3. The maximum drawdown on that span is below 17%, which is half of the put rule's 34%.
4. The return a year is below that of the put rule, because there is no leverage.
5. The Sharpe ratio is within 0.10 of that of the three members at a third each.

The claim is refuted if, on its span, the Sharpe ratio over bills is not above the put rule's, or if the maximum drawdown is not below half of the put rule's. The rule will not change after the test, whatever the result.

## The result

The test: `scripts/backtest_portfolios.py --only options-weekly-put-write-commodities-bond-trend-hrp`, once, so the ledger counts 1 trial. The data is as known at the time, from 1997-10-30 to 2026-12-23 (7,344 daily periods). The benchmark is the 20 tickers bought and held. The record is `backtests/portfolios/options-weekly-put-write-commodities-bond-trend-hrp.json`.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.959 against the level 0.95, over 1 trial, so it passes by very little. StepM rejects zero alpha at 10%. The check against the benchmark fails: the monthly Sharpe ratio over bills, after costs and tax, is 0.011 below the benchmark's (one-sided p 0.58).

**Correction, 2026-12-25.** The record was made before the fix of #4138 merged, so its buy and hold was levered. The record was run again at its own time with the fix. Buy and hold's total is now +158.5% in place of +345.9%, and its drawdown is 48% in place of 88%. The monthly Sharpe ratio is now 0.017 above the benchmark's (one-sided p 0.34), so that check still fails, and the verdict is still "candidate". The portfolio's own returns are the same on every day but the last. The benchmark's figures in the text above and in the table below are the old ones. The thesis does not use them. The revision `options-weekly-put-write-half-fixed-weights-buffer` gives the new ones.

**The label does not test the thesis.** Before August 2003 the portfolio is the commodity index alone, and before February 2007 it has no put rule. The thesis fixed the span to judge: from 2007-02-06, the first day that the put rule holds `CBOE-PUT` (5,006 periods).

The Sharpe ratios below are the mean daily return over bills, divided by its standard deviation and annualised. All rows are net of costs and before UK tax, and come from the same record.

| From 2007-02-06 | Total | A year | Volatility | Sharpe over bills | Max drawdown |
| --- | ---: | ---: | ---: | ---: | ---: |
| **The portfolio** | **+75.6%** | **+2.9%** | **6.2%** | **+0.23** | **−13.7%** |
| The put rule alone | +268.2% | +6.8% | 13.1% | +0.45 | −33.5% |
| The commodity rule alone | +35.6% | +1.6% | 14.0% | +0.07 | −62.4% |
| The bond rule alone | +84.5% | +3.1% | 6.3% | +0.27 | −16.6% |
| The members at a third each | +128.0% | +4.2% | 7.2% | +0.39 | −22.3% |
| The benchmark | +21.5% | +1.0% | 36.0% | +0.17 | −88.2% |
| Bills (`DTB3`) | +37.4% | +1.6% | | | 0.0% |

The row of a third each resets each day and pays no extra cost for that. It explains the result, and no choice was made from it.

**Did the thesis hold? No. It is refuted.**

- **The Sharpe ratio is lower by 0.22,** +0.23 against +0.45 for the put rule alone. The 95% interval of the gap is −0.64 to +0.20, from a circular block bootstrap with blocks of 21 days. So the data do not show that the mix is worse, but they give the claim no support.
- **The drawdown half held.** It is 13.7% against 33.5%, which is below half. From 2007-10-10 to 2009-03-09 the portfolio gained 2.9%, and the put rule lost 31.4%. From 2020-02-20 to 2020-03-23 it lost 6.1% against 28.9%.

The five expectations:

| Expected | Result |
| --- | --- |
| Mean weight of the bond rule above 0.5, while all three are held | Yes, 0.61 |
| Sharpe ratio 0.05 to 0.30 above the put rule's | **No**, 0.22 below |
| Drawdown below 17% | Yes, 13.7% |
| Return a year below the put rule's | Yes, +2.9% against +6.8% |
| Sharpe ratio within 0.10 of a third each | **No**, 0.16 below |

**The correlations were low, as the thesis said.** On the span, the put rule had a daily correlation of +0.25 with commodities and −0.13 with the bond rule. Commodities and bonds had −0.06. So the diversification was there. Three other things used it up.

**1. Costs.** Costs take 2.0% of capital a year on the span. Without them the Sharpe ratio is +0.54, and with them it is +0.23. The fees on the fills are 1.0% a year. The 15 futures take 0.65 points of that, from about 770 small trades a year at a mean cost of 47 basis points. The bond funds take 0.32 and `CBOE-PUT` 0.04. The other 1.0% is the cost of the rolls, of the futures and of the Cboe index's monthly put. I did not split it between them.

**2. The moves of the weights.** The members at fixed weights, equal to the portfolio's mean weights on the span (0.24 put, 0.19 commodity, 0.56 bond), have a Sharpe ratio of +0.46. That row pays each member's own costs, but not the cost of changing the weights. So the changes in the weights cost about 1.1 points of return a year, from their trades and their timing together. Even fixed weights only equal the put rule alone.

**3. The weak point that the thesis named.** The bond rule was in bills on 10.5% of the days. The portfolio then held 0.54 in the put rule and 0.41 in commodities. Its volatility was 10.8% on those days, against 5.5% on the others, and its Sharpe ratio was −0.58 against +0.43. The longest such spell ran from 2022-03-29 to 2023-06-20, and the portfolio lost 4.7% in it. That is one spell, so the size of the effect is not well known.

| Sharpe over bills | 2007 to 2009 | 2010 to 2019 | From 2020 |
| --- | ---: | ---: | ---: |
| **The portfolio** | **+0.25** | **+0.44** | **+0.04** |
| The put rule alone | +0.11 | +0.66 | +0.45 |
| The commodity rule alone | −0.03 | −0.29 | +0.53 |
| The bond rule alone | +0.43 | +0.70 | −0.42 |
| A third each | +0.20 | +0.41 | +0.49 |

**HRP held the wrong member after 2020.** It weights by variance, so bonds had 0.44 of the capital from 2020, while the bond rule earned less than bills. In 2022 the portfolio lost 9.0%. The put rule lost 7.0%, the bond rule lost 10.3% and commodities gained 15.3%. The bond rule was fully in bills for most of February and then from the end of March, after most of its loss. So the inflation shock did not work as the mechanism said: the 12-month trend was too slow, and commodities had too little weight before the shock.

**Against 1/N.** The harness's own 1/N run over the full record has a Sharpe ratio over bills of +0.32 against +0.34 here, with a drawdown of 23% against 16%. So HRP gave a smaller drawdown, and no clear gain in the Sharpe ratio.

**A correction to the thesis.** It calls the members' recorded Sharpe ratios "over bills". They are not: the records' `strategy, net` figures are before the bill rate is taken off. For the put rule, the recorded +0.54 is +0.45 over bills. The claim and its test do not change, because both sides are measured over bills here.

**What could come next.** A portfolio `buffer` would cut the small futures trades, and a member in bills could keep its capital in bills. Both ideas come from this result, so each would be a new trial in this family. Neither was run.

**Note, 2026-12-25 (#4191): the verdict is now "rejected", not "candidate".** Yahoo gives some futures a volume of 0 on days when they traded, and the harness made no fill on such a day. Now it reads that volume as unknown and makes the fill. On the same bars, the portfolio's Sharpe ratio goes from +0.32 to +0.30. Its deflated Sharpe ratio goes from 0.959 to 0.949, just under the level of 0.95. The text and tables above are from the earlier run.

## What it had to do without

- **Option quotes before 2008.** The put rule's history starts in 2007, so the claim's span has one long bear market in stocks. `put-write-variance-ratio` lists the option chains from 1990 under `wanted`.
- **Deferred futures contracts.** `commodity-futures-equal-weight-index` lists them under `wanted`.

The portfolio adds no `wanted` entry of its own.

## Literature

Reviews in `docs/literature/` cover all five sources that the thesis cites. So I opened no literature issue. This was an unattended run, and no new source was read.
