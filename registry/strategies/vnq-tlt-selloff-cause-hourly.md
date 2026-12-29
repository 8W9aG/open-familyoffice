# REITs until stocks fall for a quarter, then long Treasuries if they rose, hourly

## What failed in `vnq-bill-yield-hourly`

[`vnq-bill-yield-hourly`](vnq-bill-yield-hourly.md) left `VNQ` when the three-month Treasury yield was above its level four daily values before. It was rejected, with a Sharpe ratio of −0.08 against +0.31. Its record shows three faults:

- **The signal was late.** FRED's archive makes each yield public 2 to 3 days after its day. So the rule read an old change in the yield.
- **It traded too often.** It made about 700 trades, and its costs summed to 132% of its capital.
- **It read every rise in the yield as bad for REITs.** Random exposures with the same mean beat it 99% of the time.

This revision answers each one:

- **A prompt signal.** It reads the hourly price of `TLT` (long-term Treasuries), which falls when long yields rise. The registry has no hourly bars of a short-term Treasury fund.
- **A slow signal.** It reads the change over a quarter in place of four days, and a band keeps each state until the change has gone.
- **The cause of the rise.** It leaves REITs only when stocks fall too.

## The claim

A rise in yields hurts REITs when stocks also fall, and not when growth causes it. When stocks fall and yields fall too, long-term Treasuries are the better holding. So a book that holds `VNQ` until `SPY` has fallen over a quarter, then holds `TLT` if `TLT` has risen and bills if not, earns a higher Sharpe ratio than `VNQ` and `TLT` bought and held. Its largest drawdown is also smaller.

## The mechanism

- **Stocks up, yields up or down.** Growth pays for the higher yield: rents and occupancy rise with it. The holder of REITs collects the rent and the premium for risk.
- **Stocks down, Treasuries up.** The market fears a recession. REITs carry debt and fall with stocks. Investors who must hold safe assets buy Treasuries for months, because the central bank cuts its rate in steps.
- **Stocks down, Treasuries down.** The market fears inflation or a higher policy rate. The rate that discounts rents and coupons rises, so REITs and Treasuries both lose. Bills lose nothing.

The holders who lose to the rule are those who keep REITs through a long fall, and sell late.

**What speaks against it.** The rule waits for a fall before it moves, so it misses the first part of each fall and of each recovery. In a short crash, such as that of 2020, it can sell low and buy back higher.

## The sources

No paper states this rule. These pages in `docs/literature/` bear on it:

- **Main source: Campbell, Sunderam and Viceira (2017)**, [`campbell-sunderam-viceira-bonds.md`](../../docs/literature/campbell-sunderam-viceira-bonds.md). The covariance of stocks and Treasuries changes sign over time. Treasuries were bets on inflation in the 1980s and hedges against deflation in the 2000s. So a fall in stocks doesn't always come with a gain in Treasuries, and the rule looks at both. Its data end in 2014Q4, and it was published on 2017-09-05.
- **Pierzak (2025)**, [`reits-rising-falling-rates.md`](../../docs/literature/reits-rising-falling-rates.md). REITs had positive four-quarter returns in 78% of the periods when yields rose. Their worst periods had falling yields and weak growth.
- **Banati et al. (2015)**, [`reit-interest-rate-risk.md`](../../docs/literature/reit-interest-rate-risk.md). REITs load on the stock market first, and on bonds second.
- **Baele, Bekaert, Inghelbrecht and Wei (2020)**, [`flights-to-safety.md`](../../docs/literature/flights-to-safety.md). Treasuries gain when stocks fall under stress.

## What I knew before the test

- `vnq-tlt-rotation-spy-volatility-hourly` moves between the same two funds on the volatility of `SPY`. It is a candidate: its Sharpe ratio was +0.53 against +0.30, and its drawdown 48%. It bought `VNQ` too early, in December 2008.
- `vnq-real-yield-shock-band` leaves `VNQ` only after a large rise in the real yield. Its Sharpe ratio was +0.58 against +0.37, and it was rejected.
- `vnq-real-yield-unpaid-rise` asks for a rise in the real yield and a fall in `VNQ`. Its Sharpe ratio was +0.28 against +0.33, and it was rejected.
- I know the history: Treasuries rose in 2008 and fell with stocks in 2022. The rule would act well in both years. So those two years are weak evidence for it.

The harness counts two trials in this family. A fair count is higher, because the units above shaped this rule.

## What the dependency graph says

Section 4 of [`docs/tickers/VNQ.md`](../../docs/tickers/VNQ.md) and of [`docs/tickers/TLT.md`](../../docs/tickers/TLT.md) say that the latest build has no usable edge for either fund. The revised unit rested on the edge from `^IRX` to `VNQ` in the build as of 2020-01-01, and that edge did not hold. This rule uses no edge.

## The exact rule

- **Tickers:** `VNQ` and `TLT`, on hourly bars from `alpha-vantage-intraday`. The rule reads `SPY` and never holds it.
- **The window:** 441 hourly bars, which is a quarter (63 sessions of 7 bars).
- **Stocks are falling:** the state starts when `SPY`'s price is more than 3% below its price 441 bars before. It ends when the change is at or above 0, or when the last bar past the 3% line is 441 bars old.
- **Treasuries are rising:** the state starts when `TLT`'s price is more than 3% above its price 441 bars before. It ends when the change is at or below 0, or when the last bar past the 3% line is 441 bars old.
- **The book:** `VNQ` at 100% while stocks aren't falling. While they are, `TLT` at 100% if Treasuries are rising, and three-month Treasury bills if not.
- **Parameters:** `quarter: 441`, `open: 0.03` and `close: 0`. I chose them before any test, and I run this one version only. The 3% line is a little under half of a usual quarter's move in either fund.
- **Benchmark:** `VNQ` and `TLT` bought and held.

## The result expected, and what refutes it

Expected: a Sharpe ratio about 0.1 above the benchmark's, a drawdown near 40%, and under 10 trades a year.

The thesis is refuted if the net Sharpe ratio is at or below the benchmark's, or if the largest drawdown isn't smaller. If both hold but the exposure null doesn't reject, the claim about timing isn't supported. If the mean excess after 2014-12-31 is at or below 0, the claim doesn't hold out of the source's sample.
