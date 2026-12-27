# Three weekly currency rules and gold's real value, under inverse-volatility weights

Draw `draw-1225061800`: an explore draw for a weekly portfolio in the currency market. This thesis was written before any test.

The draw suggested `fx-negative-skew-side`, `gold-real-value-zscore`, `hyg-vol-target-hourly` and `tlt-auction-cycle`, with `inverse_volatility` weighting. The weighting is the draw's own.

## In brief

- **Claim:** Inverse-volatility weights give four rules on currencies and gold a higher Sharpe ratio over cash than each rule alone.
- **Rule:** Each week, hold three currency rules chosen by their own records, and one gold value rule, in inverse proportion to their positions' 252-day volatility.
- **Result:** Sharpe +0.54 against buy and hold's +0.15 from 1996 to 2026, with a drawdown of 8.5% against 32%, capped because the members were chosen by their own records (#4253); candidate.

## The members

Two rules choose the members:

1. **Every family of weekly strategies that trades a US dollar pair or its future, and has a member with a Sharpe ratio over bills above zero in its own record.** Each family gives its member with the highest Sharpe ratio. The other weekly currency families have only negative Sharpe ratios.
2. **Every suggested strategy that acts weekly or less often.** Only `gold-real-value-zscore` does. The other three act daily or hourly, so each would make the portfolio finer than the draw's weekly horizon.

They give four members:

| Member | Acts | What it holds | Sharpe over bills, own record |
| --- | --- | --- | ---: |
| `gold-dollar-trend-long-dollar` | weekly | `GLD`, but short `EURUSD` when the dollar index is at or above its 126-day mean and gold is at or below its own | +0.59 |
| `euro-futures-speculator-extremes-weekly` | weekly | `6E` long or short with the speculators, when their net position is more than one standard deviation from its three-year mean, and bills otherwise | +0.24 |
| `fx-illiquid-minus-liquid` | weekly | the two most volatile of seven currencies long against the dollar, and the two calmest short | +0.12 |
| `gold-real-value-zscore` | quarterly | `GLD` while its price over US CPI is below its five-year mean, and bills otherwise | +0.27 |

**This choice carries hindsight.** The first rule reads the members' results over the same years that this test uses. So the portfolio's Sharpe ratio is biased upward, and the trial count of 1 does not correct that. A good result here would need new data to confirm it. The three weekly members have verdicts "candidate", "rejected" and "rejected", and `gold-real-value-zscore` is rejected.

## The claim

With weights in inverse proportion to each member's volatility, the four rules give a portfolio whose Sharpe ratio over cash is higher than that of each member alone in the same run.

## The mechanism

- **Four signals from four kinds of data.** They are the trend of the dollar and gold, the futures positions of speculators, the rank of currencies by volatility, and gold's price against consumer prices. If each earns a premium of its own, their gains and losses should come at different times.
- **Two currency members are close to neutral in the dollar.** `fx-illiquid-minus-liquid` is long and short in equal halves, and the speculator rule goes both ways. So neither should move much with gold.
- **Trend and value on gold disagree.** The value rule buys gold after it fell for years, and the trend rule sells it while it falls. They should hold gold together only in a recovery.
- **Equal risk keeps gold small.** Gold is about four times as volatile as the long and short currency book. Equal weights would leave a portfolio of gold with some currencies added.

Who loses: hedgers in currency futures who pay speculators to take their risk, holders of volatile currencies who pay to leave them in a crisis, and holders of gold who stay in while the dollar rises.

**The weak point.** The weights add to 1, with no leverage. So the calmest member, `fx-illiquid-minus-liquid`, gets the most capital, and it has the lowest Sharpe ratio of the four. The portfolio can beat its best member only if the correlations are close to zero and the other three earn as they did. The two gold members also share one asset, so four members are fewer than four independent bets.

## The sources

- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`: inverse volatility is the equal-risk-contribution portfolio when the correlations are equal.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: estimated weights often do no better than equal ones out of sample. So a rule that estimates only volatilities is the cautious choice.
- The members' sources, as each member's spec gives them: Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`; Mancini, Ranaldo and Wrampelmeyer (2013), reviewed in `docs/literature/fx-liquidity.md`; Tornell and Yuan (2012) (#1800); and Erb and Harvey (2013) (#1075).

No source tests this combination, so there is no `after the source` split.

## What the dependency graph says

Nothing that the rule uses. Section 4 of `docs/tickers/GLD.md`, `docs/tickers/EURUSD.md` and `docs/tickers/CADUSD.md` reports no usable edge into those tickers in the latest build. The other tickers have no research report under the symbol that the members trade. The portfolio uses no graph edge.

## The exact rule

- **Members:** the four strategies above, each with the parameters of its registered spec.
- **Weighting:** `inverse_volatility`, with `window: 252`. At each decision, a member's volatility is that of the positions it holds now, over the last 252 daily bars. A member in bills has weight 0, and the others share its capital. No other window is run.
- **Horizon:** weekly, the finest horizon of the members. The quarterly member keeps its positions between its own decisions, and the weights are set again each week.
- **Costs and defaults:** the harness's defaults for venue, tax regime and three-month Treasury bills (`DTB3`). Orders are netted across members before costs.

## The result expected, and what refutes it

Expected: the claim does not hold. I expect these four things:

1. The portfolio's Sharpe ratio over cash is between +0.1 and +0.5, below that of `gold-dollar-trend-long-dollar`.
2. `fx-illiquid-minus-liquid` has the largest mean weight.
3. The mean pairwise correlation of the members' daily returns is below +0.2, and the largest is between the two gold members.
4. The verdict is `rejected`.

The claim is refuted if the portfolio's Sharpe ratio over cash is not above that of every member alone in the same run. The rule will not change after the test, whatever the result.

## The result

The test: `scripts/backtest_portfolios.py --only fx-weekly-positive-rules-gold-value-invvol`, once, so the ledger counts 1 trial. The data is as known at the time, from 1996-11-01 to 2026-12-24 (8,681 daily periods). The benchmark is the nine tickers bought and held. The record is `backtests/portfolios/fx-weekly-positive-rules-gold-value-invvol.json`.

**Verdict label: paper trade.** The deflated Sharpe ratio is 0.999 against the level 0.95, over 1 trial. StepM rejects zero alpha at 10%. The monthly Sharpe ratio over bills is 0.108 above the benchmark's (one-sided p 0.048). The result is before UK tax, because the tax rules here don't cover shorts.

**Don't rely on this label. It depends on a mistake in the choice of members.**

### The mistake

The first rule of choice takes every weekly currency family that has a member with a Sharpe ratio above zero in its own record. I read the ratios from the write-ups' summaries, not from the records. The summary of `fx-majors-tsmom` says −0.08, but its record in `backtests/` says +0.03. So the rule should have taken it as a fifth member. The same slip made some ratios in the members' table differ from the records, which say +0.58, +0.31, +0.12 and +0.28, in the table's order. Those differences change no choice.

After the test, I ran the five members that the rule gives, through the same harness with the same weighting and window. That is a second trial. It has no page of its own, because it was run only to check this one.

| Full run, before UK tax | The four, as registered | The five, as the rule says |
| --- | ---: | ---: |
| **Verdict** | **paper trade** | **candidate** |
| Return a year | +4.8% | +4.3% |
| Sharpe ratio over bills | +0.54 | +0.33 |
| Max drawdown | −8.5% | −24.0% |
| Deflated Sharpe ratio, 1 trial | 0.999 | 0.965 |
| Deflated Sharpe ratio, with both runs as trials | 0.995 | 0.918 |
| Monthly Sharpe gap to its benchmark, one-sided p | 0.048 | 0.317 |

With the fifth member, the check against the benchmark fails. With both runs counted, the deflated Sharpe ratio of the five is also under the level of 0.95. So one member with a ratio of +0.03 decides the label.

### Against its members

The Sharpe ratios below are the mean daily return over bills, divided by its standard deviation and annualised by each span's own number of periods a year. So the portfolio's +0.54 here is the record's +0.55. All rows are net of costs and before UK tax, and come from the same record.

| | Full run: a year | Sharpe | Max drawdown | From 2005-05-17: a year | Sharpe | Max drawdown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **The portfolio** | **+4.8%** | **+0.54** | **−8.5%** | **+4.5%** | **+0.53** | **−8.5%** |
| `gold-dollar-trend-long-dollar` alone | +8.2% | +0.48 | −43.5% | +10.1% | +0.56 | −43.5% |
| `euro-futures-speculator-extremes-weekly` alone | +3.8% | +0.29 | −13.6% | +2.9% | +0.20 | −13.6% |
| `fx-illiquid-minus-liquid` alone | +2.7% | +0.12 | −7.2% | +2.4% | +0.16 | −7.2% |
| `gold-real-value-zscore` alone | +3.4% | +0.20 | −26.5% | +3.4% | +0.23 | −26.5% |
| The benchmark | +3.3% | +0.15 | −31.7% | +2.1% | +0.07 | −31.7% |
| Bills (`DTB3`) | +2.3% | | | +1.8% | | |

**Did the thesis hold? By its letter, yes. The data give it little support.**

- **On the full run, the portfolio's Sharpe ratio is above that of every member,** by 0.06 over the best one. That is the test that the thesis set. The 95% interval of the gap is −0.24 to +0.36, from a circular block bootstrap with blocks of 21 periods.
- **From 2005-05-17 it is below the gold and dollar rule, by 0.04** (interval −0.34 to +0.26). That is the day on which this rule first holds something. Before it, the portfolio earned from the euro and currency rules, while the gold rule was in bills. So the lead on the full run comes from years in which the best member had no data.
- **The drawdown is the clear gain:** 8.5% against 43.5% for the gold and dollar rule. But the return is less than half as large, +4.5% against +10.1% a year from 2005.

The four expectations:

| Expected | Result |
| --- | --- |
| Sharpe ratio between +0.1 and +0.5, below the gold and dollar rule's | **No**, +0.54 against +0.48 on the full run |
| `fx-illiquid-minus-liquid` has the largest mean weight | Yes, 0.54 |
| Mean pairwise correlation below +0.2, the largest between the two gold members | Yes, +0.09 and +0.26 |
| The verdict is `rejected` | **No**, paper trade |

**What worked.** The members' returns were almost unrelated, so four weak rules made a steadier one. The gold and dollar rule gave 38% of the return over bills, the speculator rule 28%, the currency rule 24% and the gold value rule 9%.

**The weights are not the reason.** A quarter in each member, reset daily at no extra cost, has a Sharpe ratio of +0.53 on the full run, and +0.58 from 2005. The harness's own 1/N run has a drawdown of 15%, so inverse volatility made the drawdown smaller, and not the Sharpe ratio higher.

### How much comes from hindsight

The members were chosen because they had earned money over these years. To see what that is worth, I mixed the recorded daily returns of the best member of each of the ten weekly currency families, and `gold-real-value-zscore`, in inverse proportion to their trailing volatility. This is an estimate from the members' records, with no cost for changing the weights. It was made after the test, and it proves no rule.

| Estimated Sharpe over bills | From 2005-05-17 | From 2010 |
| --- | ---: | ---: |
| The four members of this portfolio | +0.58 | +0.56 |
| Five members, with `fx-majors-tsmom` | +0.49 | +0.51 |
| All ten families and gold value | +0.25 | +0.34 |

So with no choice by result, about half of the Sharpe ratio is left. Even that mix has some hindsight, because it takes each family's best member. The deflated Sharpe ratio in the record counts one trial, so it corrects for none of this.

**Costs.** Costs take 16% of the return before costs, within the limit of a third.

**Where it earned nothing, and lost.** Until 2002-03-26 no member held anything, so the portfolio is bills for the first five years. The benchmark earned a little less than bills over them, with more risk. The worst years are 2013 (−5.2%), 2021 (−3.1%) and 2015 (−0.8%). The longest time under water is from January 2013 to March 2016.

### From the paper, 2026-12-25 (#4242)

[The paper](../../papers/fx-weekly-positive-rules-gold-value-invvol/README.md) corrects two readings above. The recorded result does not change.

- **The estimate of +0.25 for all ten families from 2005 does not reproduce.** The paper's estimate is −0.03, and the harness gives −0.39 (−0.35 on the full run, verdict rejected). So without a choice by result, none of the Sharpe ratio is left, not half.
- **The drawdown of 24.0% with the fifth member is not a sign of more risk today.** It ran from August 1998 to May 1999, when `fx-majors-tsmom` was the only member with a position. From 2005-05-17 the drawdowns are 9.3% and 8.5%.

## What it had to do without

- **Data that did not choose the members.** Only returns after 2026-12-24 can test this choice. A paper trade is the honest test.
- **A family for portfolios (#1554).** The run with five members is a second trial, and the record can't count it.
- **Euro and sterling short rates after January 2026.** The store's last values of the two OECD series are for that month, so the carry of `EURUSD` and `GBPUSD` in 2026 uses an old rate.

The members' own specs list the datasets that would make them better. The portfolio adds no `wanted` entry of its own.

## Literature

Reviews in `docs/literature/` cover Maillard, Roncalli and Teïletche (2010), DeMiguel, Garlappi and Uppal (2009), Moskowitz, Ooi and Pedersen (2012) and Mancini, Ranaldo and Wrampelmeyer (2013). Open issues cover Tornell and Yuan (2012) (#1800) and Erb and Harvey (2013) (#1075). So I opened no literature issue.

**Note, 2026-12-25 (#4253): verdict capped at `candidate` under protocol version 16.** Because the members were chosen by their own records (`chosen_by_results: 2026-12-25`), the `member selection` check now caps the verdict at `candidate` (0 periods after 2026-12-25) until post-choice returns pass the paper-trade checks on their own.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +4.83% | +4.80% |
| Sharpe ratio, net | +0.551 | +0.544 |
| Maximum drawdown | -8.5% | -8.5% |
| Costs, of capital | 57.2% | 59.5% |
| Deflated Sharpe ratio | 0.999 | 0.999 |

The verdict does not change.
