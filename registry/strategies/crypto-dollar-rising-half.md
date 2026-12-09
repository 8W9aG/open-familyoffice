# BTC and ETH at half size in quarters after the dollar rises

## The claim

At the start of each quarter, hold `BTC-USD` and `ETH-USD` in equal shares at full size when the Federal Reserve's nominal broad dollar index (`fred` `DTWEXBGS`) fell over its last 63 daily values, as known then. When the dollar rose, hold each coin at half size and put the other half in three-month Treasury bills. Never go fully to bills. The claim is that this beats `1/N` buy-and-hold of the two coins after costs and tax, also on the arithmetic mean excess that both earlier members of the family failed.

## What failed in `crypto-dollar-falling-or-trend`

`crypto-dollar-falling-or-trend` added a second way in to the dollar gate of `crypto-dollar-falling`: hold a coin also when its own 90-day return is above zero. Its exposure rose from the parent's 48% to 82%, but the net Sharpe ratio fell from +1.38 to +0.93, below `1/N`'s +0.95, and the mean excess over `1/N` after costs and tax fell to −0.000143 a period. The quarters that the trend gate added were mostly the quarters just after a peak, such as 2018-Q1 (−49%), 2018-Q3 (−50%) and 2019-Q3 (−30%). A 90-day return read at the start of a quarter is highest just after a rally, so the trend gate chose the wrong quarters.

The parent's own failure was the other side. It held bills in about half of the quarters, so it missed strong quarters in which the dollar rose, such as 2015-Q4, 2023-Q4 and 2026-Q3, and its mean excess over `1/N` was below zero.

This revision drops the trend gate, so no coin signal chooses the quarters. It keeps only the dollar gate, and makes the gate shrink the book in place of closing it. In a quarter after the dollar rose, it holds half of each coin. So it keeps half of a rally that the parent missed, and takes half of a loss such as 2018's in place of all of it, as `crypto-dollar-falling-or-trend` did.

## The mechanism

- **The dollar.** A strong dollar tightens global bank leverage and risk-taking (Avdjiev, Du, Koch and Shin, 2019). Leveraged, risk-seeking buyers hold most crypto, so they sell it when dollar funding tightens. That makes a quarter after the dollar rose worse on average, not always bad.
- **Half, not none.** The dollar signal is noisy at one quarter, and crypto's mean is high. A signal that changes the mean but not the sign earns most when it changes the size of the position, not its existence. The losers are the holders who stay at full size through quarters of tight dollar funding.

## The sources

- Avdjiev, S., Du, W., Koch, C. and Shin, H. S. (2019). The dollar, bank leverage, and deviations from covered interest parity. *American Economic Review: Insights* 1(2), 193–208. The dollar mechanism. It tests no crypto rule, so the spec gets no `source` and the backtest no split by its date.
- The family's two earlier members, `crypto-dollar-falling` and `crypto-dollar-falling-or-trend`, and their write-ups.
- The parameters are fixed before the test, with no sweep: 63 business days of the dollar index, as in both earlier members, and a half size, the midpoint between the parent's bills and full size.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Coinbase Exchange.
- Dataset: `fred` / `DTWEXBGS`, read at each bar as its last value visible then.
- Horizon: `quarterly`.
- Family: `crypto-dollar-falling`.
- Parameters: `window: 63`, `zero: 0`, `one: 1`, `two: 2`.
- Score: `price`. No `when`: both coins are always held.
- Sizing: `weights: equal`, `side: long`.
- Scale: `difference($one, ratio(return(series(fred.DTWEXBGS), window) > $zero, $two))`. It is 1 when the dollar did not rise over the window, and 0.5 when it rose. The rest of each coin's share is in bills.
- Benchmark: the default, `1/N` buy-and-hold of the two coins.

## The result expected, and what refutes it

Expected: mean gross exposure near 75%, between the parent's 48% and `crypto-dollar-falling-or-trend`'s 82%. A net Sharpe ratio above `1/N`'s and above `crypto-dollar-falling-or-trend`'s +0.93, but below the parent's +1.38. A maximum drawdown smaller than `1/N`'s −88.7%. A mean excess over `1/N` after costs and tax above both earlier members' and above zero.

Refuted if the mean excess over `1/N` after costs and tax is at or below zero, or if the net Sharpe ratio is at or below `1/N`'s. If the mean excess is below the parent's −0.000115, then a half size kept less of the mean than the parent's bills, and the dollar signal does not separate the quarters well enough to pay for a half position.
