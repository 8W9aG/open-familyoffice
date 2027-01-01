# US property, except after a month in which the days beat the nights

## In brief

- **Claim:** US property shares earn less in the weeks after a month in which their daytime return beat their overnight return.
- **Rule:** Hold VNQ, but move to bills once its day returns beat its night returns by over 2% in 147 hourly bars, until the gap closes.
- **Result:** Sharpe +0.49 against VNQ's +0.30 from 2004 to 2026, with a drawdown of 28% against 75%; candidate.

## Claim

US real estate investment trusts (REITs) earn less in the weeks after a month in which their daytime return beat their overnight return by a clear margin. Leaving VNQ for Treasury bills after such a month gives a higher Sharpe ratio than holding it, net of costs, and a smaller drawdown.

## Mechanism

[Lou, Polk and Skouras (2019)](../../docs/literature/overnight-intraday-tug-of-war.md) find that one group of investors trades near the open and another trades later in the day. Each group's price pressure persists from month to month, and each part of the return reverses the other. The gap between the two parts, which they call the tug of war, forecasts a strategy's next close-to-close return. The US market earned more overnight (0.55% a month) than in the day (0.38%) in their sample.

I carry that over to one fund. If the night is when REIT holders are paid, a month of weak nights and strong days says that the investors who set the overnight price are pulling back, while daytime buyers hold the price up. When the daytime buying ends, the price falls. The daytime buyers lose to the rule.

This is a conjecture, not the paper's result. The paper ranks stocks and long-short strategies against each other, and it never times one fund. Its returns are gross.

## Sources

- Main source: Lou, Polk and Skouras, *Journal of Financial Economics* 134(1), 2019. Its sample is 1993 to 2013. The split is at the end of 2013, so the span from 2014 is out of sample.
- Earlier units used the same paper to trade the night itself, and costs took it all (`equity-etf-overnight`, Sharpe -3.07). This rule reads the two parts and holds for weeks, so it trades rarely.

## Dependency graph

The VNQ report (`docs/tickers/VNQ.md`, section 4, `data_through` 2026-12-24) records no usable edge for VNQ. The thesis uses none. The report's lag-1 daily autocorrelation of -0.157 is about reversal from one day to the next, and says nothing about the two parts of a day.

## Rule

- The night is the bar from 16:00 to 10:30 New York time, with any dividend. The day is the other bars, 10:30 to 16:00. Alpha Vantage's first hourly bar ends at 10:30, so the night holds the first hour of trading. The paper's open is the average price from 9:30 to 10:00.
- The gap is the sum of the night returns over the last 147 bars (21 sessions of seven bars), less the sum of the day returns.
- Leave VNQ for three-month bills when the gap falls below -2%. Return when the gap is back at 0 or above, or 147 bars after the last bar below -2%.
- Otherwise hold VNQ in full.

One month is the paper's period. I set the 2% line before any test: it is a little under half of a usual month's move in VNQ, so it asks for a clear gap. The return at 0 stops the rule from trading each time that the gap crosses one line. These are one trial, with no search.

The grammar has no product. So the rule divides each day return by about one million, which leaves only the night returns in the first sum. The gap is then twice the night sum, less the sum of all returns.

## Expected result, and what refutes it

I expect a small gain: Sharpe about 0.1 above VNQ's, with VNQ held about two-thirds of the time.

The claim is refuted if the net Sharpe ratio isn't above buy-and-hold VNQ's, or the drawdown isn't smaller, over the full test or after 2013.

## Result

The verdict is **candidate**, and the thesis was not refuted. The test covers 38,893 hourly periods from 5 November 2004 to 30 December 2026. Returns, Sharpe ratios and drawdowns are net of costs and before UK tax.

| Span | Sharpe, strategy | Sharpe, VNQ | Drawdown, strategy | Drawdown, VNQ |
| --- | --- | --- | --- | --- |
| Full test | +0.49 | +0.30 | 27.6% | 74.8% |
| To 2013, the paper's sample end | +0.46 | +0.35 | 27.6% | 74.8% |
| After 2013 | +0.75 | +0.44 | 25.2% | 43.7% |

The edge held after the source's sample end. The strategy earned 7.9% a year against VNQ's 6.5%, at a volatility of 13.4% against 24.5%. The deflated Sharpe ratio is 0.990 for one trial. Costs took 9% of the Sharpe ratio before costs.

**Where the gain comes from.** From the recorded returns, VNQ earned about 14% a year over bills in the hours that the rule held it, and about 0% in the hours that it did not. VNQ was also more volatile in the hours that the rule missed, 30% a year against 19%. Most of the smaller drawdown comes from 2007 to 2009, when the rule held VNQ for 27% of the time. Without those three years, the strategy's Sharpe ratio is still higher, by about 0.1.

## Why the evidence is weak

- **The gap over VNQ may be luck.** After costs and UK tax, the monthly Sharpe ratio beats VNQ's by only 0.012, with a one-sided p of 0.44. The harness's check of that excess fails.
- **The timing may be luck.** Rules with the same exposure and random timing did as well 10.8% of the time. So the unit does not qualify for the shared pool, which needs 5%. The difference between held and missed hours has a t-statistic of about 1.4.
- **It did not win in most years.** It beat VNQ in 12 of 23 calendar years. It missed most of the rises of 2006, 2009 and 2010, and it lost to VNQ in 2025.
- **It was out more than I expected.** It held VNQ for 52% of the time, not two-thirds. The 2% line is not a rare event.
- **The mechanism is not shown.** Prices cannot say who traded. The rule may only avoid turbulent months, as a volatility rule does. I ran no control for that, because each control is a new trial. A revision could compare this rule with one that reads the month's total return in place of the gap.

## What the unit did without

The night ends at 10:30, not at the open, because the hourly bars start at 9:30. So the first hour of trading counts as night. Official opening prints would fix that (`wanted` in the spec). On seven days in 2004 and 2005 a missing bar put the night's return in the day's sum.

`docs/literature/` already holds the main source's review, so no literature issue was needed.
