## The claim

Bitcoin and ether earn their return while a rise is broad, that is, while most altcoins rise too. A book that holds BTC-USD and ETH-USD only after at least four of five altcoins have closed above their 50-day mean, and until at most one of them still does, has a higher Sharpe ratio after costs than 1/N of the two coins, with a smaller drawdown.

## The mechanism

One market factor drives most coins, and Liu, Tsyvinski and Wu find that momentum in crypto is real among the larger coins. A single coin's trend is a noisy reading of the state of that factor: a listing, a fork or a halving can move one coin alone. The count of coins above their own mean averages this noise away, as each coin gives one vote whatever the size of its move. Altcoins are also the riskiest part of the market. Buyers with new money reach for them, and buyers who must cut risk sell them first. So their breadth should fall before, or early in, a long fall of bitcoin and ether.

Who loses to it: holders who keep the two large coins after the rest of the market has turned, and buyers who come late, once the breadth has already been wide for months.

The case against it: a rise in all altcoins at once can mark the top of a boom, not its middle. And bitcoin sometimes rises alone, as buyers leave altcoins for it. The rule misses those rises.

## The sources

- **Main source:** Liu, Tsyvinski and Wu, "Common risk factors in cryptocurrency" (2022), reviewed in `docs/literature/crypto-risk-factors.md`. The review reads the NBER working paper of May 2019. Its sample runs from 2014 to 2018 with no exact last day, so the sample end here is the year 2018, and the publication the year 2019. The paper ranks coins against each other each week. It doesn't test breadth, or the timing of the market. That step is this unit's own.
- Kaufman, *Trading Systems and Methods* (`docs/literature/kaufman-trading-systems.md`), names breadth as a class of trend signal in its Chapter 12. The review read only that chapter's title, so no rule or number here comes from it.

This run is unattended, so it read no new source.

## What the dependency graph says

Neither `docs/tickers/BTC-USD.md` nor `docs/tickers/ETH-USD.md` exists, and `registry/graphs/suggested-edges.json` has no edge onto either coin. So the thesis uses no edge from the graph.

## What was tried before

Many units time BTC-USD and ETH-USD. They read the coin's own trend (`crypto-momentum-90d-band`), the Nasdaq-100 (`crypto-nasdaq-trend-two-votes`) or macro series. `crypto-altcoins-btc-year-trend-weekly` reads bitcoin to hold altcoins. No unit reads the altcoins to hold bitcoin and ether, and none counts coins. The author of this thesis had seen the results of those units, so the choice of a trend gate with two lines is informed by them.

## The exact rule

- **Held:** BTC-USD and ETH-USD, Coinbase Exchange daily bars, in equal shares, long only.
- **Read, never held:** LTC-USD, BCH-USD, ETC-USD, ZRX-USD and XLM-USD. They are the first five altcoins in the order of the `crypto-coinbase` basket, so no coin was chosen on its result. XRP-USD is left out because Coinbase suspended it from January 2021 to July 2023.
- **Signal:** the breadth is the count, from 0 to 5, of the five coins whose close is above its mean over the last `window: 50` bars.
- **Gate:** `band(breadth, open: 3, close: 1, hold: 365)`. The book opens when the breadth is above 3 (4 or 5 coins). It closes when the breadth is at or below 1, or 365 days after the last day above 3. Between the lines the book keeps its state, so a move of one or two coins doesn't trade.
- **Otherwise:** three-month bills.
- **Horizon:** daily. **Benchmark:** 1/N of the two coins.
- The values 50, 3, 1 and 365 are this thesis's own choices, and no other value is tried.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio after costs above the benchmark's, a drawdown at least a quarter smaller than the benchmark's, and costs below a third of the Sharpe ratio before costs.
- **Refuted:** a Sharpe ratio at or below the benchmark's. A smaller drawdown alone doesn't save the claim, as any rule that holds bills part of the time has one.
