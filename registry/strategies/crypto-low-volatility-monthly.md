# The four calmest of the coins Coinbase listed by 2019, monthly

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
