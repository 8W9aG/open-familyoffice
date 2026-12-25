# High-yield bond ETF above its 200-day average, with a 1% exit band

## In brief

- **Claim:** A 1% exit band below HYG's 200-day average cuts the whipsaws of the one-line rule and keeps its long spells out in credit falls.
- **Rule:** Each day, buy HYG when its total return is above its 200-day average, sell it at or below 99% of that average, else bills.
- **Result:** Sharpe +0.41 against HYG's +0.28 from 2008 to 2026, with a drawdown of 11% against 35%; rejected.

## The claim

The 200-day trend rule of `hyg-200-day-trend` lost its edge to whipsaws near the average, not to its signal. Give the rule two lines in place of one, and it keeps the long spells out of HYG in slow credit falls and drops most of the short ones. Each trading day, HYG (the iShares iBoxx $ High Yield Corporate Bond ETF), with dividends reinvested, is bought when its total-return level goes above the mean of its last 200 daily levels. It is sold only when that level is at or below 99% of the mean. Between the lines, the rule keeps what it holds. Three-month Treasury bills are held otherwise. This rule earns a higher Sharpe ratio than HYG bought and held, after costs.

## What failed before, and what this changes

This is the fifth trial of the family `hyg-total-return-trend`:

- **`hyg-total-return-trend`** (20-day average, HYG, daily): rejected. Costs took 62% of its Sharpe ratio before costs.
- **`vwehx-200-day-trend`** (200-day average, VWEHX, weekly): candidate, but it can't be traded in the fund, because Vanguard bars a purchase within 30 days of a redemption.
- **`vwehx-200-day-trend-30-day-out`** (the same with a 22-day wait): rejected. The wait gave up the start of each recovery.
- **`hyg-200-day-trend`** (200-day average, HYG, daily): rejected. Sharpe +0.29 against HYG's +0.28. It left HYG 70 times, and 50 of the 70 spells out lasted 5 trading days or less. It did better than HYG in only 16 of them. Each short spell paid two spreads and lost the coupon days, and the 2008 spell alone carried its edge.

This unit changes one thing from `hyg-200-day-trend`: the exit line. A sale needs the level to fall 1% below the 200-day mean, not only below it, and a purchase still needs the level above the mean. So a level that moves about the mean doesn't trade. Unlike the 22-day wait of `vwehx-200-day-trend-30-day-out`, the band doesn't hold the rule out of a recovery: the rule buys again on the first day above the mean.

## The mechanism

The mechanism is that of `hyg-200-day-trend`. High-yield bonds trade over the counter and seldom, so their marks follow news slowly (Choi, Kronlund and Oh 2022). Credit losses come in cycles of defaults, downgrades and outflows that go on for months. A rule that leaves early in such a fall misses the rest of it. Who loses: holders who sell late in a credit crisis.

The band adds one thing. HYG's daily volatility is about 0.7%, so a level near its mean crosses the mean on noise. A fall of 1% below the mean is about one and a half days of volatility, and noise seldom takes the level that far and back. A credit fall goes much further: HYG lost 19% in the 2008 spell and 8% in the 2022 spell. So the band should cut the short spells, and keep the long ones with a lag of about one day of volatility.

## The sources

- Counterpoint Mutual Funds (2017), "Trend Following in High Yield: Appearances Can Be Deceiving", published 2017-08-23, for the trailing 200-day simple average of total return, as the family cites it. It gives its data as "the 2000-2017 period", with no exact last day, so the backtest is split at its publication.
- Choi, Kronlund and Oh (2022), "Sitting bucks: Stale pricing in fixed income funds", *Journal of Financial Economics* 145(2), 296-317, for the slow marks of bond funds.
- The two lines come from this repo's `band` operator and its use in `bch-btc-trend-band-daily`, to cut a parent's turnover. No paper gives the 1% width. It is a round number near one and a half days of HYG's volatility, set before the test, and it is the only width tried.

## What the dependency graph says

