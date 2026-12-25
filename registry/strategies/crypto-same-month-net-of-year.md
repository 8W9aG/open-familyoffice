# The four of the 14 coins Coinbase listed by 2019 whose same calendar month last year ranked highest against their last 12 months, monthly

## In brief

- **Claim:** A coin's return in a calendar month of last year, ranked against its return over the last year, predicts its return in that month.
- **Rule:** Each month, hold in equal shares the four of 14 coins whose same-month rank a year before is highest above their 12-month rank, long only.
- **Result:** Sharpe +0.35 against the benchmark's +0.73 from 2016 to 2026, with a drawdown of 98% against 92%; rejected.

## The claim

Among the 14 coins that Coinbase listed against the US dollar by 2019, a coin's return in a calendar month of the year before predicts its return in that month again, when the rule takes out the coin's return over the whole last year. So a book that holds, at the start of each month, the four coins whose same-month rank a year before is highest above their rank on the 12-month return beats 1/N of the listed coins after costs.

## What failed in the unit that this revises

This unit is a revision of `crypto-same-month-seasonal`, in its family. That unit held the four coins with the highest return over the 30 days that started 365 days before. It was rejected: Sharpe +0.31 against the monthly 1/N's +0.74, and its mean excess over 1/N was about 3.2 standard errors below zero. Its write-up gives one reading of the failure: a coin with a large gain in a month a year before is often a coin in a boom then, and a boom reverses over the next year. So the signal picks a 12-month reversal more than a calendar effect. That unit did not test this reading.

This revision takes the 12-month move out of the signal. A coin that rose most in a month a year before only because it rose in every month of that year gets no credit. A coin that rose in that month more than in the rest of its year gets the credit. If the failure came from the reversal of booms, this book does not carry it. If the calendar effect is real, this book keeps it.

The revision does not reverse the sign of the old signal. A reversed sign would be a rule fitted to the old result.

## The mechanism

The mechanism of `crypto-same-month-seasonal` stays: token releases on a schedule that counts from a coin's launch, upgrades and conferences at the same time each year, and US tax sales in December. These flows come back in the same calendar month, and the holders who must sell or buy on the calendar lose to the rule.

Heston and Sadka (2008) and Keloharju, Linnainmaa and Nyberg (2016) find, in stocks, that a stock's return in the same calendar month predicts its return, and that its return in the other months predicts it with the opposite sign. So the stock signal is a contrast between the same month and the other months. The old unit read the same month only. This unit reads the contrast.

There are reasons to expect little:

