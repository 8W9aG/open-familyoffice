# Coffee and sugar against last week's move in the Brazilian real

Draw `draw-1210044103`: an explore draw for a weekly strategy in the futures market. Its suggestions put the tickers that no strategy uses alone first, coffee (`KC`) among them. This thesis was written before any test.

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

No ticker report covers `KC` or `SB` (`docs/tickers/` has neither), so no report's section 3 lists edges into them. `DEXBZUS` is registered in this PR, so the graph's build of 2026-12-08 does not hold it, and no edge from it was tested. The rule uses no graph edge.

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
