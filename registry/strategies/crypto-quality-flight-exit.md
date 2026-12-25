# BTC and ETH except in a flight to quality

Draw `draw-1210122514`: a revise draw (`strategies`, `crypto`, `monthly`) of `crypto-junk-rally`. This thesis is committed before any test. It is a new trial in the family `crypto-junk-rally`, and that unit's result stays published.

## In brief

- **Claim:** Crypto loses in an unusual flight to quality, so holding it in every other month beats holding it always.
- **Rule:** Each month, hold BTC-USD and ETH-USD unless AQR's three-month US QMJ sum is over one standard deviation above its five-year mean, else bills.
- **Result:** Sharpe +0.97 against 1/N's +0.95 from 2015 to 2026, with a drawdown of 88% against 89%; candidate.

## The claim

Hold `BTC-USD` and `ETH-USD` in equal shares in every month except in a flight to quality, and hold three-month Treasury bills in a flight to quality. A month is in a flight to quality when the sum of the last three monthly returns of AQR's US Quality Minus Junk factor (`aqr-data-library` `qmj.USA`), as known then, is more than one standard deviation above its mean over the 60 three-month sums before it. The claim is that this rule beats `1/N` buy-and-hold of the two coins after costs and tax on the Sharpe ratio, with a smaller maximum drawdown.

## What failed in `crypto-junk-rally`

`crypto-junk-rally` held the coins only when the three-month QMJ sum was below zero. Its Sharpe ratio was +0.76 against +0.98 for `1/N`, so its thesis did not hold. The sign of its gate was right: the coins earned +9.3% a month when the gate was open and +5.6% a month when it was shut. But the gate was shut in 57% of months, so the rule missed most of 2016 and 2019, when QMJ was only a little above zero and the coins rose. Its gain came from 2018 and 2022, two bear markets in which quality beat junk by a large amount.

This revision makes one change to address that. The coins are the default, and the rule leaves them only when quality beats junk by an unusual amount, not by any amount. A sum a little above zero, as in most months of 2016 and 2019, no longer shuts the gate.

This revision is chosen after `crypto-junk-rally`'s result was seen, and that result is what suggests it. So it carries hindsight. That is why it is a trial in the same family, and the deflated Sharpe ratio counts both trials.

## The mechanism

Asness, Frazzini and Pedersen find that QMJ has a negative market beta and earns its highest returns in a crisis, when investors sell junk and buy quality. Crypto has no earnings, high volatility and a retail holder base, so it is a junk asset in the widest sense. In an unusual flight to quality, the same investors who sell junk stocks sell crypto too. In other months, QMJ's sign is mostly noise to crypto, and crypto's own drift dominates.

The losers are buyers who hold crypto into a flight to quality. The rule gains when it holds bills in those months and crypto falls.

## The sources

- Asness, C. S., Frazzini, A. and Pedersen, L. H. (2019). Quality minus junk. *Review of Accounting Studies* 24(1), 34–112 (`docs/literature/quality-minus-junk.md`). Its sample ends in December 2016, and it was published online on 5 November 2018. It tests no crypto rule, so the spec gets no `source`, and the backtest is not split at its date.
- Liu, Tsyvinski and Wu (2022), "Common risk factors in cryptocurrency" (`docs/literature/crypto-risk-factors.md`), for crypto as its own asset class, with returns that the stock factors do not explain. That is the case against this thesis.
- `crypto-junk-rally`'s write-up, for the failure that this revision addresses.

## What the dependency graph says

