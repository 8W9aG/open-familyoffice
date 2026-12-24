# Altcoins held in weeks when bitcoin is up on the year

## In brief

- **Claim:** Altcoins earn more for their risk in weeks when bitcoin is above its price of a year ago.
- **Rule:** Each week, hold 12 Coinbase altcoins in equal shares when bitcoin's 365-day return is above zero, else bills.
- **Result:** Sharpe +0.45 against the 12 coins' buy and hold +0.34 from 2017 to 2026, with a drawdown of 97% against 96%; rejected.

## What failed in `crypto-altcoins-btc-calm-weekly`

That unit held 12 Coinbase altcoins in a week only when bitcoin's 30-day volatility was below its one-year median. It was rejected, with a Sharpe ratio of −0.20 against buy and hold's +0.30. Its write-up names three faults:

1. **The gate had no sign.** Bitcoin's volatility rises in rallies as well as in crashes. So the calm gate left the market in both, and the coins returned more in the shut weeks (+0.198% a day) than in the open ones (−0.020% a day).
2. **The long fall of 2021 to 2022 came mostly in calm weeks.** So the gate held the coins through it, and the drawdown was 94.7%.
3. **The gate traded too often for these coins.** It opened and shut 28 times, and costs took 51% of capital.

This revision keeps the 12 coins, the weekly clock, the equal shares and the idea that bitcoin shows the state of the market. It changes one thing: the gate reads the direction of bitcoin's last year, not its volatility over the last month.

## The claim

The smaller Coinbase coins earn more for their risk in weeks when bitcoin is above its price of a year ago. So a book that holds the 12 coins in equal shares only in those weeks, and bills in the others, has a higher Sharpe ratio and a smaller drawdown than the same 12 coins held always.

## The mechanism

Moskowitz, Ooi and Pedersen (2012) find that the sign of an asset's last 12 months' return predicts its next month's. They read it as news that spreads slowly at first, and as traders who follow each other later. Bitcoin is the first coin that most new money buys, and the coin that most other coins are traded against. When bitcoin has risen for a year, new buyers and lenders arrive, and part of that money moves on to the smaller coins. When it has fallen for a year, holders leave and the money for the smaller coins dries up first.

The sign repairs each of the three faults, at least in principle. It separates a volatile rally from a volatile crash. It shuts the gate in a long calm fall. And a one-year return changes its sign less often than a 30-day volatility crosses its median.

The ones who lose to it are the holders who keep or add to small coins through a long fall in bitcoin, in the hope of a return to the old price.

## The sources

