# Altcoins held in weeks when bitcoin is calm

## In brief

- **Claim:** Altcoins earn more for their risk in weeks when bitcoin's own volatility is low, so holding them only then beats holding them always.
- **Rule:** Each week, hold 12 Coinbase altcoins in equal shares when bitcoin's 30-day volatility is below its one-year median, else bills.
- **Result:** Sharpe -0.20 against the 12 coins' buy and hold +0.30 from 2017 to 2026, with a drawdown of 95% against 96%; rejected.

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

## The result

The test: `scripts/backtest.py crypto-altcoins-btc-calm-weekly`, on Coinbase Exchange's daily bars from 2017-09-19, when BTC-USD first has a year of 30-day volatilities to read and LTC-USD trades, to 2026-12-12 (3,372 periods). Each coin enters when it lists, and EOS-USD and REP-USD leave at their last bar. Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax.

| | The strategy, net | The 12 coins bought and held | 1/N of the 12 coins |
| --- | --- | --- | --- |
| A year | −23.9% | −9.8% | −17.8% |
| Sharpe ratio | −0.20 | +0.30 | +0.21 |
| Volatility | 60% | 89% | |
| Largest drawdown | 94.7% | 96.4% | 97.5% |

**The verdict is rejected.** The deflated Sharpe ratio is 0.270 over 1 trial, against the level of 0.95, and StepM does not reject a zero alpha. Its mean excess over the benchmark is −0.096% a period after costs and tax.

**The thesis is refuted.** It named buy and hold's Sharpe ratio after costs as the bar, and the book's −0.20 is far below buy and hold's +0.30 and 1/N's +0.21. Its second test fails too: the coins did better in the weeks the gate shut than in the weeks it was open.

- **The gate did cut the risk.** It was open in 55% of the periods. In the open weeks the volatility of 1/N of the coins was 77% a year, and in the shut weeks it was 102%. That part of the mechanism held: bitcoin's calm does mark the altcoins' calm.
- **But the return did not follow the risk down.** 1/N of the coins returned −0.020% a day in the open weeks (standard error 0.095%), and +0.198% a day in the shut weeks (standard error 0.135%). The gap of 0.22% a day has a t-statistic of about 1.3 against the thesis, so it is not clearly different from zero. But it is in the wrong direction. The volatile weeks held the coins' large rallies, as in 2017, 2021 and 2023, as well as their crashes. That agrees with the case against in the thesis: with no leverage effect in bitcoin, its volatility rises in rallies as well as in falls, and a calm gate leaves the market in both.
- **In the market.** In its 1,855 periods in the market, the book returned −0.034% a day, and it ranks at the 5th percentile of random books with the same exposure (p = 0.95).
- **After the source.** The source's sample ends in 2015, before any of these coins traded on Coinbase, so every period is after it. The Sharpe ratio there is −0.16 against the benchmark's +0.34.
- **Costs.** The gate opened and shut 28 times, and each time the book bought or sold all the coins that traded. With the range-based spreads of these small coins, costs took 51% of capital over the run. The harness warns that costs take 388% of the Sharpe ratio before costs, so before costs the Sharpe ratio was about +0.07. That is still far below buy and hold's +0.30. Costs make the result worse, but they do not decide it.
- **The drawdown is no evidence.** The book's largest drawdown of 94.7% is close to buy and hold's 96.4%. The gate did not keep the book out of the long fall of 2021 to 2022, which happened mostly in calm weeks.

## What the unit had to do without

- **Bitcoin's realised volatility only.** A forward-looking measure, such as Deribit's bitcoin volatility index, would show the market's expected risk, not the last 30 days'. The registry has no such series.
- **A fixed universe of 12 coins.** The coins are those Coinbase listed by 2019. Several list only after 2018, so the early years hold one to five coins. The coins are small, and their spreads are estimated from daily ranges, not quoted.
- **One setting.** The 30-day window and the median of a year are this unit's own, and no other was tried. A different window would be a new trial in the same family.

## Literature

The thesis cites Moreira and Muir (2017), its reply, Harvey et al. on volatility targeting, and Baur and Dimpfl (2018). Each has a page in `docs/literature/`, so no literature issue is opened. This run was unattended and made no web search (#1528).
