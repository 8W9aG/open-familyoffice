# Favourites in Kalshi's political markets

**Status:** the rule was written on 2026-12-30, before any outcome was read. The counts below use volume and dates only.

## Idea

Le (`docs/literature/crowd-wisdom-calibration.md`) finds that political prices sit too close to 50%, on Kalshi and on Polymarket. An event priced at 70c occurred about 82% of the time in the strongest case. A buyer of favourites then gains, if fees and the spread cost less than the gap. The paper has no trading test. Its data ends in December 2025, so 2026 is out of sample.

## Data

- **Markets:** all 60,032 settled markets in the 5,823 series that Kalshi puts under Politics or Elections, from 2021 to 2026. They belong to about 9,200 events, and 94% of these settled in 2025 or 2026.
- **Open markets:** markets that are still open are in the test too, marked at their last quotes. A market on "X by a date" settles early only when X occurs. A test on settled markets alone would favour "yes".
- **Quotes:** the bid and the ask at the end of each day, from Kalshi's daily candles, for markets with 5,000 contracts or more.

## Rule PM1

- **Signal, at the end of day t:** the market has traded 5,000 contracts or more to date. Its spread is 3c or less. One side, "yes" or "no", has an ask of 70c to 95c.
- **Entry:** at the ask at the end of day t+1, if that ask is still 70c to 95c and the spread is still 3c or less. If not, there is no trade on that signal, and a later signal can start one.
- **One bet an event:** the first signal in the event. When several markets signal on one day, the bet is on the one with the most contracts to date.
- **Size:** 2% of the capital of USD 100,000. A bet is at most 10% of the contracts traded on the entry day, and is dropped below 100 contracts. One series has at most 10% of the capital, and all bets together have at most 100%.
- **Exit:** hold to settlement.
- **Costs:** Kalshi's taker fee, 0.07 × contracts × price × (1 − price), rounded up to a cent. The stake is also charged the Treasury bill rate.
- **Marks:** open bets are marked each day at the middle of the bid and the ask.

## Test

One run. To pass, the rule needs all of these:

1. A Sharpe ratio of monthly returns of +0.76 or more, from the first month with ten open bets.
2. For bets entered in 2026, a mean net return a bet above 0, with a t-statistic of 2 or more. The errors are clustered by series.
3. A mean net return above 0 for bets entered before 2026.

These are reported but don't decide: results by price, by "yes" and "no", and by time held, and the slope of the calibration.

## Result: fails

The data has 20,748 markets, of which 16,997 had settled. The rule made 1,964 bets in 1,399 series.

| Bets entered | Bets | Mean net return a bet | t | Won | Mean price |
| --- | --- | --- | --- | --- | --- |
| Before 2026 | 686 | +1.2% | +0.8 | 87.3% | 84.1c |
| **In 2026** | **1,278** | **-2.2%** | **-1.7** | **83.5%** | **85.1c** |
| All | 1,964 | -1.0% | -1.0 | 84.9% | 84.7c |

The monthly Sharpe ratio is **+0.08** over 27 months, and the bar is +0.76. The rule fails limits 1 and 2.

- **The prices are fair now.** The slope of the calibration at the entry prices is 1.08, with a standard error of 0.15. A slope of 1 is a fair price, and the paper's strongest case is 1.83.
- **The small gain before 2026 doesn't go on.** That is the paper's own period.
- **"Yes" favourites lose 5.0% a bet** (636 bets, t -2.8), and "no" favourites gain 0.9% (1,328 bets, t +0.8). This was seen after the test, so it is not a rule.
- **A fault in the marks:** on some days the quotes are empty or very wide, such as 2026-01-01. This gave -8.5% in December 2025 and +8.2% in January 2026. With marks only from quotes of 10c or less, both months are normal and the ratio is +0.15. No bet changes.
- **Limits:** the test counts a bet on each event as separate, but many events of one day share one cause. Most skipped signals had too little trading on the entry day.
