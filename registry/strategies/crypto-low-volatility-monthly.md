# The four calmest of the coins Coinbase listed by 2019, monthly

## In brief

- **Claim:** Among the coins Coinbase listed by 2019, the calmest coins earn more for their risk than the average coin (Kaya and Mostowfi).
- **Rule:** At the start of each month, hold in equal shares the four of 14 coins with the lowest 180-day volatility, long only.
- **Result:** Sharpe +1.15 against BTC-USD's +0.75 from 2016 to 2026, with a drawdown of 91% against 92%; candidate.

## The claim

Among the coins that Coinbase listed against the US dollar by the end of 2019, the coins whose daily returns moved least over the last six months earn a better return for their risk over the next month than the average coin. So a book that holds the four calmest coins, and changes them once a month, has a higher Sharpe ratio than 1/N of the listed coins.

## The mechanism

In stocks, the low-volatility anomaly is read as a cost of leverage and of lottery tastes. Investors who can't borrow, or who want a small chance of a large gain, bid up the most volatile assets, so these earn less for their risk than a calm asset (Frazzini and Pedersen's betting against beta, and the lottery demand that Bali, Cakici and Whitelaw find). Crypto buyers are mostly retail, can borrow little on a regulated venue, and seek large gains, so the same demand could be stronger there. The ones who lose to it are the buyers of the most volatile small coins, who pay too much for their spikes.

A calm coin is also, in this universe, a large one: BTC, ETH and LTC have the deepest markets. So the rule may be a size tilt as much as a volatility tilt. Liu, Tsyvinski and Wu find that small coins earn more, not less, which works against this claim (`docs/literature/crypto-risk-factors.md`).

## The sources

- **Main source:** Kaya, Orçun and Mostowfi, Mehdi, "Low-volatility strategies for highly liquid cryptocurrencies", *Finance Research Letters* 46, article 102422, 2022 (doi:10.1016/j.frl.2021.102422; Crossref gives the issue as May 2022 and shows no retraction). Its sample is highly liquid coins from January 2017 to June 2021, so its sample end is 2021-06-30 and it was published in 2022. Its abstract says that "highly concentrated low volatility cryptocurrency portfolios with six to twelve months volatility look-back and holding period generate statistically significant excess returns". The full text could not be read from this machine (the host timed out), so this rule takes only what the abstract and the listing state.
- **A source against it:** Burggraf and Rudolf, "Cryptocurrencies and the low volatility anomaly", *Finance Research Letters* 40, article 101683, 2021. On about 1,000 coins from 2013 to 2019, sorted into tenths by past volatility, the low-volatility long-short book lost money, and the more volatile coins earned more. Kaya and Mostowfi's reply is that the anomaly lives only among liquid coins, which is what this universe is.

## The exact rule

- **Universe:** the 14 coins of `crypto-momentum-cross-section-3w`: each Coinbase Exchange `*-USD` product, delisted ones too, that had a daily candle with volume in the 300 days to 2019-12-31, less stablecoins, wrapped or staked coins, and XRP, whose 2021-2023 suspension left 904 days of frozen prices. They are ALGO, BCH, BTC, DASH, EOS, ETC, ETH, LINK, LTC, OXT, REP, XLM, XTZ and ZRX. All are listed on a regulated US venue, and they are liquid by crypto's standard. Taking the sibling's universe as it is means that no universe is chosen for this test.
- **Signal:** each coin's volatility, the standard deviation of its daily changes over the last 180 daily bars (about six months, the short end of the paper's six to twelve).
- **Book:** at the start of each month, hold the four coins with the lowest volatility, in equal shares, long only. Four is "highly concentrated" in a universe of 14, and it is the sibling's cut, so no new count is chosen. A coin is ranked only once it has 181 bars. Until more than four coins can be ranked, the book holds every coin that can.
- **Holding:** one month, not the paper's six to twelve: the draw is monthly. A six-month volatility changes slowly, so most months the book keeps most of its coins.
- **No stop-loss.** The paper's portfolios use one, but the abstract doesn't give its level, and a level not stated isn't guessed here.
- **Costs:** Coinbase Advanced's fees, with the harness's spread estimate for each coin.
- **Benchmark:** 1/N of the 14 coins, as listed.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above 1/N's after costs over the whole run, and a mean excess over the benchmark above 0 after 2021-06-30, the source's sample end. A drawdown smaller than 1/N's.
- **Refuted:** a Sharpe ratio at or below 1/N's, or an edge only up to 2021-06-30 and gone after. A book that only matches BTC-USD bought and held would also say that the rule is a size tilt and adds nothing of its own.

