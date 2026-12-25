## In brief

- **Claim:** Between bitcoin cash and bitcoin, the coin further above its 30-day mean keeps doing better the next day.
- **Rule:** Each day, hold whichever of BCH-USD and BTC-USD closes further above its 30-day mean, and bills when neither is above it.
- **Result:** Sharpe -0.45 against buy and hold's +0.94 and 1/N's +0.75 from 2015 to 2026, with a drawdown of 100% against 91% and 95%; rejected.

## The claim

Between bitcoin cash and bitcoin, the coin whose close is further above its own 30-day mean keeps doing better over the next day. So a book that holds, each day, only the stronger of the two, and holds bills when neither closes above its 30-day mean, beats a book that holds both in equal halves, with a smaller drawdown.

## The mechanism

Bitcoin cash is a fork of bitcoin from August 2017. The two coins share their history before the fork and their mining algorithm, so news about the parent reaches the fork, and news about the fork (a change to its rules, a split of its own, a listing or delisting) reaches it alone. Liu, Tsyvinski and Wu find that crypto momentum is a priced factor among the larger coins, and they explain it with slow reaction to news. If news about one coin reaches its price over days, not at once, then the coin that has trended up recently should keep outrunning the other.

The filter on its own trend adds a second, time-series leg: when neither coin is above its 30-day mean, the crypto market as a whole is falling, and the book holds bills. Who loses to it: holders who keep both coins through a long fall of the fork against its parent, as bitcoin cash had from 2018, and buyers who come in late to the coin that is falling behind.

## The sources

- Liu, Tsyvinski and Wu, "Common risk factors in cryptocurrency" (2022), reviewed in `docs/literature/crypto-risk-factors.md`. The review reads the NBER working paper w25882 of May 2019. Its sample runs from 2014 to 2018, and it states no exact last day, so the sample end here is the year 2018, and the publication the year 2019. BCH-USD on Coinbase starts in December 2017, so almost all of this test is after the source's sample.
- The related trials: `eth-btc-rotation-monthly` (the same idea on bitcoin and ether, monthly, always in one coin; candidate, but below 1/N after costs) and `fil-btc-own-trend-gate` (a coin's own 50-day trend as a gate; rejected). This unit is a new rule: daily, on the fork and its parent, scored by the close over its mean, with a filter to bills.

No new source was read: this run is unattended and builds from `docs/literature/` only.

## What the dependency graph says

Neither `docs/tickers/BCH-USD.md` nor `docs/tickers/BTC-USD.md` exists yet, and `registry/graphs/suggested-edges.json` (the build as of 2020-01-01) has no edge onto BCH-USD or BTC-USD. So the thesis uses no edge from the graph.

## The exact rule

- Tickers: BCH-USD and BTC-USD, Coinbase Exchange daily bars. Coins trade every day.
- Score: each coin's close over the mean of its last `window: 30` daily closes.
- Condition: the score is above `level: 1`, so the coin closes above its 30-day mean.
- Sizing: `side: long`, `top: 1`, `weights: equal`. Hold all of the book in the coin with the higher score that passes the condition. When neither passes, hold bills.
- Horizon: daily.
- Benchmark: 1/N of the two coins (the default).
- The 30-day window and the level 1 are this thesis's own choices, and no other value is tried.

## The result expected, and what refutes it

Expected: a Sharpe ratio after costs above 1/N's, and a maximum drawdown well below 1/N's, since the book is in bills through the long falls.

Refuted if the Sharpe ratio after costs is at or below 1/N's, or the harness's verdict is `rejected`. Costs are the main risk: a daily switch between two coins and bills can trade often, and each switch trades the whole book.

## The result

The test: `scripts/backtest.py bch-btc-dual-trend-daily`, on Coinbase Exchange daily bars from 2015-08-20 to 2026-12-12 (4,133 periods), with idle cash at the bill rate. BCH-USD lists on Coinbase in December 2017. Before that, only BTC-USD can be held, so the rule is a 30-day trend filter on bitcoin.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.114 against the level 0.95, over 1 trial. StepM doesn't reject zero alpha. The mean excess over the benchmark after costs and tax is −0.0024 a period.

| Metric | Strategy, net | Buy and hold | 1/N of the two |
| --- | --- | --- | --- |
| A year | −36.4% | +50.8% | +33.0% |
| Sharpe ratio | −0.36 | 0.95 | 0.76 |
| Maximum drawdown | −100.0% | −91.1% | −94.9% |

Buy and hold holds BTC-USD from 2015 and buys BCH-USD with an equal share of the book when it lists (#1422). The book is in a coin 61% of the time, in 164 separate spells. Its turnover is 0.15 of the book a day, about 55 times the book a year.

**The thesis didn't hold.** The Sharpe ratio after costs is below 1/N's, and the verdict is `rejected`. The thesis named both as refutations. The drawdown is not smaller than 1/N's, as the thesis expected: costs took almost all of the book.

**Costs did the most damage.** The harness's trading-speed check finds that costs take 137% of the Sharpe ratio before costs, over Carver's limit of a third. So there was some return before costs, but less than the costs. A 30-day mean crosses often in a market as volatile as crypto. Each cross moves the whole book into or out of a coin, or from one coin to the other, which trades the whole book twice. The spreads come from each bar's range (#1175), so they may be too large, but the true spread would have to be far smaller to save the rule.

**After the source.** The source's sample ends in 2018. In the 2,903 periods after it, the Sharpe ratio is −0.77 against the benchmark's +0.86. Before it, in 1,230 periods that are mostly bitcoin alone, it is +0.78 against +1.23. So the rule fell behind both before and after the source's date. After the date, the period of the fork and its parent, it fell behind by much more.

## What it had to do without

- **Quoted spreads.** The cost of each switch comes from spreads estimated from each bar's high and low, not from Coinbase's real quotes.
- **A longer sample for the pair.** BCH-USD lists on Coinbase in December 2017. So the period of the fork and its parent is about nine years, and the rule holds bitcoin alone before then.
- **Survivors.** Both coins are still listed. A fork that died would test the rule more fairly.

## Datasets that would make it better

`crypto-quoted-spreads` is recorded under `wanted`. It would show how much of the loss is the range estimate of the spread and how much is the real cost of trading.

## Literature

No new source. The thesis cites only Liu, Tsyvinski and Wu, which `docs/literature/crypto-risk-factors.md` reviews. So no literature issue was opened.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from −0.45 to −0.43, and the largest drawdown stays at 100.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