HYG has no research report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` has no edge into it. The rule reads only HYG's own total-return level, so it rests on no edge of the graph.

## The exact rule

- Ticker: HYG. Horizon: daily. Benchmark: HYG bought and held.
- Level: HYG's close with dividends reinvested. Ratio: the level over the mean of its last 200 daily levels.
- Signal: `band(ratio − 0.99, open 0.01, close 0, window 252)`. The long side opens when the ratio is above 1.00, and closes when it is at or below 0.99. The state is found from the last 252 bars. HYG is held while the band is long.
- Parameters: `window: 200` from the family, `floor: 0.99` and `open: 0.01` (the 1% band), `close: 0`, `hold: 252`. No other value is tried.
- Sizing: the whole book long HYG while the signal holds, else three-month bills.
- Family: `hyg-total-return-trend`.

## The result expected, and what refutes it

Expected: fewer than half of the 70 exits of `hyg-200-day-trend`, costs below 19% of the Sharpe ratio before costs, a net Sharpe ratio above HYG's, and a maximum drawdown well below HYG's 35%.

Refuted if the net Sharpe ratio is at or below HYG's, or if the harness's checks reject it. An edge that only the years before 2017-08-23 give would also count against it.

I know some results in advance from `hyg-200-day-trend`. One spell, 2008-06-18 to 2009-04-20, carried its edge, and the rule lost in the fast fall and recovery of 2020 and in 2011. The band does not help in a fast fall: it sells later. So the 2008 hindsight stays in this test too.

## The result

**Rejected.** `scripts/backtest.py hyg-200-day-trend-band` ran the spec on HYG's daily bars from 2008-01-30 to 2026-12-16 (4,751 periods), net of spread and fees, before UK tax, with idle cash at the three-month bill rate (DTB3). It is the fifth trial of the family `hyg-total-return-trend`.

| Metric | Strategy, net | HYG bought and held |
| --- | --- | --- |
| A year | +3.8% | +4.0% |
| Volatility | 5.9% | 10.8% |
| Sharpe ratio | +0.41 | +0.28 |
| Max drawdown | -11.2% | -34.7% |

- The deflated Sharpe ratio is 0.67 over 5 trials, below the level of 0.95.
- StepM does not reject a zero alpha. The mean excess over HYG is -0.000024 a period, and over a buy and hold with the same exposure it is -0.000006 a period. Its exposure is at the 42nd percentile of the exposure null (p = 0.58).
- Its Sharpe ratio over bills beats HYG's by 0.002 a period, so it passes the check of excess after costs and tax.
- It held HYG on 81% of days. Costs take 7% of its Sharpe ratio before costs, against 19% in `hyg-200-day-trend` and 62% in `hyg-total-return-trend`. Its turnover is 0.0097 of the book a day, against 0.029 in `hyg-200-day-trend`.

**After the source.** The edge did not hold after 2017-08-23. In the 2,341 periods after it, the record gives a Sharpe ratio of +0.46 against HYG's +0.40, but the mean excess is -0.004% a period. Before it, +0.81 against +0.44. These split figures don't subtract the bill rate.

The family's rerun (`--family`) changed no verdict: `vwehx-200-day-trend` stays a candidate, and the other three stay rejected.

## Where the edge comes from

I computed these figures from the recorded returns after the test. They chose nothing in the rule. Each Sharpe ratio is over bills.

| Span | Strategy | HYG |
| --- | --- | --- |
| 2008 and 2009 | +1.37 | +0.20 |
| 2010 to 2019 | +0.51 | +0.66 |
| 2020 | -0.34 | +0.27 |
| 2021 and 2022 | -0.38 | -0.56 |
| 2023 to 2026 | +0.02 | +0.24 |
| All but 2008-06-24 to 2009-04-20 | +0.43 | +0.48 |

- **The band did what the thesis said about whipsaws.** The rule left HYG 23 times, against 70 times in `hyg-200-day-trend`. 8 of the 22 spells out that ended lasted 5 trading days or less, against 50 of 70. The 23rd spell started on 2026-11-19 and is still open.
- **It kept the long spells.** It was out from 2008-06-24 to 2009-04-20 (HYG lost 17.8%), from 2015-07-24 to 2016-03-14 (HYG lost 3.3%) and from 2022-01-28 to 2022-12-01 (HYG lost 6.9%).
- **Only those three spells beat HYG.** In the other 19 spells that ended, HYG rose, by 0.1% to 5.1%. The band cut their count but not their kind: a fall of 1% below the mean was still often a dip that HYG made up within weeks, as in 2011 (+5.1% while out), 2014 (+3.3%), 2020 (+2.3%) and 2023 (+3.1%).
- **One spell carries the edge, as in the family.** Without the 2008 spell, the rule's Sharpe ratio is +0.43 against HYG's +0.48. That is closer than the +0.31 against +0.48 of `hyg-200-day-trend`, so the band helped outside 2008 too, but not enough to beat HYG.

## Did the thesis hold?

In part. The band cut the exits by two thirds and the costs from 19% to 7% of the Sharpe ratio before costs, and the Sharpe ratio rose from +0.29 to +0.41, with a drawdown below a third of HYG's. Each change went the way the thesis said. But the return is still below HYG's, the mean excess over HYG is below zero, the deflated Sharpe ratio is 0.67, and StepM does not reject a zero alpha. The higher Sharpe ratio comes from a lower volatility at a lower return, and most of the gap comes from 2008. After the source's date, the mean excess is below zero. So the family shows the same result a fifth time: a slow trend rule in high yield cuts the drawdown, and it does not earn a premium over HYG.

What is left to try in this family is not a faster or slower line on HYG's own price. The spells that lost were fast dips with no credit cycle behind them. A rule that tells a credit fall from a dip needs a second input, such as a credit spread or default data. Other families test that, such as `hyg-credit-spread-value` and `hyg-lending-standards`.

## What it had to do without

- **A long sample.** HYG's prices start in 2007, so the sample holds one deep credit crisis, 2008, and its rule state starts only on 2008-04-09, when the 200-day mean first has a value.
- **HYG's quoted spreads before 2024.** The harness estimates them from daily ranges, and the `wanted` entry of `hyg-total-return-trend` already asks for them. Costs here take 7% of the Sharpe ratio, so a better estimate would not change the verdict.

I know of no further dataset that would change this result, so the spec has no `wanted` entry.

## Literature issues opened

None. Issue #2286 covers Counterpoint Mutual Funds (2017), and #1623 covers Choi, Kronlund and Oh (2022). The band has no source of its own.