The graph of 2026-12-08 (`registry/graphs/all.json`) has `BTC-USD` and `ETH-USD` as members, but not the QMJ series. So no edge in the graph links QMJ to either coin, and this thesis uses no edge. No ticker report exists for `BTC-USD` or `ETH-USD` in `docs/tickers/`.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`.
- Dataset: `aqr-data-library` / `qmj.USA`, read at each bar as its last values visible then, through the dataset's back-fill delay. The window and the history count QMJ's own monthly values.
- Horizon: `monthly`.
- Parameters: `window: 3` (as in `crypto-junk-rally`), `history: 60` (five years of monthly values), `flight: 1` (one standard deviation).
- When: `zscore(sum(qmj.USA, window), history) <= flight`.
- Score: `price`, so every coin with a price is held when the gate is open.
- Sizing: `weights: equal`, `side: long`. Bills when the gate is closed.
- Benchmark: `1/N` buy-and-hold of the two coins (the default).
- The three parameters are fixed before the test, with no sweep.

## The result expected, and what refutes it

- **Expected:** the gate is open in about 80% to 90% of months. A Sharpe ratio above `1/N` buy-and-hold of the two coins, and a smaller maximum drawdown, because the gate shuts in the sharpest flights to quality, such as 2022.
- **Refuted:** a Sharpe ratio at or below `1/N` after costs and tax, or a verdict of `rejected`. If the gate shuts only in one episode, that is one episode, not a rule, and the write-up reports it.

## The test

`uv run python scripts/backtest.py crypto-quality-flight-exit`, the second trial in the family `crypto-junk-rally`, on Coinbase Exchange's daily bars from 2015-08-02 to 2026-12-09 (4,148 periods), after the harness's estimated costs and before UK tax. The run pulled `qmj.USA` again from AQR. Then `--family` reran `crypto-junk-rally`, so its record counts two trials. Its verdict stays `candidate`, and its numbers do not change.

## The result

| | Strategy, net | BTC-USD bought and held | 1/N of BTC and ETH |
| --- | --- | --- | --- |
| Return a year | +56.0% | +57.8% | +55.7% |
| Sharpe ratio | +0.97 | +0.99 | +0.95 |
| Maximum drawdown | −87.6% | −83.8% | −88.7% |

The verdict is **candidate**. The deflated Sharpe ratio is 0.999 over two trials, above the level of 0.95. StepM does not reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.013% a period, so the excess check fails. The mean gross exposure is 84%. The harness's estimated costs take 6% of the Sharpe ratio before costs. The beta to the benchmark is 0.83.

**The thesis held only by the letter.** It expected a Sharpe ratio above `1/N` and a smaller drawdown, and it got both: +0.97 against +0.95, and −87.6% against −88.7%. But both margins are small, the mean excess after costs and tax is below zero, and the strategy does not beat `BTC-USD` held alone. So the change fixed what failed in `crypto-junk-rally`, the months missed in the bull years, but the gate that remains adds nothing that the data can find.

The gate held bills in 12 of 137 months: January, February, March, June and July 2016, April 2019, September 2021, April, May and October 2022, April 2023 and February 2024. On month-end closes from Coinbase, the equal mix of the two coins earned a mean of +2.8% in those 12 months and +7.7% in the other 124. The difference has a t-statistic of about −0.8, so the shut months are not reliably worse than the rest. The gate was right in April and May 2022 (−17% and −22%) and wrong in April 2019 (+21%) and February 2024 (+45%). It held the coins in every month of 2018, when they fell by about 76%. So the 2018 bear market, which `crypto-junk-rally` sat out, was not an unusual flight to quality by this measure. Its QMJ sums were positive, but not one standard deviation above their mean.

The spec has no `source`, so there is no `after the source` check. Asness, Frazzini and Pedersen's sample ends in December 2016, so nearly all of this test is after it.

## What it had to do without

- Two coins, both survivors.
- QMJ as AQR publishes it today. AQR rebuilds the whole history at each update, so each month before the pull has its revised value, not the value that was known then. A gate that shuts in only 12 months is sensitive to these revisions.
- A signal that is about three months old when the rule reads it.
- Only 12 shut months, so the test cannot measure the gate's effect with any precision.

## Datasets that would make it better

Earlier releases of AQR's QMJ file (`aqr-qmj-vintages`, under `wanted`), at medium impact, as for `crypto-junk-rally`.

## Literature issues opened

None. Both sources have pages: `docs/literature/quality-minus-junk.md` and `docs/literature/crypto-risk-factors.md`.
