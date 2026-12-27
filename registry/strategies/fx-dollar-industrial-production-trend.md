# The dollar and US industrial production, once the dollar stops rising

Draw `draw-1217152731`: a revise draw for a quarterly strategy in the fx market, on `fx-dollar-industrial-production`. This thesis was written before any test.

## In brief

- **Claim:** Foreign currencies earn more than the dollar after low US output growth, once the dollar has stopped rising against them.
- **Rule:** Each quarter, hold each of four major pairs long when US output growth is below its ten-year mean and the pair rose over three months, short in the mirror case, else not at all.
- **Result:** Sharpe -0.07 against the four pairs' buy and hold's +0.01 from 2004 to 2026, with a drawdown of 37% against 29%; rejected.

## The claim

`fx-dollar-industrial-production` held EURUSD, GBPUSD, AUDUSD and NZDUSD long when 12-month US industrial production growth was below its ten-year mean, and short when it was above. It was rejected: Sharpe +0.04 against the benchmark's +0.01, deflated Sharpe ratio 0.584. Its write-up found that the losses came where the thesis feared: the rule bought foreign currencies as output fell in 2008 and in early 2020, while the dollar still rose.

This revision takes a side on output growth only when the pair's own trend agrees. At the start of each quarter, a pair is held long when output growth is below its mean and the pair rose over the last three months. It is held short when output growth is above its mean and the pair fell over the last three months. Otherwise the pair is not held. The claim is that this rule's net Sharpe ratio is above 0, above the four pairs bought and held, and above the parent's +0.04.

## The mechanism

The paper's premium is paid for the risk that a US downturn gets worse. At the start of a downturn, investors run to the dollar whatever its price, and the premium is not yet there to earn. It is paid when the rush ends and the dollar turns down while the premium is still high. A pair's three-month rise says that the rush has ended for that currency. So the gate keeps the part of the signal that the paper is about, and leaves out the flight to safety at the start of a crisis. The same holds the other way in a boom: the dollar's premium is earned once the dollar has begun to rise.

Those who lose are the investors who still hold dollars bought in the panic after it ends, and those who buy foreign currencies late in a boom.

## The sources

- Lustig, Roussanov and Verdelhan (2014), "Countercyclical currency risk premia", *Journal of Financial Economics* 111(3), 527–553, as `fx-dollar-industrial-production` read it. **Sample end 2010-06-30. Published 2014.** The backtest is split at the sample end.
- `fx-dollar-industrial-production`, the parent, and its write-up. The gate is an idea from that write-up, which read the parent's quarterly returns after its test. So the idea has hindsight of the 2008 and 2020 quarters. The spec counts it as a trial in the parent's family for that reason, and the test after 2010-06-30 is the part with less of it. The 2020 quarters are still in that part, so even that part is not free of hindsight.
- The three-month trend of each pair is plain time-series momentum. No new paper is cited for it, and no window other than three months will be tried.

## What the dependency graph says

No ticker report exists for EURUSD, GBPUSD, AUDUSD or NZDUSD in `docs/tickers/`. `registry/graphs/suggested-edges.json` has two edges from FRED's INDPRO, to GM and to NOW, and none to a currency pair. So the thesis uses no graph edge, and neither agrees nor disagrees with one.

## The exact rule

- Tickers: EURUSD, GBPUSD, AUDUSD and NZDUSD, each with its quoted spread, its two short rates as carry and IBKR's FX commission. Each quotes the foreign currency in dollars, so a long position is long the foreign currency.
- Horizon: quarterly, on daily bars.
- Output signal, as in the parent: FRED's `INDPRO`, read as known at the bar. Growth is its change over `year` = 12 monthly values. The output score is the mean of growth over the last `cycle` = 120 monthly values less the last growth, above 0 when growth is below its mean.
- Trend: the pair's return over the last `trend` = 63 daily bars, about three months.
- Score: 1 when the output score is above 0 and the trend is above 0; −1 when the output score is below 0 and the trend is below 0; else 0.
- Sizing: `side: sign`, equal weights. A pair with a score of 0 is not held, and its share is in cash.
- Family: `fx-dollar-industrial-production`. This is the family's second trial.
- Benchmark: the default, the four pairs bought and held in equal shares.
- Source split at 2010-06-30.