## The result

The test: `scripts/backtest.py crypto-low-volatility-monthly`, on Coinbase Exchange's daily bars of the 14 coins from 2016-02-02 to 2026-12-08 (3,963 periods). Each coin is ranked once it has 181 bars. Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax. This is the family's first trial.

| | The strategy, net | BTC-USD bought and held | 1/N of the listed coins |
| --- | --- | --- | --- |
| A year | +85.9% | +56.1% | +19.5% |
| Sharpe ratio | +1.15 | +0.97 | +0.60 |
| Largest drawdown | 91% | 84% | 93% |

**The verdict is paper trade.** The deflated Sharpe ratio is 1.000 over 1 trial (0.993 over 3 trials after the rerun of 2026-12-10, #2470), against the level of 0.95. The mean excess over the benchmark after costs and tax is +0.055% a period, and StepM rejects a zero alpha at a family-wise error of 10%. The verdict reads buy and hold, which holds BTC-USD alone, as the other coins list later. The Carhart alpha is 0.79 a year (standard error 0.24) with a market loading of 1.04, but the factors explain only 7% of the variance.

**The thesis held in part.** The Sharpe ratio is above both 1/N's and BTC-USD's, but the drawdown is larger than BTC-USD's, not smaller.

- **After the source.** After 2021-06-30, the paper's sample end, the Sharpe ratio was +0.62 against the benchmark's +0.37 (1,987 periods), with a mean excess of +0.050% a period. Up to that date it was +1.59 against +1.47 (1,976 periods). So the edge held out of sample, and it was larger in relative terms after the source than before.
- **Where the return came from.** The book held BTC-USD in each of its 131 months, ETH-USD in 96 and LTC-USD in 76 (a replay of the ranking from the cached closes, not the harness's own record). Until 2019 fewer than five coins could be ranked, so the book held BTC, ETH and LTC in equal shares, and its +6,494% in 2017 came from ether and litecoin's rise. From 2019, when the ranking chose four of up to 14 coins, its Sharpe ratio was about +0.97 against BTC-USD's +0.83, both from daily returns without bills. So the edge after 2019 is smaller than the whole run's, but still there.
- **A size tilt.** The calmest coins are the largest ones, so this rule is close to "hold bitcoin, ether and two of the next-largest coins". It can't tell a low-volatility effect from a size effect without market values, which it lists under `wanted`. Its loading on SMB is +0.37 in the Carhart model, but stock factors say little about coins.
- **Costs.** The book turns over about 1% of itself a day. Costs take 7% of its Sharpe ratio before costs, within Carver's limit of a third.
- **Warnings.** The lower tail exponent is 2.77, so the kurtosis-based errors may not hold. The run covers the Covid crash but no earlier crisis.

**Note, 2026-12-10 (#2470): two more trials in the family.** `crypto-low-volatility-12m` takes the paper's best setting, a 12-month look-back and a 12-month holding period, and `crypto-low-volatility-12m-stop` adds a 5% monthly stop-loss. Both are rejected: Sharpe +0.71 and +0.19, against this unit's +1.16. The rerun of the whole family on 2026-12-10, to 2026-12-09, gives this unit a DSR of 0.993 over 3 trials, and it is still paper trade. The numbers above are from the first run.

## What it had to do without

- **The paper's full text.** The host timed out, so the rule takes only the abstract's six-month look-back. The paper's count of coins, its weights and its stop-loss are not known here. The rule has no stop-loss.
- **A one-month holding period,** where the paper holds six to twelve months. The draw is monthly.
- **Market values.** No registered dataset gives a coin's market value, so the rule can't rank within size groups (`wanted`).
- **Spreads.** Each coin's spread is the harness's estimate from daily ranges.

## Literature issues opened

- Issue #2420: Kaya and Mostowfi (2022), the main source.
- Issue #2421: Burggraf and Rudolf (2021), the source against the claim.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from +1.16 to +1.15, and the largest drawdown stays at 91.3%. The verdict stays *candidate*. The text above keeps the figures of the earlier run.
