# Currency trend held only when carry agrees, across seven major pairs

Draw `draw-1203012657`: a revise draw for a weekly FX strategy. It revises `fx-majors-tsmom`, and it is trial 3 in the `fx-majors-tsmom` family. The earlier units stay published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** Trend in the seven major dollar pairs earns more when the pair's carry points the same way.
- **Rule:** Each week, hold a pair long when its price is above its one-year average and its carry is positive, short when both are negative, else bills.
- **Result:** Sharpe -0.00 and +1.5% a year, against bills' +1.8% a year, from 2002 to 2026, with a drawdown of 24%; rejected.

## What failed in the family

- **`fx-majors-tsmom` (trial 1)** held all seven pairs every week, long or short by the sign of the 12-month return. It earned a little before costs. Costs took 58% of its Sharpe ratio, and after Moskowitz, Ooi and Pedersen's 2009 sample end its net Sharpe ratio was −0.13.
- **`fx-majors-tsmom-confirmed` (trial 2)** held a pair only when its 12-month and 3-month returns agreed. That raised turnover (5.6% a rebalance against 2.7%), costs took 111% of its Sharpe ratio, and its net Sharpe ratio after 2009 was −0.57.

Both trials filtered the trend with more price data. Neither used the pair's carry. A short trend position in a high-yield currency pays the rate gap every day, and a long one in a low-yield currency pays it too. So when trend and carry disagree, the position fights its own financing cost.

## The claim

Trend in the seven major dollar pairs earns more when the pair's carry points the same way. Hold a pair long only when its price is above its one-year moving average and its carry is positive. Hold it short only when its price is below that average and its carry is negative. Otherwise hold bills. This earns a positive mean return over bills after costs, and it does better than trial 1 after 2009.

## The mechanism

Bhansali, Davis, Dorsten and Rennison (2015) sort each market's days into four groups by the sign of carry and the sign of trend. In their five currencies (AUD, GBP, EUR, JPY, CHF), the long side earned 4.3% a year with positive carry and positive trend, and −4.4% a year with negative carry and negative trend. So a short earned about 4.4% there. With carry against the trend, the result was mixed: 4.5% with positive carry and negative trend, and 1.6% with negative carry and positive trend. They conclude that "trend-following works far better when carry is in agreement".

Two effects can explain this. First, the carry is paid or earned every day, so a position with carry behind it starts each day ahead. Second, a rate gap that favours one currency draws carry-trade flows into it. Those flows can sustain a trend, and when they unwind the trend breaks. Whoever holds the trend against the carry, or holds the carry against the trend, loses to this rule.

The filter also trades less. A pair's carry changes sign rarely, so the agreement gate mostly removes the pairs whose trend opposes a stable rate gap. Those are positions that trial 1 held and paid for.

## The sources

- **Main source:** Bhansali, Davis, Dorsten and Rennison (2015), "Carry and Trend in Lots of Places", *Journal of Portfolio Management*, Summer 2015. The paper says its sample runs "from 1960 to 2014", and the Bund example runs to "December 2014". It says it "will appear in the Summer 2015 issue of the Journal of Portfolio Management". So the sample end is 2014 and the publication is 2015. Their trend is the futures price above or below its one-year trailing moving average. Their currency carry is the futures roll yield, or before futures the short-term deposit-rate gap.
- Moskowitz, Ooi and Pedersen (2012), for time-series momentum, which the family rests on.
- Koijen, Moskowitz, Pedersen and Vrugt (2018), for carry as the expected return if the price stays the same.

The paper's own results are not evidence here. Only the harness's result is.

## The exact rule

