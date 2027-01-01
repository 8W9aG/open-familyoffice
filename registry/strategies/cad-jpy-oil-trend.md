# The oil exporter's currency against the oil importer's, on the side of oil's quarter

Draw `draw-0101063757`: an explore draw for a monthly strategy in the fx market. This thesis was written before any test.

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