- **Main source:** Tobias J. Moskowitz, Yao Hua Ooi and Lasse Heje Pedersen, "Time series momentum", *Journal of Financial Economics* 104(2), 2012, pp. 228–250 (`docs/literature/time-series-momentum.md`). The sample ends in 2009, and the paper was published in 2012. It trades each of 58 futures on that future's own 12-month return, long and short, and holds no coin. This unit reads one asset's return to trade others, and it is long only. Both changes are this thesis's own, and the paper tests neither.
- **Support in crypto:** Liu, Tsyvinski and Wu (2022, `docs/literature/crypto-risk-factors.md`) find that a crypto market factor, with size and momentum, prices the cross-section of coins. So one state of the market can matter to all 12.
- **The case against:** Huang, Li, Wang and Zhou (2020, `docs/literature/time-series-momentum-is-it-there.md`) find that a 12-month return rarely predicts one asset's next month, and that most of the profit comes from differences in mean returns.
- No web search was made: this is an unattended run (#1528).

## What the dependency graph says

The latest build has no usable edge into any of the 12 coins. The only report on one of them, `docs/tickers/XTZ-USD.md`, says the same in its section 4. The thesis uses no edge, and sets no `edges`.

## Hindsight

This rule was chosen after the parent's result was read, on the same coins and years. It also follows two facts that anyone who knows crypto's history knows: the large falls of 2018 and 2022 lasted about a year each. So the source's date does not make this backtest a clean out-of-sample test, though every period is after it. The family counts two trials. The 12-month window is the paper's main case, and no other window is tried.

## The exact rule

- **Universe:** the parent's 12 coins: LTC, BCH, ETC, ZRX, XLM, EOS, REP, LINK, XTZ, ALGO, DASH and OXT, all `*-USD` on Coinbase Exchange, delisted ones too.
- **Gate:** hold the coins in a week only when BTC-USD's return over its last 365 daily bars is above 0.
- **Book:** at the start of each week with the gate open, hold every coin with a price in equal shares, long only. With the gate shut, hold bills. BTC-USD is read, never held.
- **Parameters:** `year: 365`, `zero: 0`. No other value is tried.
- **Benchmark:** 1/N of the 12 coins, and buy and hold of the same coins, as for the parent.
- **Costs:** Coinbase Advanced's fees, with the harness's spread estimate for each coin.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio after costs above buy and hold's, 1/N's and the parent's. A largest drawdown clearly below buy and hold's 96%. Fewer than the parent's 28 switches of the gate. A higher mean return a day for 1/N of the coins in open weeks than in shut ones.
- **Refuted:** a Sharpe ratio at or below buy and hold's after costs, or a mean return in shut weeks at or above the mean in open weeks. A smaller drawdown with no better Sharpe ratio only shows that the book holds less.
- **Not expected:** a pass of the 50% drawdown cap. A one-year return turns months after a peak, and these coins can lose more than half in that time.

## The result

The test: `scripts/backtest.py crypto-altcoins-btc-year-trend-weekly --family`, on Coinbase Exchange's daily bars from 2017-08-22 to 2026-12-22 (3,410 periods). Each coin enters when it lists, and EOS-USD and REP-USD leave at their last bar. Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax. Buy and hold is the harness's benchmark, which here resets the 12 coins to equal shares each week, because that did better than never resetting them.

| | The strategy, net | Buy and hold of the 12 coins | 1/N of the 12 coins |
| --- | --- | --- | --- |
| A year | +6.0% | −7.9% | −15.8% |
| Sharpe ratio | +0.45 | +0.34 | +0.25 |
| Volatility | 81% | 90% | |
| Largest drawdown | 96.6% | 96.4% | 97.5% |

**The verdict is rejected.** The deflated Sharpe ratio is 0.743 over 2 trials, against the level of 0.95. StepM does not reject a zero alpha. The monthly Sharpe ratio beats the benchmark's by 0.043, with a one-sided p of 0.175, against the level of 10%. The drawdown is far over the cap of 50%.

**The thesis is not refuted by its own tests, but the evidence for it is weak, and one part of it failed.**

- **The Sharpe ratio is above each bar.** It is +0.45, against +0.34 for buy and hold, +0.25 for 1/N and −0.20 for the parent. The gap to buy and hold is within what chance gives.
- **The gate has the right sign, and the parent's had the wrong one.** The benchmark's coins returned +0.158% a day in the periods with the gate open (standard error 0.107%), and −0.051% a day with it shut (standard error 0.115%). The gap of 0.21% a day has a t-statistic of about 1.3, so it is not clearly different from zero. It is as large as the parent's gap in the other direction, which was not significant either.
- **The drawdown did not fall.** The thesis expected one clearly below 96%, and it is 96.6%. It runs from 2017-12-18 to 2020-03-12. Bitcoin had risen so much in 2017 that its one-year return stayed above zero until November 2018, so the book held the coins through nearly all of the 2018 fall. The gate then stayed shut to May 2019 while the coins rose 32%, and it was open again for the crash of March 2020.
- **Two spells made the difference.** The gate was shut from February 2022 to June 2023, when the coins fell 67%, and from November 2025 to the end, when they fell 40%. Of the four earlier shut spells, the coins rose in two (+32% and +16%) and fell in two (−8% and −13%). So the whole result rests on about two events, and the thesis names the first of them as known beforehand.
- **In the market.** In its 2,285 periods in the market, the book returned +0.149% a day, about the same as the benchmark in those periods. It ranks at the 96th percentile of random books with the same exposure (p = 0.042). That is one test among many, on a rule chosen with hindsight.
- **After the source.** The source's sample ends in 2009, so every period is after it. The Sharpe ratio there is +0.49 against the benchmark's +0.37. This is not a clean out-of-sample test, for the reasons under *Hindsight*.
- **Costs.** The gate opened 6 times, against the parent's 28. Costs take 12% of the Sharpe ratio before costs, against 387% for the parent. This repair worked.
- **Against bitcoin.** The book's mean return is 0.031% a day below that of BTC-USD held always.

## The family

This is the family's second trial. The parent, `crypto-altcoins-btc-calm-weekly`, was rerun with it, and it stays rejected. Its deflated Sharpe ratio falls from 0.270 over 1 trial to 0.095 over 2.

## What the unit had to do without

- **Few turns of the market.** The gate changed state 11 times in nine years. No choice of window on these coins gives many more independent bear markets, so more history is what the test lacks, and it does not exist.
- **A fixed universe of 12 coins,** chosen from those Coinbase listed by 2019. The early years hold few coins, so the fall of 2018 is mostly that of LTC-USD and BCH-USD.
- **Quoted spreads.** The spreads are estimated from daily ranges.

## Literature

The thesis cites Moskowitz, Ooi and Pedersen (2012), Huang, Li, Wang and Zhou (2020), and Liu, Tsyvinski and Wu (2022). Each has a page in `docs/literature/`, so no literature issue is opened. This run was unattended and made no web search (#1528).