## The result expected, and what refutes it

Expected: a net Sharpe ratio from 0.1 to 0.3, with a smaller drawdown than the parent's 30.5%, because the rule holds less of the time. It should be flat in the fourth quarter of 2008 and the second quarter of 2020, and long in the quarters after.

Refuted if the net Sharpe ratio is at or below 0, at or below the benchmark's, or at or below the parent's +0.04; if the deflated Sharpe ratio over the family's two trials is below the harness's level; or if the mean excess over the benchmark after 2010-06-30 is not above 0.

## The result

The harness says **rejected**. It ran on 2004-04-02 to 2026-12-16, 5,909 daily periods, with each pair's carry, its quoted spread and IBKR's FX commission. The first 63 bars of each pair go to the trend, so the run starts four months after the parent's. The rule held a position 73% of the time, with a mean gross exposure of 73%. This was the only run of the rule: no other window was tried.

| | Strategy, net | Buy and hold |
| --- | --- | --- |
| Total return | +24.8% | +41.0% |
| Return a year | +1.0% | +1.5% |
| Volatility | 7.8% | 9.1% |
| Sharpe ratio | -0.07 | +0.01 |
| Max drawdown | -37.3% | -29.0% |

- Deflated Sharpe ratio 0.304 over the family's 2 trials, against the level 0.95: failed.
- StepM at a family-wise error of 10% does not reject a zero alpha: failed.
- Excess over the benchmark after costs: its Sharpe ratio over the bills is below the benchmark's, and its mean excess is -0.000025 a period: failed.
- Tax: the rule holds shorts, which the tax rules here don't cover, so the result is before tax: failed.
- The look-ahead oracle was caught. Costs take 12% of the Sharpe ratio before costs. The beta to the benchmark is -0.10.

**After the source (split at 2010-06-30, the sample end).** Before the split, 1,621 periods: Sharpe ratio +0.12 against the benchmark's +0.39, mean excess -0.00013 a period. After the split, 4,288 periods: Sharpe ratio +0.19 against the benchmark's +0.12, mean excess +0.000016 a period. So the mean excess was above 0 after the source's date, but less than the parent's +0.000075 there. The split's Sharpe ratios don't take off the bill rate.

**The thesis did not hold.** Its net Sharpe ratio of -0.07 is below 0, below the benchmark's +0.01 and below the parent's +0.04, and its drawdown is larger than the parent's, not smaller.

**The quarters that the gate was meant to fix.** These were worked out after the test, from the recorded daily returns, compounded over each calendar quarter. The gate did what it was built to do in one quarter: in the fourth quarter of 2008 the rule lost 0.4% while the benchmark lost 10.0%. But it was long in the third quarter of 2008, because the pairs had risen in the quarter before, and lost 12.6% there. And it was flat in the second quarter of 2009, because the pairs had still fallen over the three months before, so it missed the benchmark's gain of 13.6%. In 2020 it lost 8.1% in the first quarter, and was flat in the second while the benchmark gained 5.5%. A three-month trend read once a quarter is too slow for these turns. It turns the rule off after a fall has happened, and keeps it off through the rebound. So the gate removes the paid part of the premium as well as the crash, which is the opposite of the mechanism's claim.

## What it had to do without

- **The US part of output growth,** as in the parent. The registry has no foreign industrial production. The `wanted` entry in the spec asks for it.
- **A faster test of the dollar's turn.** The rule decides once a quarter, so the trend that it reads can be up to three months old when a crash starts. A monthly rule could read a turn sooner, but it is another horizon, and so another draw.
- **The paper's years before 2004** and the paper's wider developed basket, as in the parent.

## Literature

- Issue #1506, already open, covers Lustig, Roussanov and Verdelhan (2014). No other source was used, so no issue was opened.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.98% | +0.96% |
| Sharpe ratio, net | -0.071 | -0.074 |
| Maximum drawdown | -37.3% | -37.4% |
| Costs, of capital | 3.7% | 4.2% |
| Deflated Sharpe ratio | 0.304 | 0.298 |

The verdict does not change.
