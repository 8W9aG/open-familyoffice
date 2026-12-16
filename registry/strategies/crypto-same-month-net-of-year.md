# The four of the 14 coins Coinbase listed by 2019 whose same calendar month last year ranked highest against their last 12 months, monthly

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
