## In brief

- **Claim:** Each of bitcoin cash and bitcoin keeps a slow trend, so holding each with half of the book only inside its own 90-day trend band beats holding both.
- **Rule:** Each coin holds half of the book from a 90-day return above 10% until that return is at or below 0, and the half is in bills otherwise.
- **Result:** Sharpe +0.50 against buy and hold's +0.91 and 1/N's +0.72 from 2015 to 2026, with a drawdown of 75% against 91% and 95%; rejected.

## The claim

Bitcoin cash and bitcoin each keep a slow trend, and a book that holds each coin with a fixed half of the book while that coin's own 90-day trend holds, and puts that half in bills when it ends, beats 1/N of the two after costs, with a smaller drawdown. The trend opens at a 90-day return above 10% and closes only at a 90-day return at or below 0, so a small move about one line doesn't trade.

## The mechanism

This is a revision of `bch-btc-dual-trend-daily`, which was rejected. Costs took 137% of its Sharpe ratio before costs. Its 30-day mean was crossed often, and each cross, or each switch from one coin to the other, traded the whole book. Before costs it had some return. This revision keeps the trend and removes the causes of the turnover:

- A 90-day return in place of a 30-day mean, so the signal changes more slowly.
- Two lines in place of one (the `band` operator): a position opens above +10% and closes at or below 0. A move between the lines doesn't trade.
- No switch between the coins. Each coin has its own fixed half of the book (`cap: 0.5`), so one coin's signal never trades the other coin. A signal moves only half of the book.

The mechanism is the same as the parent's: Liu, Tsyvinski and Wu find momentum among the larger coins and explain it by slow reaction to news. A coin's own trend (time-series momentum) holds the coin through a long rise and puts its half in bills through a long fall. Who loses to it: holders who keep a coin through a long fall, such as bitcoin cash against the dollar from 2018, and late buyers.

## The sources

- Liu, Tsyvinski and Wu, "Common risk factors in cryptocurrency" (2022), reviewed in `docs/literature/crypto-risk-factors.md`. The review reads the NBER working paper w25882 of May 2019. Its sample runs from 2014 to 2018, and it states no exact last day, so the sample end here is the year 2018, and the publication the year 2019, as in the parent.
- The parent, `bch-btc-dual-trend-daily` (rejected, costs), and `crypto-efficiency-band-hourly`, which uses `band` with a fixed half a coin in the same way.

No new source was read: this run is unattended and builds from `docs/literature/` only.

## What the dependency graph says

Neither `docs/tickers/BCH-USD.md` nor `docs/tickers/BTC-USD.md` exists, and `registry/graphs/suggested-edges.json` has no edge onto BCH-USD or BTC-USD. So the thesis uses no edge from the graph.

## The exact rule

- Tickers: BCH-USD and BTC-USD, Coinbase Exchange daily bars. Coins trade every day.
- Signal for each coin: `band(return(price, window), open, close, hold)`, with `window: 90`, `open: 0.1`, `close: 0` and `hold: 365`. The coin is in its trend from the day its 90-day return goes above 10% to the day the 90-day return is at or below 0, or 365 days after the last day above 10%.
- Condition: the signal is above `zero: 0`.
- Sizing: `side: long`, `weights: equal`, `cap: half` with `half: 0.5`. Each coin in its trend holds half of the book. The rest is in bills.
- Horizon: daily.
- Benchmark: 1/N of the two coins (the default).
- `family: bch-btc-dual-trend-daily`. The values 90, 0.1, 0, 365 and 0.5 are this thesis's own choices, and no other value is tried.

## The result expected, and what refutes it

Expected: turnover far below the parent's 0.15 of the book a day, costs below a third of the Sharpe ratio before costs, a Sharpe ratio after costs above 1/N's, and a maximum drawdown well below 1/N's.

Refuted if the Sharpe ratio after costs is at or below 1/N's, or the harness's verdict is `rejected`.

## The result

The test: `scripts/backtest.py bch-btc-trend-band-daily`, on Coinbase Exchange daily bars from 2015-10-29 to 2026-12-15 (4,066 periods), with idle cash at the bill rate. BCH-USD lists on Coinbase in December 2017. Before that, only BTC-USD can be held, with at most half of the book.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.727 against the level 0.95, over 2 trials in the family. StepM doesn't reject zero alpha. The mean excess over the benchmark after costs and tax is −0.00097 a period, and the maximum drawdown of 73.5% is over the cap of 50%.

| Metric | Strategy, net | Buy and hold | 1/N of the two |
| --- | --- | --- | --- |
| A year | +15.4% | +46.9% | +29.5% |
| Sharpe ratio | 0.53 | 0.91 | 0.73 |
| Maximum drawdown | −73.5% | −91.1% | −94.9% |

The book is in a coin 61% of the time, and its mean gross exposure is 44%. Its turnover is 0.022 of the book a day, about 8 times the book a year, against the parent's 0.15 a day.

**The revision fixed the costs, but the thesis didn't hold.** Turnover fell to a seventh of the parent's, and costs now take 34% of the Sharpe ratio before costs, just over Carver's limit of a third, against 137% for the parent. The Sharpe ratio after costs went from −0.36 to +0.53. But it is below 1/N's and buy and hold's, and the verdict is `rejected`, which the thesis named as refutations. The drawdown is smaller than 1/N's, as the thesis expected, but it is still 74%: the bands close only at a 90-day return of 0, so each half rides a large part of each fall. The exposure-matched check agrees: the rule did no better than buy and hold at the same exposure (exposure null p-value 0.64).

**After the source.** The source's sample ends in 2018. Before that date, in 1,160 periods that are mostly bitcoin alone, the Sharpe ratio is +1.28 against the benchmark's +1.16. In the 2,906 periods after it, it is +0.38 against +0.84. So the trend gate helped only in the early bitcoin sample, and not after the source's date, when bitcoin cash is in the book.

## What it had to do without

- **Quoted spreads.** The cost of each trade comes from spreads estimated from each bar's high and low, not from Coinbase's real quotes.
- **A longer sample for the pair.** BCH-USD lists on Coinbase in December 2017.
- **Survivors.** Both coins are still listed.

## Datasets that would make it better

`crypto-quoted-spreads` is recorded under `wanted`, as in the parent. With costs at about a third of the Sharpe ratio before costs, real quotes would show whether the range estimate is too high.

## Literature

No new source. The thesis cites only Liu, Tsyvinski and Wu, which `docs/literature/crypto-risk-factors.md` reviews. So no literature issue was opened.
