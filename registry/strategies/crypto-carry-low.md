# BTC and ETH in quarters after a low bitcoin futures carry

Draw `draw-1209071833`: an explore draw (`strategies`, `crypto`, `quarterly`). This thesis is committed before any test.

## The claim

At the start of each quarter, hold `BTC-USD` and `ETH-USD` in equal shares when bitcoin's futures carry over the last 63 days was low, and three-month Treasury bills otherwise. The carry is read from `BITO`, the ProShares Bitcoin Strategy ETF, which holds CME bitcoin futures and rolls them each month. When the futures trade above spot (contango), each roll sells the cheap expiring contract and buys the dear next one, so `BITO` falls behind spot bitcoin by about the carry. So `BITO`'s 63-day return less `BTC-USD`'s, measured as `return(ratio(BITO, BTC-USD), 63)`, is minus the carry earned over the quarter, plus the fund's fee and noise from the different closing times.

The claim is that crypto earns more in the quarter after a low carry than after a high carry, by enough to beat `1/N` buy-and-hold of the two coins after costs and tax.

No unit in the registry reads the crypto futures basis. `BITO` is in the registry only as a held fund (`bito-vol-managed`, `crypto-turn-of-month-bito`), never as a signal.

## The mechanism

The carry is the price that leveraged long buyers pay to hold crypto through futures. Schmeling, Schrimpf and Todorov (2023) find that it is large, above 10% a year on average and up to 60% a year, and that a high carry predicts future price crashes, as the crash-insurance price rises with it. A high carry means that the long side is crowded and levered. A fall in price then forces margin calls and liquidations, which deepen the fall.

The losers are the levered longs who hold through a high-carry quarter and are liquidated in a crash. The gain to the rule comes from the bills that it holds in those quarters.

## The sources

- Schmeling, M., Schrimpf, A. and Todorov, K. (2023). Crypto carry. BIS Working Paper 1087, published 4 April 2023. Its result is about crash risk, which this rule turns into a timing gate of its own: the paper tests no such gate. The landing page doesn't state the sample end, and the PDF's text could not be read, so the spec gives only `published: 2023-04-04`.

## The rule

- Tickers held: `BTC-USD` and `ETH-USD`, from `coinbase-exchange`. Read only: `BITO`, from `yahoo-finance`.
- At the start of each quarter, hold both coins in equal shares when `return(ratio(ticker(BITO), ticker(BTC-USD)), 63) > -0.03`, and bills otherwise. One gate decides both coins: there is no registered ether futures fund.
- The threshold of -0.03 is fixed before the test. It is the paper's average carry, 10% a year or 2.5% a quarter, plus `BITO`'s fee of 0.95% a year, about 0.25% a quarter. So the rule holds crypto when the carry was below its average.
- The 63-day window is one quarter of trading days. There is no sweep.
- `BITO` starts on 19 October 2021, so the first decision is at the start of 2022. The sample is short, about 19 quarters.

## The result expected, and what would refute it

Expected: in the quarters after a low carry, the coins return more than in the quarters after a high carry, and the rule's Sharpe ratio beats `1/N` of the two coins with a smaller drawdown.

Refuted: the rule's Sharpe ratio is not above the benchmark's, or the quarters after a high carry return as much as the others. With about 19 quarters, a lucky result can't be told from an edge, so a passing result is at most a weak candidate.