- **Tickers:** EURUSD, USDJPY, GBPUSD, AUDUSD, NZDUSD, USDCAD and USDCHF, as in trials 1 and 2.
- **Horizon:** weekly.
- **Score:** the price less its mean over the last 252 bars (`window: 252`). The sign of the score is the trend.
- **Gate:** hold the pair only when the score is above 0 and `carry` is above 0, or the score is below 0 and `carry` is below 0. `carry` is the base currency's three-month rate less the quote currency's, as known at the bar (#1415).
- **Sizing:** `side: sign`, equal weights across the pairs held, the rest in bills.
- **Benchmark:** `cash` (the three-month bill rate), as in trial 2, because the rule is often partly in bills.
- **Family:** `fx-majors-tsmom`. Source dates: sample end 2014, published 2015.

## The result expected, and what refutes it

Expected: a positive mean return over cash after costs, with a net Sharpe ratio of about 0.2 to 0.4. Turnover and costs' share of the Sharpe ratio lower than in trial 1. A net Sharpe ratio after 2009 above trial 1's −0.13.

Refuted if the mean excess return over cash after costs is at or below 0, or the deflated Sharpe ratio over the three family trials is below 0.95. It is also refuted if the excess after the source's 2014 sample end is at or below 0.

## The result

The test: `scripts/backtest.py fx-majors-tsmom-carry-agree`, on Yahoo's daily FX closes, weekly, from 2002-06-18 to 2026-12-02 (6,365 periods). It starts later than trials 1 and 2 because the rule reads `carry`, and a pair isn't held until both its rates are known. Each held pair earns or pays its carry (#1081), idle cash earns the three-month bill rate (`DTB3`), and fills pay each pair's spread and the `ibkr-fx` commission (#1189). Tax isn't applied, because the rules here don't cover shorts. `--family` reran trials 1 and 2 so all three records count 3 trials. Neither verdict changed.

**Verdict label: rejected.** The deflated Sharpe ratio is **0.109** against the level 0.95, over 3 family trials. StepM doesn't reject a zero alpha. The mean excess over cash after costs is **−0.000110** a period. The look-ahead oracle, position and crisis-window checks passed. The warnings: trading speed (costs take **167%** of the Sharpe ratio before costs, #391), tax on shorts, unregulated venues and survivorship (#231), the default borrow fee (#554), a lower tail exponent of 2.55 ± 0.14 (#455), the competitor (cash, #961), bad ticks (#439, #441), and the source's sample end (below).

| Metric | `fx-majors-tsmom-carry-agree` (trial 3) | `fx-majors-tsmom` (trial 1) | `fx-majors-tsmom-confirmed` (trial 2) |
| --- | --- | --- | --- |
| Span | 2002-06-18 to 2026-12-02 | 1997-11-11 to 2026-12-02 | 1997-11-11 to 2026-12-02 |
| A year, net | −1.4% | +1.2% | −0.7% |
| Volatility | 8.4% | | |
| Sharpe ratio, net | −0.34 | −0.08 | −0.45 |
| Max drawdown | −52.4% | −40.3% | −56.6% |
| Turnover, a rebalance | 5.4% | 2.7% | 5.8% |
| Mean gross exposure | 88.1% | 100.0% | 70.4% |
| Costs, a share of capital | 66.4% | 66.3% | 97.9% |
| Costs' share of the Sharpe ratio | 167% | 60% | 120% |
| DSR (over 3 trials) | 0.109 | 0.593 | 0.101 |
| Sharpe before the source's date | +0.07 (to 2014-12-31) | +0.44 (to 2009-12-31) | +0.53 (to 2009-12-31) |
| Sharpe after the source's date | −0.35 | −0.14 | −0.57 |

**The thesis did not hold.** All three refutations apply: the mean excess over cash after costs is below 0, the DSR is far under the level, and the excess after the source's 2014 sample end is below 0 (Sharpe ratio −0.35 over 3,103 periods). Two of the thesis's expectations failed for reasons that the rule could have shown in advance:

- **The gate removed little.** The mean gross exposure was 88%, so in most weeks the gate let through enough pairs to fill the book. Equal weights scale the pairs held up to the full book, so the gate changed which pairs were held more than how much was held. This run didn't measure how often each pair's trend and carry agreed.
- **Turnover doubled instead of falling.** With equal weights over the pairs held, each pair that enters or leaves the set changes every other pair's share. A pair whose trend and carry agree only at times moves in and out of the set, and each move rebalances all the other pairs. That is the same fault that trial 2's gate had. The cost of the rule is the gate's churn, not the trend's sign changes.

After costs the rule made almost nothing before 2015 (Sharpe ratio +0.07) and lost after (−0.35). So the paper's quadrant effect, measured on futures over 1972 to 2014 in five currencies, did not survive in this weekly, equal-weight form on seven dollar pairs, before or after its sample end.

The family's three trials now show one pattern: each filter on the 12-month trend of the seven majors raised turnover and lowered the net result. A fourth trial in this family should change the sizing, not the gate: for example, hold each pair's weight fixed at 1/7 when held (so that a pair entering or leaving the set doesn't move the others), or rebalance only on a change of sign. The grammar has no fixed-share sizing today.

## What it did without

- **Futures roll yield as carry.** The paper's currency carry is the roll yield between the first two futures. Here it is the gap between OECD three-month interbank rates (#1415), which is close in theory but monthly and revised.
- **The paper's markets and span.** The paper tests DEM/EUR, JPY, GBP, AUD and CHF futures from 1972. Here there are seven spot dollar pairs from 2002, so NZD and CAD are new, and the 1970s and 1980s are absent.
- **Fixed-share sizing.** See above: equal weights over the held pairs add turnover each time the gate changes.
- **Tax on shorts.** The tax rules don't cover short positions.

## Literature issues opened

- A review of Bhansali, Davis, Dorsten and Rennison (2015), which this unit's source is (#1523).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.83% | +0.75% |
| Sharpe ratio, net | -0.074 | -0.084 |
| Maximum drawdown | -34.9% | -35.7% |
| Costs, of capital | 22.3% | 24.1% |
| Deflated Sharpe ratio | 0.334 | 0.310 |

The verdict does not change.

## Rerun with no hole in the interbank rates (2027-01-01, #2764)

ALFRED kept no vintage of the OECD's interbank rates for months at a time. The store now dates each value in such a hole by the series' usual lag, which is an estimate. The old run read a stale rate where ALFRED kept no vintage: until 2018 for the euro, for months in 2013 and 2014 for the other currencies, and in 2022 and 2023 for the franc. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.75% | +1.45% |
| Sharpe ratio, net | −0.084 | −0.003 |
| Maximum drawdown | −35.7% | −24.1% |
| Deflated Sharpe ratio | 0.310 | 0.408 |

The verdict does not change.
