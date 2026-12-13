# Altcoins held in weeks when bitcoin is calm

## The claim

The smaller Coinbase coins earn more for their risk in weeks when bitcoin itself is calm. So a book that holds 12 altcoins in equal shares in a week only when bitcoin's volatility over the last 30 days is below its median of the last year, and holds bills in the other weeks, has a higher Sharpe ratio and a smaller drawdown than the same 12 coins held always.

## The mechanism

Bitcoin is the market's main collateral and the coin that traders sell first to meet margin. When bitcoin's volatility rises, venues and lenders raise margins and leveraged holders cut their books. They sell the coins with the least liquidity hardest, so in those weeks the altcoins fall more than bitcoin and their volatility rises more. Moreira and Muir (2017) find that in stock factors, volatility rises much more than the expected return does after a calm period ends. So a book that leaves the market when volatility is high has a better return for its risk. This unit takes that one step across assets: it measures the state of the market on bitcoin, the coin with the deepest market, and applies it to the altcoins, whose own volatility is noisier.

The ones who lose to it are the leveraged holders of altcoins who must sell in a volatile week, and the late buyers in the volatile rises that Baur and Dimpfl (2018) describe in these coins.

## The sources

- **Main source:** Alan Moreira and Tyler Muir, "Volatility-managed portfolios", *Journal of Finance* 72(4), 2017, pp. 1611–1644 (`docs/literature/volatility-managed-portfolios.md`). The spec gives `sample_end: 2015` and `published: 2017`, as `crypto-vol-managed-altcoins-hourly` gives them for the same paper. The paper scales a book continuously by the inverse of its variance. This unit uses an on-or-off gate in place of the scale, and measures the volatility on bitcoin, not on the book. Both changes are this thesis's own, and the paper tests neither.
- Dirk G. Baur and Thomas Dimpfl, "Asymmetric volatility in cryptocurrencies", *Economics Letters* 173, 2018 (`docs/literature/asymmetric-volatility-cryptocurrencies.md`). In most altcoins, gains raise volatility by more than losses do. So an altcoin's own volatility rises in its rallies too, and a gate on it would leave the coin in its best weeks. Bitcoin shows no such asymmetry in the paper, so its volatility is the cleaner measure of a volatile market. This is the reason the gate reads bitcoin.
- The case against: `docs/literature/impact-of-volatility-targeting.md` and the review of Moreira and Muir's reply (`docs/literature/volatility-managed-portfolios-reply.md`) find that most of the gain from volatility management in stocks comes from the leverage effect, which Baur and Dimpfl do not find in bitcoin. If bitcoin's volatility does not rise more after falls, a calm gate may leave the market after rises as often as after falls, and lose the return of the rallies.
- The repo's own results: `crypto-vix-calm`, `crypto-baa-calm` and `crypto-credit-calm` gate coins on calm in markets outside crypto. This unit uses crypto's own state.
- No web search was made: this is an unattended run (#1528).

## What the dependency graph says

The graph's latest build has BTC-USD, ETH-USD and BITO among its members, and no other coin. `docs/tickers/` has no report on any coin that this unit holds, and the build of 2020-01-01 suggests no edge into a Coinbase coin. So the graph has no edge into any of the 12 coins. The thesis uses no edge, and sets no `edges`.

## The exact rule

- **Universe:** the 12 coins of `crypto-fomo-week-skip`: LTC, BCH, ETC, ZRX, XLM, EOS, REP, LINK, XTZ, ALGO, DASH and OXT, all `*-USD` on Coinbase Exchange. It is `crypto-momentum-cross-section-3w`'s universe of the coins that Coinbase listed by 2019, less BTC-USD and ETH-USD. It was fixed before any return of this rule was read. It leaves out XRP for its frozen prices in 2021 to 2023, and coins listed later, such as FIL, so that the universe has no choice made with hindsight. EOS and REP were later delisted, and leave at their last bar.
- **Measure:** the volatility of BTC-USD's daily returns over the last 30 daily bars, `volatility(ticker(BTC-USD), month)`.
- **Gate:** hold the coins in a week only when that volatility is below its own median over the last 365 daily bars.
- **Book:** at the start of each week, when the gate is open, hold every coin with a price in equal shares, long only. When the gate is shut, hold bills. BTC-USD is read, never held.
- **Parameters:** `month: 30`, `year: 365`. No other value is tried.
- **Benchmark:** 1/N of the 12 coins. The verdict reads buy and hold of the same coins too, and that is the bar for the thesis, as `crypto-fomo-week-skip` learnt.
- **Costs:** Coinbase Advanced's fees, with the harness's spread estimate for each coin.

## The result expected, and what refutes it

- **Expected:** the gate is open in about half the weeks. The book's Sharpe ratio is above both buy and hold's and 1/N's after costs, and its largest drawdown is clearly below theirs (theirs are near 96%). The coins' mean return a day in open weeks is at least their mean in shut weeks.
- **Refuted:** a Sharpe ratio at or below buy and hold's after costs, or a mean return in shut weeks clearly above the mean in open weeks. A smaller drawdown with no better Sharpe ratio only shows that the book holds less, and does not support the thesis.
