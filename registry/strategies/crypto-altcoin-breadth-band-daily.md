## In brief

- **Claim:** Bitcoin and ether earn their return while most altcoins rise too, so holding them only then beats holding them always.
- **Rule:** Hold both in equal shares from the day four of five altcoins close above their 50-day mean until at most one does, else bills.
- **Result:** Sharpe +0.32 against buy and hold's +0.77 and 1/N's +0.74 from 2019 to 2026, with a drawdown of 72% against 77% for both; rejected.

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

## The result

The test: `scripts/backtest.py crypto-altcoin-breadth-band-daily`, on Coinbase Exchange daily bars from 2019-05-09 to 2026-12-23 (2,786 periods). The run starts once each of the five altcoins has 50 bars. Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax. This is the family's first trial.

| Metric | Strategy, net | Buy and hold | 1/N of the two |
| --- | --- | --- | --- |
| A year | +6.5% | +32.1% | +29.3% |
| Sharpe ratio | +0.32 | +0.77 | +0.74 |
| Maximum drawdown | 72.1% | 77.2% | 77.4% |

**The verdict is rejected.** The deflated Sharpe ratio is 0.808 over 1 trial, against the level of 0.95. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.107% a period. The drawdown is over the cap of 50%.

**The thesis is refuted.** The Sharpe ratio is below the benchmark's, which the thesis named as its refutation. The other two expected results failed too: the drawdown is about 5 points smaller, not a quarter smaller, and costs take 56% of the Sharpe ratio before costs, not less than a third.

- **The gate picks slightly better days, but not by enough.** The book was in the market on 1,123 days (40%). On those days the benchmark's Sharpe ratio over bills was about 1.18 a year, against about 0.62 on the other 1,663 days. Each figure has a standard error of about 0.5, so the gap may be chance. The harness's test against random gates of the same exposure agrees (p-value 0.70, after costs).
- **It missed a large part of the rise.** The benchmark's mean return on the days outside was still well above the bill rate. In 2024 most of its gain (0.41 of 0.54 in log return) came while the book was in bills. That is the case the thesis named: bitcoin rose without the altcoins.
- **The band still trades too much.** The book made 45 round trips, with a median of 13 days, and 18 of them lasted a week or less. The altcoins move together, so the count goes from 4 to 1 in a few days, and the two lines filter little. Turnover is 3.6% of the book a day.
- **It didn't avoid 2022.** The book was in the market on 62 days of that year, in short rallies that failed. The benchmark lost 0.53 in log return on those days, about as much as the 0.56 on the other 303.
- **After the source.** The whole run is after the source's sample end of 2018. From there the Sharpe ratio over bills is +0.39 against the benchmark's +0.82, as the check counts it.
- **Warnings.** The lower tail exponent is 1.92, so the kurtosis-based errors may not hold. The run covers the Covid crash but no earlier crisis.

## What it had to do without

- **A breadth of the whole market.** Five coins stand in for hundreds. All five are still listed, so the breadth never counts a coin that died. No registered dataset gives the largest coins of each day (`wanted`).
- **Years before 2019.** Coinbase listed the fifth altcoin in 2019, so the boom of 2017 and the fall of 2018 are not in the run.
- **Quoted spreads.** Each coin's spread is the harness's estimate from daily ranges.

## Literature

No literature issue was opened. Both sources already have a page in `docs/literature/`.
