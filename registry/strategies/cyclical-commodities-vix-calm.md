# Cyclical commodities while the VIX is calm

Draw `draw-1223151545`: an explore draw for a daily strategy in the commodities market. This thesis was written before any test.

## The claim

Agriculture, base metals and energy earn more for their risk while the VIX is calm than while it is high. So hold the three funds only while the VIX, smoothed over a month, is below its median of the past year. This earns a higher Sharpe ratio than the three funds held all the time.

## The mechanism

Since the middle of the 2000s, financial traders have held a large part of the long side of commodity futures. When the VIX rises, their own risk limits bind, and they sell. Hedgers must then take back risk that they wanted to pass on, so prices fall. The selling is spread over weeks, because a risk limit follows a trailing volatility and a fund's withdrawals come with a delay. A month's mean of the VIX marks those weeks. The holder who sells late in the stress loses to the rule.

The counter-argument is strong. The fall may come on the same days as the rise in the VIX. A smoothed VIX then steps out after the loss, and it stays out for the recovery. A higher risk should also pay a higher premium, so the days after a high VIX may be the best ones.

Gold and silver are left out. Gold is bought in stress, so the mechanism points the other way there, and `gold-vix-safe-haven` tests that.

## The sources

- **Cheng, Kirilenko and Xiong, "Convective Risk Flows in Commodity Futures Markets", *Review of Finance*.** This run was unattended, so the paper was not read. The mechanism above is the author's memory of its argument. The thesis gives no sample dates and the spec sets no `source`, because the dates could not be checked. A literature issue asks for the review.
- **`yen-calm-filter-smoothed`**, for the signal. The rule takes its two windows unchanged. That unit is rejected, but its smoothed VIX cut the turnover of the raw one by four-fifths.

The whole span carries hindsight: the author knew in 2026 that commodities fell in the high-VIX months of 2008 and 2020.

## What the dependency graph says

None of the three funds has a ticker report. The build as of 2020-01-01 (`registry/graphs/suggested-edges.json`) lists no edge from `fred/VIXCLS` to `DBA`, `DBB` or `DBE`. That file holds only the edges that a draw may suggest, so it does not show that the graph found none. The edges that it does list into `DBB` (South African stocks, the Danish interbank rate) and into `DBE` (euro-area inflation) already have units. The thesis uses no edge.

## The exact rule

- **Universe:** `DBA`, `DBB` and `DBE` (Invesco DB Agriculture, Base Metals and Energy).
- **Signal:** `mean(series(fred.VIXCLS), smooth) < median(series(fred.VIXCLS), window)`, with `smooth: 20` and `window: 252` daily values. Each value is read as it was public then.
- **Position:** when the signal holds, a third of the book in each fund. Else three-month bills.
- **Rebalance:** daily.
- **Benchmark:** the three funds held in equal parts.
- No parameter was tuned, and no other window was tried.

## The result expected, and what refutes it

Expected: a Sharpe ratio above that of the three funds, with a smaller largest loss, and less than 3% of the book traded a day.

Refuted if the net Sharpe ratio is not above that of the three funds, or if the net mean excess over them is not above zero. The mechanism is also refuted if the funds' return in the calm days is no better than in random spells of the same length.
