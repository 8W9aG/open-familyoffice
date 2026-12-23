# Bitcoin in weeks when ether is beating it

Draw `draw-1223090131`: an explore draw for a weekly strategy in the crypto market. This thesis is committed before any test.

## The claim

Bitcoin earns more for its risk in weeks after ether has beaten it over a quarter. So a book that holds bitcoin only in those weeks, and bills in the others, has a higher Sharpe ratio and a smaller drawdown than bitcoin held always.

No unit in the registry reads the ether to bitcoin ratio as a gauge of the whole market. `eth-btc-rotation-monthly`, `eth-btc-momentum-hourly` and `eth-btc-ratio-hourly` read it to choose between the two coins, and they are always in one of them.

## The mechanism

Ether is the more speculative of the two large coins. Buyers who enter crypto with a wish for risk move from bitcoin to ether and then to smaller coins. When they lose that wish, they sell in the reverse order. So the ratio of ether to bitcoin shows whether the marginal buyer is adding risk or shedding it, apart from the level of the market itself.

The ratio can lead bitcoin only if some holders don't watch it. Many hold bitcoin alone, as a store of value or a hedge, and don't follow the rest of crypto. News about the demand for crypto risk then reaches ether first and bitcoin later. This is the slow spread of news between segments that Menzly and Ozbas (2010) describe in stocks.

The ones who lose to it are the bitcoin-only holders who buy or keep the coin while money is already leaving the riskier part of the same market.

## The sources

- **Main source:** Lior Menzly and Oguzhan Ozbas, "Market Segmentation and Cross-predictability of Returns", *Journal of Finance* 65(4), 2010 (`docs/literature/market-segmentation-cross-predictability.md`). Stocks in related industries predict each other's returns, more so where fewer informed investors are present. It was published in 2010. Our page read a 2006 draft, whose sample ends in December 2002, and not the published article. So the spec gives only the publication year. The paper holds no coin and tests no gate: the step to ether and bitcoin is this thesis's own.
- **Support in this registry:** `crypto-junk-rally` holds bitcoin and ether after junk stocks beat quality stocks. It is a candidate, with a Sharpe ratio of +0.76 against BTC-USD's +0.99. So risk appetite read from stocks cut the drawdown, and did not beat bitcoin's Sharpe ratio. This unit reads the appetite inside crypto.
- **The case against:** Baker and Wurgler (2006, `docs/literature/baker-wurgler-investor-sentiment.md`) find that speculative stocks earn less after high sentiment. If ether's lead is a late sign of a mania, bitcoin should do worse after it, not better.
- No web search was made: this is an unattended run (#1528).

## What the dependency graph says

`registry/graphs/suggested-edges.json`, the build as of 2020-01-01, has no edge that touches a coin. There is no ticker report on `BTC-USD` or `ETH-USD`. The thesis uses no edge, and sets no `edges`.

## Hindsight

The rule was written with a general knowledge of crypto's history. Ether beat bitcoin in 2017 and in 2020 to 2021, which were strong years, and lagged it for most of 2022 to 2025, which holds both a crash and a long rally. So the first part of the sample favours the thesis by memory, and the second part doesn't. The spans before and after the end of 2021 are reported apart for that reason.

## The exact rule

- **Held:** `BTC-USD` on Coinbase Exchange. **Read only:** `ETH-USD` on the same venue.
- **Gate:** at the start of each week, hold bitcoin when the ratio of ether's close to bitcoin's has risen over the last 90 daily bars. Otherwise hold three-month bills.
- **Parameters:** `quarter: 90`, `zero: 0`. The window is a quarter, long enough that the gate doesn't flip each week at Coinbase's fees. No other value is tried.
- **Benchmark:** `BTC-USD`, bought and held.
- **Costs:** Coinbase Advanced's fees, with the harness's spread.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio after costs above bitcoin's, a clearly smaller drawdown, and a higher mean return a day for bitcoin in open weeks than in shut ones.
- **Refuted:** a Sharpe ratio at or below bitcoin's after costs, or a mean return of bitcoin in shut weeks at or above its mean in open weeks. A smaller drawdown alone only shows that the book holds less.
- **Also asked:** whether bitcoin's own 90-day return explains the gate. If the open weeks are only the weeks when bitcoin itself rose, the ratio adds nothing to a trend rule.
