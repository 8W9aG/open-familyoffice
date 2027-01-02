# REITs, sold only when the 12-month and 2-month trends both fall

Draw `draw-0102005402`: a revision draw for a monthly strategy in the real estate market, revising `vnq-vol-managed-long-trend`. This thesis is committed before any test.

## In brief

- **Claim:** A holder of US property shares does better by leaving only when the 12-month and 2-month trends are both negative.
- **Rule:** Each month, hold `VNQ` unless its 252- and 42-day total returns are both negative, else bills.
- **Result:** Sharpe +0.15 against `VNQ`'s +0.33 from 2005 to 2026, with a drawdown of 64.9% against 73.5%; rejected.

## The claim

A holder of `VNQ` (US real estate investment trusts, REITs) should leave only when its 12-month and its 2-month total returns are both negative. This rule earns a higher Sharpe ratio after costs than `VNQ` bought and held, with a smaller drawdown.

## What failed in `vnq-vol-managed-long-trend`

That unit held `VNQ` at a 12% volatility target while its 200-day return was positive, and was rejected. In its current record (`backtests/vnq-vol-managed-long-trend.json`, 2005-08-02 to 2026-12-24) its Sharpe ratio is +0.18 against +0.33 for `VNQ`. Three parts of the rule explain it:

- **One slow gate.** After a large fall, the 200-day return stays negative for months while prices recover. So the rule held bills through recoveries. Its exposure null's p-value is 0.87: random books with the same exposure mostly did better.
- **The gate ignored dividends.** It read the change in the price alone. REITs must pay out most of their income, so their price return understates what a holder earns, and the gate closed too often.
- **The volatility target cut the share again.** The mean exposure was 48%. The hourly revision, `vnq-vol-target-hourly`, kept the target and dropped the gate. Its exposure null doesn't reject either, so the target's timing added nothing that a fixed smaller share lacks.

This revision replaces the gate with two trends, reads total returns, and drops the volatility target.

## The mechanism

Goulding, Harvey and Mazzoleni (2023) sort each month of a market by the signs of a slow and a fast trailing return:

| State | 12-month return | 2-month return | This rule |
| --- | --- | --- | --- |
| Bull | not negative | not negative | `VNQ` |
| Correction | not negative | negative | `VNQ` |
| Rebound | negative | not negative | `VNQ` |
| Bear | negative | negative | bills |

- **Why it should earn money.** REITs pay a premium for the risk of indebted property. Long falls persist while lenders tighten and holders sell to cut their debt, and then both trends are negative. In a rebound the fast trend turns first, so the rule buys back before the 12-month return does.
- **Who loses to it.** Investors who sell each pause and buy back higher, and those who wait for a full year of gains before they return.

**What speaks against it.** A sharp crash, such as March 2020, is over before a monthly rule acts. The rule can sell at the low and buy back higher. Trend rules on one asset earn mostly the asset's mean return. Several trend rules on `VNQ` were already rejected, such as `vnq-sell-on-stress-and-downtrend`.

## The sources

- **Main source:** Goulding, Harvey and Mazzoleni (2023), *Breaking Bad Trends*, reviewed in [`docs/literature/breaking-bad-trends.md`](../../docs/literature/breaking-bad-trends.md). Its data end in December 2022, and the journal published it online on 20 November 2023. It tests 43 futures, and none is on REITs.
- `time-series-momentum-futures-bear-exit`, which applied the same two lookbacks and the same states to eight futures. It was rejected on the deflated Sharpe ratio.
- Moreira and Muir (2017), reviewed in [`docs/literature/volatility-managed-portfolios.md`](../../docs/literature/volatility-managed-portfolios.md), the source of the revised unit. This revision drops its rule.

**Where this rule differs from the source.** The source goes short in a bear, and this rule holds bills. The source blends the two signals with weights fitted to past returns. This rule stays fully invested in both states of disagreement and fits nothing. The source reads returns over bills, and this rule reads total returns.

**What I knew before the test.** I read the records of the two family members and the summaries of other `VNQ` strategies, and section 4 of the report on `VNQ` ([`docs/tickers/VNQ.md`](../../docs/tickers/VNQ.md)). I know the large falls of 2007 to 2009, 2020 and 2022. So the choice to buy rebounds carries hindsight.

## What the dependency graph says

Section 4 of the report on `VNQ` says that the latest graph has no usable edge for it. The rule uses none.

## The exact rule

- **Ticker and benchmark:** `VNQ`. The benchmark is `VNQ` bought and held.
- **Horizon:** `monthly`.
- **Condition:** hold `VNQ` in full when its total return over 252 daily bars is at least 0, or its total return over 42 daily bars is at least 0. Otherwise hold three-month Treasury bills.
- **Parameters:** `slow: 252`, `fast: 42`, `zero: 0`. They are those of `time-series-momentum-futures-bear-exit`, not tuned on `VNQ`. I run this one version only.
- **Family:** `vnq-vol-managed-long-trend`. This is its third trial.