- **Only one year back.** The signal is still one month of one year, which is mostly noise.
- **The 12-month return did little alone.** `crypto-reversal-quarterly` (a candidate, Sharpe +0.65 against 1/N's +0.71) and `crypto-frog-in-the-pan-quarterly` (rejected) found no strong signal in the coins' past returns. So the part of the score that comes from the 12-month rank may add little, or it may add a weak reversal bet.
- **Ranks of 14 coins are coarse.** A difference of two ranks over at most 14 coins has few values, and ties are common.

## The sources

- **Heston and Sadka (2008)**, "Seasonality in the cross-section of stock returns", *Journal of Financial Economics* 87(2), 418–445. It is not in `docs/literature/`, and this unattended run reads no web page. Its sample end and publication date weren't read from the source.
- **Keloharju, Linnainmaa and Nyberg (2016)**, "Return seasonalities", *Journal of Finance* 71(4). It is not in `docs/literature/`. Its dates weren't read from the source.
- **Liu, Tsyvinski and Wu (2022)**, read in `docs/literature/crypto-risk-factors.md`. None of its 25 signals for coins is a seasonal signal.
- No source tests a seasonal signal in coins. So the rule is this unit's own, the spec sets no `source`, and the backtest has no split after a source.

## What the dependency graph says

No ticker report in `docs/tickers/` covers a coin, and `registry/graphs/suggested-edges.json` (the build as of 2020-01-01) has no edge onto or from a coin. The thesis uses no edge of the graph, and sets no `edges`.

## The exact rule

- **Universe:** the same 14 coins as `crypto-same-month-seasonal`: BTC, ETH, LTC, BCH, ETC, ZRX, XLM, EOS, REP, LINK, XTZ, ALGO, DASH and OXT, each against the US dollar on Coinbase Exchange.
- **Same-month rank:** the coin's percentile, across the coins with a value, of its return over the 30 daily bars that started 365 bars before: `percentile(lag(return(price, 30), 335))`.
- **Year rank:** the coin's percentile of its return over the last 365 daily bars: `percentile(return(price, 365))`.
- **Score:** the same-month rank less the year rank. Both percentiles are on the same scale, so neither term has a weight to tune.
- **Book:** at the start of each month, hold the four coins with the highest score, in equal shares, long only. Until more than four coins have a score, the book holds every coin that has one. A coin needs 365 bars before it has a score.
- **Costs:** Coinbase Advanced's fees, with the harness's spread estimate for each coin.
- **Benchmark:** 1/N of the listed coins.
- **Parameters:** `month: 30`, `lag: 335`, `year: 365`, `top: 4`. These are the old unit's values and the calendar year, not tuned. This is the second trial in the family.

## The result expected, and what refutes it

- **Expected:** at best a small edge: a Sharpe ratio near or a little above 1/N's, and a mean excess over 1/N better than the old unit's −0.09% a day.
- **Refuted:** a Sharpe ratio at or below 1/N's, or a mean excess over 1/N at or below zero after costs. If the mean excess is still far below zero, the reversal of booms does not explain the old unit's failure.

## The test

`uv run python scripts/backtest.py crypto-same-month-net-of-year`, on Coinbase Exchange's daily bars of the 14 coins from 2016-08-02 to 2026-12-15 (3,788 periods). A coin enters the ranking 365 bars after its first bar. Idle cash earns the three-month bill rate (`DTB3`). Fills pay Coinbase Advanced's fees and the harness's spread estimate. The returns are before UK tax. This is the second trial of the family, so `scripts/backtest.py crypto-same-month-net-of-year --family` also ran `crypto-same-month-seasonal` again, and its record now counts two trials. Its verdict did not change.

## The result

**Rejected, and the thesis is refuted.** The record is `backtests/crypto-same-month-net-of-year.json`.

| | This unit, net | `crypto-same-month-seasonal`, net | 1/N, buy and hold |
| --- | --- | --- | --- |
| A year | −1.3% | −7.8% | +29.4% |
| Sharpe ratio | +0.40 | +0.31 | +0.74 |
| Largest drawdown | 97.7% | 98.4% | 92.4% |

- **The verdict.** The verdict reads 1/N bought and held. The DSR is 0.881 over two trials, against the level 0.95. StepM doesn't reject a zero alpha. The Sharpe ratio is below the benchmark's, and the mean excess over it after costs and tax is −0.070% a period.
- **It is still worse than 1/N.** The mean excess in the market is −0.069% a day, with a standard error of 0.033%, so about 2.1 standard errors below zero. The difference between the two daily Sharpe ratios is −0.017, with a standard error of 0.007. The old unit was −0.091% a day, 3.2 standard errors below zero.
- **What this says about the old failure.** Taking out the 12-month rank made the book less bad, but not good. So the reversal of last year's booms explains some of the old unit's loss, and not all of it. A coin that did well in a calendar month a year before, more than in the rest of its year, did not do better than the average coin in that month again. The test finds no calendar effect in these coins.
- **Costs.** It turns over 2.6% of itself a day. Costs take 33% of its Sharpe ratio before costs, within Carver's limit of a third. Before costs its Sharpe ratio is about +0.60, still below 1/N's.
- **Beta.** Its beta to the benchmark is 0.93, and to BTC-USD 1.16: 1.27 in falls and 1.04 in rises. Its mean excess over BTC-USD is −0.089% a period.
- **Factors.** Against Fama and French's five factors and momentum, its loading on the market is 1.15 and on profitability (RMW) −0.73, with an R² of 9%. Stock factors explain little of a coin book.
- **Tails.** The lower tail exponent is 2.77 ± 0.20, below 4, so errors that rest on kurtosis, such as the DSR's, may not hold.
- **No split after a source.** The spec sets no `source`, so the record has no out-of-sample section.

## What it had to do without

- **More than one year of history.** The stock signal is a mean over many past years of the same month. These coins have at most ten years, so the rule reads one year only.
- **The calendar flows themselves.** The registry has no schedule of token releases, upgrades or tax sales. The spec records token-release schedules under `wanted`.
- **A wide universe.** The rule ranks 14 coins at most, and fewer than five before late 2018. The difference of two percentiles over so few coins has few values.

## Literature issues

- None opened. Heston and Sadka (2008) is #1652, and Keloharju, Linnainmaa and Nyberg (2016) is #1651. Liu, Tsyvinski and Wu is in `docs/literature/crypto-risk-factors.md`.
