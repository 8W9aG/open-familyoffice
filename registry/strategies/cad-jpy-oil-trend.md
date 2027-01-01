# The oil exporter's currency against the oil importer's, on the side of oil's quarter

Draw `draw-0101063757`: an explore draw for a monthly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** After oil has risen over a quarter, the currency of oil-exporting Canada earns more than that of oil-importing Japan.
- **Rule:** Each month, hold the Canadian dollar against the yen while oil is above its 63-day mean, else the yen against it.
- **Result:** Sharpe +0.08, with a return of +2.1% a year against bills' +1.9% from 2000 to 2026, and a drawdown of 20%; rejected.

## The claim

After a quarter in which crude oil rose, the Canadian dollar earns more than the Japanese yen over the next month. After a quarter in which oil fell, it earns less. So each month, hold the Canadian dollar long against the yen when oil is above its three-month mean, and the yen long against the Canadian dollar when oil is below it. The net Sharpe ratio over bills is above 0.

## The mechanism

Canada exports oil and Japan imports almost all of its oil. A rise in the oil price is a transfer of income from Japan to Canada. Part of that transfer should reach the exchange rate late:

- **The payments come late.** Cargoes are priced in US dollars and paid for weeks after they are priced. Contract prices for liquefied natural gas follow oil with a lag of some months. So a Japanese importer must buy more dollars for months after oil rises, and a Canadian exporter has more dollars to sell.
- **The flows don't wait for a good price.** Importers and exporters convert currency to run their business, not to forecast it. They are the ones who lose to the rule: they trade at the rate of the day on which the bill is due.
- **The dollar cancels.** Both currencies are quoted against the US dollar. Oil often falls when the dollar rises, so a rule on one dollar pair mixes oil's news with the dollar's. With one oil exporter against one oil importer, the dollar's own move drops out.

There is a case against the claim. The oil price is public, so currency traders can price the coming flows on the same day. Then the link is strong in the same month, and nothing is left for the next one. Oil and the Canadian dollar against the yen also both follow risk appetite, so the rule can hold a hidden bet on stocks.

## The sources

