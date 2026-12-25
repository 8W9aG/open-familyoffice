# Coffee and sugar against last week's move in the Brazilian real

Draw `draw-1210044103`: an explore draw for a weekly strategy in the futures market. Its suggestions put the tickers that no strategy uses alone first, coffee (`KC`) among them. This thesis was written before any test.

## In brief

- **Claim:** Coffee and sugar futures follow last week's move in the Brazilian real, as Brazil supplies both.
- **Rule:** Each week, hold KC and SB long after the real rose over five days, and short after it fell.
- **Result:** Return -25.1% a year against bills' +2.0% from 2000 to 2026, Sharpe -1.05, with a drawdown of 100%; rejected.

## The claim

Brazil grows about a third of the world's coffee and exports more sugar than any other country. When the Brazilian real falls against the US dollar, Brazil's growers and mills get more reals for each dollar of coffee or sugar, so they sell more, and the dollar price of both falls in the weeks after. So the real's move over the last week forecasts the next week's move in coffee and sugar futures, in the same direction as the real. A rule that holds `KC` and `SB` long after the real rose for a week, and short after it fell, earns a net Sharpe ratio above zero.

## The mechanism

The price of a commodity that one country supplies is set partly in that country's currency. A weaker real raises the price in reals that a Brazilian grower gets. Growers and mills hold stocks and sell more of them when the price in reals is high, and exporters forward-sell more of the next crop. That extra supply pushes down the dollar price. The currency market is deep and fast, and it moves on news about Brazil's rates, politics and capital flows. The coffee and sugar futures markets are thinner, and the physical selling that the real causes takes days or weeks to show up as sales. So the price of the futures can follow the real with a lag.

Chen, Rogoff and Rossi (2010) found a more general form of this: the exchange rates of commodity exporters forecast the dollar prices of the commodities they export, in and out of sample. Their argument is that the exchange rate is an asset price that looks forward, so it prices news about the commodity first.

Who loses: the futures traders who trade coffee and sugar on their own news and lag the currency, and the hedgers who must roll at the price of the day.

## The sources

- Chen, Y.-C., Rogoff, K. S. and Rossi, B. (2010). Can exchange rates forecast commodity prices? *The Quarterly Journal of Economics*, 125(3), 1145–1194. Published in the August 2010 issue (the journal's page gives 1 August 2010; it was read through a summary, not verbatim). The pages that could be read state no sample end, so none is given here, and the spec gives only `published`. The abstract says that "commodity currency" exchange rates predict global commodity prices. Its currencies are the large exporters of the paper's own choice, and the paper's data are not weekly as far as the readable pages show. The Brazilian real, the two softs and the weekly step are this test's choices, not the paper's. Literature issue #1587 is open for it.
- `commodity-currencies-lead-commodities` tested the paper's direction on a daily basket of the Australian, New Zealand and Canadian dollars against five commodity ETFs, held long or in bills. It was rejected: Sharpe +0.01 against the equal-weight book's +0.20. This unit differs in three ways. It reads one exporter's currency against that exporter's own dominant exports, where the supply link is direct. It acts weekly. And it holds the softs short as well as long. It is a new idea, not a revision of that unit, so it is its own family.

## What the dependency graph says

No ticker report covers `KC` or `SB` (`docs/tickers/` has neither), so no report's section 4 lists edges into them. `DEXBZUS` is registered in this PR, so the graph's build of 2026-12-08 does not hold it, and no edge from it was tested. The rule uses no graph edge.

## The exact rule

- Tickers: `KC` (coffee "C", ICE) and `SB` (sugar No. 11, ICE), Yahoo's continuous front months, rolled by the provider.
- Signal: FRED's `DEXBZUS`, reals per US dollar at noon in New York (H.10), read as a series, not held, as each value was public then. Its change over its last `window: 5` values, which is one week of business days.
- Score: zero less that change. So the score is positive when the real rose (`DEXBZUS` fell) and negative when it fell.
- Sizing: each week, both tickers by the sign of the score, in equal shares: long both after the real rose, short both after it fell. Gross exposure 1.
- Horizon: weekly. The rule acts at the start of each weekly bar and holds to the next.
- Benchmark: three-month Treasury bills (cash), as the rule is long and short.
- Parameters: one, `window: 5`. It was chosen as one week, to match the horizon, before any test. It is not tuned.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above zero after costs over the whole sample, and above zero after the paper's publication in August 2010.

Refuted if the net Sharpe ratio is not above zero, or if the harness's verdict is rejected (it fails the deflated Sharpe ratio or another check). A positive result before August 2010 and none after it would say the lead was found and then traded away.

## The result

`uv run python scripts/backtest.py brl-leads-coffee-sugar-weekly`, one trial, from 2000-01-04 to 2026-12-09 (6,756 daily periods, rebalanced weekly). From `backtests/brl-leads-coffee-sugar-weekly.json`:

| | the rule | bills |
|---|---|---|
| a year, net | -24.2% | +2.0% |
| Sharpe ratio, net | -0.99 | — |
| largest drawdown | -100.0% | 0% |

The verdict is **rejected**. The deflated Sharpe ratio is 0.000 against 0.95, StepM does not reject a zero alpha, and the mean excess over bills after costs is -0.10% a period. It held a position in 99% of periods, with a mean gross exposure of 99%. It turned over 0.19 of its book a day, about one full reversal in every two weeks. The FF5 and momentum factors explain almost none of it (R² 0.001).

**Costs did most of the damage, but the thesis fails before costs too.** The harness's trading-speed check says that costs take 1,189% of the return before costs. So the return before costs is positive but very small: about a twelfth of the costs, which gives a Sharpe ratio of about +0.1 before costs. That is far from the level that one trial needs to be significant over 27 years. Neither `KC` nor `SB` has a quoted `spread` in its ticker file, so each pays the harness's estimate from the daily range. That estimate is probably much larger than ICE's real spread of about one tick (#1659). A smaller cost would not save the rule. With no cost at all, a Sharpe ratio of +0.1 still fails the deflated Sharpe ratio.

**After the source.** Before the paper's publication in August 2010, the net Sharpe ratio was -0.18. After it, it was -1.42. So the lead was not there to trade away after publication, and the after-the-source check fails.

**The thesis did not hold.** The net Sharpe ratio is not above zero and the verdict is rejected, which are the two conditions in the thesis that refute it. Last week's move in the real does not tell the next week's move in coffee and sugar. One reading: the currency and the softs react to the same news in the same week, so that the forecast that Chen, Rogoff and Rossi found at the quarterly step is already in the price after a week. This unit and `commodity-currencies-lead-commodities` both fail to find a lead from the currency.

## What it had to do without

- **Continuous futures with a stated roll.** `KC` and `SB` are Yahoo's front months, put one after another with no adjustment. Each roll is a jump in the returns that no one could trade (the futures-roll warning).
- **A quoted spread.** The costs are the daily-range estimate, not ICE's quote.
- **A currency price at the same time as the futures' close.** H.10 is the noon rate in New York. The ICE softs close in the early afternoon in New York. The rule reads only what was public at each bar, so the newest value can be a day or more old.
- **Brazil's own data.** Growers' sales, exporters' forward sales and Brazil's stocks of coffee and sugar, which are the mechanism itself.

## Literature

Chen, Rogoff and Rossi (2010) already has an open literature issue, #1587, so no new one was opened. The thesis cites no other source.