## The result expected, and what refutes it

Expected: a time in the market near 85%, a Sharpe ratio about 0.1 above that of `VNQ`, and a drawdown under 55% against about 73%.

- **Refuted** if the Sharpe ratio after costs is at or below that of `VNQ`, or if the drawdown is not smaller.
- **Refuted as timing** if the exposure null's p-value is 0.05 or more: then a random book with the same exposure does as well.

## The result

The test: `uv run python scripts/backtest.py vnq-two-trend-bear-exit`, on Yahoo Finance's daily bars from 2005-10-04 to 2026-12-31 (5,344 periods). Idle cash earned FRED's three-month bill rate.

**Verdict label: rejected.** Four checks fail, besides the pool check:

- **The deflated Sharpe ratio** is 0.488 against the level 0.95, over the family's 3 trials.
- **StepM** on alpha doesn't reject zero.
- **The excess after costs and UK tax** is negative. The monthly Sharpe ratio over the bills is 0.0545 below that of `VNQ` (one-sided p = 0.91).
- **The maximum drawdown** of 64.9% is over the cap of 50%.

The figures in this table are net of costs and before UK tax. Dividends are net of the tax withheld at source.

| Metric | Strategy | VNQ bought and held |
| --- | ---: | ---: |
| Total | +65.3% | +237.1% |
| A year | +2.4% | +5.9% |
| Volatility | 21.0% | 28.6% |
| Sharpe ratio | +0.15 | +0.33 |
| Sortino ratio | +0.20 | +0.47 |
| Max drawdown | −64.9% | −73.5% |

- **Time in the market:** 84.7%, as expected.
- **Costs** were not the cause. They summed to 1.8% of capital over 21 years.
- **The exposure null:** p = 0.995. Random books with the same exposure did better 99.5% of the time.
- **Factors:** the alpha against the five factors and momentum is −5.3% a year, with a standard error of 3.4%.
- **After the source's sample end,** from 2023, the Sharpe ratio is +0.44 against +0.50 for `VNQ`. Before it, the ratios are +0.21 and +0.39. The rule lags in both spans.

## Where the loss came from

I computed this section after the test, from the daily returns in the record. It is hindsight.

The rule left `VNQ` 18 times. `VNQ` earned more than bills in 15 of those spells, so 15 of the 18 sales lost money. These are the spells that mattered most:

| In bills | VNQ | Bills |
| --- | ---: | ---: |
| November 2008 to April 2009 | −20.5% | +0.1% |
| July 2009 | +10.8% | 0.0% |
| February and March 2016 | +9.6% | +0.1% |
| January 2019 | +13.6% | +0.2% |
| April and May 2020 | +21.4% | 0.0% |
| October and November 2022 | +7.7% | +0.6% |

- **The sale comes at the low.** Both trends turn negative only after a deep fall, and a monthly rule then acts up to a month later. `VNQ` tended to recover next. The largest case is 2020: the rule took the crash in March, sold at the start of April, and lost 26.2% in the year against 5.3% for `VNQ`.
- **It didn't avoid the financial crisis.** From February 2007 to 6 March 2009 it lost 57.5% against 73.5%. Short rallies in 2008 turned the 2-month return positive, and the rule bought them back before the next fall. This is the cost of buying rebounds.
- **It missed the recovery too.** From 7 March to the end of 2009 it gained 35.7% against 122.2%.

## Did the thesis hold?

No. The Sharpe ratio is below that of `VNQ`, and the exposure null doesn't reject, so the thesis is refuted both as a strategy and as timing. Only the smaller drawdown came out as claimed, and it missed the 55% that I expected.

- **The diagnosis of the revised unit was wrong.** I blamed its single gate, its price-only return and its volatility target. With all three changed, the Sharpe ratio is no higher (+0.15 against +0.18).
- **The problem is the trend exit itself.** In this family, the hourly unit without a trend gate is the only one whose Sharpe ratio is above that of `VNQ`. A further revision should not add another trend gate on `VNQ`.
- **One asset and 18 sales are a small sample.** The result says nothing on the source's futures, where the same states were tested across many markets.

## The family

Both members were rerun at the time of their own records, with 3 trials. Their returns are the same.

| Member | Deflated Sharpe ratio before | After | Verdict |
| --- | ---: | ---: | --- |
| `vnq-vol-managed-long-trend` | 0.643 | 0.572 | rejected, as before |
| `vnq-vol-target-hourly` | 0.960 | 0.936 | candidate, now rejected |

## What the unit had to do without

- **A longer history.** `VNQ` starts in 2004, so the sample holds one long fall in property. The rule's best case, a slow bear market, appears once. No dataset is listed under `wanted`, because a longer index of REIT returns would test the thesis but couldn't be traded.
- **Literature.** The source already has its review (#5153), so no new literature issue is open.