- Ferraro, Rogoff and Rossi (2015), on oil and the Canadian dollar (#2585, open). It is known here only as it is commonly cited: the link is strong on the same day, and lagged oil changes forecast much less well. That is evidence against the claim.
- Chen and Rogoff (2003), on commodity currencies (#2059, open), also known only as it is commonly cited.
- No source was read that states this rule, so the spec has no `source` and no split at a source's date.
- `cad-oil-catch-up` traded USDCAD each day on its gap to oil's 21-day move, and was rejected. `aud-copper-trend` held the Australian dollar while copper rose, and was rejected. `jpy-cad-policy-uncertainty` holds the same two currencies against each other, but on US policy uncertainty. None of them trades an exporter against an importer on the commodity itself, so this unit starts a family of its own.

The author knew the broad history before the test: oil and the Canadian dollar against the yen fell together in 2008 and 2014, and rose together in 2021 and 2022. That knowledge is of the same-month link. It can still have made the idea look better than it is.

## What the dependency graph says

The reports on [CADUSD](../../docs/tickers/CADUSD.md) and [CL](../../docs/tickers/CL.md) find no usable edge into the currency and none for crude. JPYUSD has no report. The edges suggested from the build as of 2020-01-01 hold none for the yen or the Canadian dollar. The thesis uses no edge.

## The exact rule

- **Tickers:** JPYUSD and USDCAD. JPYUSD long is the yen long, and USDCAD long is the Canadian dollar short. With both on one side in equal halves, the US dollar cancels.
- **Signal:** crude oil's front-month close (Yahoo Finance `CL=F`), read only as a series, at its last value known at the bar. The raw close is used, with no adjustment for the roll, because the price of oil itself sets the payments.
- **Score:** the mean of oil's last 63 closes, less its last close. A mean and a difference also work for the negative close of 2020-04-20, where a percentage change does not.
- **Side:** both pairs long (yen over Canadian dollar) when the score is above 0, so when oil is below its mean. Both short when it is below 0.
- **Rebalance:** monthly, on daily bars. Each pair earns or pays its own gap of short rates, its quoted spread and IBKR's FX commission.
- **Benchmark:** `cash`, because the book is long and short.
- **Parameter:** `window: 63`, one quarter, from the lag of months in the mechanism. It was chosen before the test, and no other value will be run.

## The result expected, and what refutes it

Expected: a Sharpe ratio over bills from 0.0 to 0.3. The large trends in oil, in 2007 to 2008, 2014 to 2015 and 2021 to 2022, should earn the most, and the years when oil had no trend should lose.

Refuted if the net Sharpe ratio over bills is at or below 0. Also refuted if the rule earns less than bills after the two trends of 2007 to 2008 and 2014 to 2015 are over, so from 2016 on: then the lag was a feature of those two episodes only.

## The test

`uv run python scripts/backtest.py cad-jpy-oil-trend` ran the spec once, from 2000-12-04 to 2026-12-31, over 6,785 daily bars. Yahoo's oil history starts in August 2000. The harness charged each pair's spread, IBKR's FX commission and the carry of each side. This is the family's only trial.

## The result

The verdict is **rejected**. Figures are net of costs and before UK tax.

| | The rule | Bills |
| --- | --- | --- |
| Return a year | +2.1% | +1.9% |
| Volatility | 7.4% | 0.1% |
| Sharpe ratio | +0.08 | none |
| Largest drawdown | 19.8% | 0.0% |

- The deflated Sharpe ratio is 0.656, against the level of 0.95, over 1 trial. StepM does not reject a zero alpha.
- The monthly Sharpe ratio over bills is above zero by too little to count: one-sided p 0.36.
- A random exposure of the same size did at least as well in 36% of draws.
- Costs came to 16% of capital over 26 years, and took 16% of the Sharpe ratio before costs. So costs did not decide the result.
- The largest drawdown ran from September 2001 to June 2005.

**The thesis did not hold.** It had two refutation tests. The first was a Sharpe ratio at or below 0, and the rule passed it, but by far less than one standard error (0.20). The second was a return below bills' from 2016 on, and that refutes it. These figures come from the record's daily returns:

| Span | Return a year | Bills a year | Sharpe ratio | Standard error |
| --- | --- | --- | --- | --- |
| 2000-12 to 2003-09, the yen alone | +4.0% | +2.3% | +0.2 | 0.6 |
| 2003-10 to 2015 | +3.5% | +1.3% | +0.3 | 0.3 |
| 2016 to 2026 | +0.2% | +2.4% | −0.4 | 0.3 |

The gain came from a few years. The rule beat bills by 17 points in 2008, by 14 in 2001, by 8 in 2015 and by 6 in 2007. In the 11 years from 2016, it beat bills by more than 1 point in two of them, 2018 and 2021. The rise in oil of 2021 and 2022, which the thesis expected to be among the best spells, gave 2 points and then nothing.

**Why it failed: the link is in the same month.** After the test, a separate calculation compared month-end closes from October 2003, over 278 months, with no costs or carry. It is a description, not another trial.

| | |
| --- | --- |
| Correlation of oil's month with the Canadian dollar against the yen in the same month | 0.39 |
| Correlation of oil's month with the currencies' next month | 0.06 |
| Mean gain in the next month on the rule's side | +0.05% (t 0.5) |
| The same from 2016 | −0.00% (t −0.0) |

So the two currencies do move apart with oil, as the trade between the two countries says they should. But traders price it at once, and the slow payments leave nothing to earn a month later. This is the case against the claim that the thesis named, and it agrees with `cad-oil-catch-up`, which found no catch-up on the US dollar pair.

## What it had to do without

- **The Canadian dollar before September 2003.** Yahoo's USDCAD starts then, so for the first three years the book was the yen against the US dollar, and the dollar did not cancel.
- **Part of the yen's carry.** The Japanese rate was not known yet in 397 of the yen's 6,784 held periods, all counted as no carry.
- **Clean yen closes.** Yahoo's JPYUSD closes of 2008-10-08 and 2008-12-08 are false (#3156), and that of 2008-04-08 also reverses on the next bar. The book moved by up to 9% on those days, and back on the next. Without the six bars the Sharpe ratio changes by about 0.01.
- **The payments themselves.** Monthly customs data on Japan's oil and gas imports would show the lag from price to payment. No such dataset is under `wanted`, because the currencies' next month shows no link to oil that a better measure of the lag could sharpen.

## Literature issues

None opened. Open issues already cover the two papers that the thesis names (#2585 and #2059). This run was unattended, so no new source was searched for.
