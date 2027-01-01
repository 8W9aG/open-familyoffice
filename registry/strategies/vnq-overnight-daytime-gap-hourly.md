# US property, except after a month in which the days beat the nights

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
