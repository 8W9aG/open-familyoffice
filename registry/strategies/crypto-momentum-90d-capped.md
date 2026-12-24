# Crypto 90-day time-series momentum on BTC and ETH, half the book a coin

Draw `draw-1204031326`: a revise draw for `crypto-momentum-90d` (weekly, crypto). It is a new trial in the family of `crypto-momentum`, with `crypto-momentum-90d`, `crypto-momentum-180d` and `bitcoin-momentum-180d`, which stay published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Capping each coin at half the book cuts the trades of `crypto-momentum-90d`, so its Sharpe ratio after costs rises.
- **Rule:** At the start of each ISO week, hold each of BTC-USD and ETH-USD at 50% while its 90-day return is above zero, else bills.
- **Result:** Sharpe +1.01 against 1/N's +1.00 from 2015 to 2026 on Coinbase's prices, with a drawdown of 67% against 89%; rejected.

## What failed in `crypto-momentum-90d`

It holds BTC-USD and ETH-USD each week where the coin's 90-day return is above zero, in equal shares, and bills otherwise. On Coinbase's prices it is rejected: Sharpe +0.72 against 1/N's, a DSR of 0.80 over its family's trials, and the `trading speed` check failed. Its write-up found that costs took 67% of its Sharpe ratio before costs.

A part of that cost comes from the sizing, not the signal. With `weights: equal`, the book is always fully in the coins that qualify. When one coin's 90-day return turns negative, the rule sells that coin's 50% and also buys 50% more of the other coin, which didn't change its signal. When the coin qualifies again, the rule undoes both trades. So each flip of one coin trades the whole book, not half of it, and for some weeks the book holds 100% of one coin, the most volatile state.

`crypto-momentum-180d` cut the flips with a longer lookback. This trial keeps the 90-day lookback and cuts the trade on each flip.

## The claim

Give each coin a fixed slot of half the book. A coin with a positive 90-day return fills its slot, and a coin with a negative one leaves its slot in bills. Then each flip trades half the book, not all of it, and the book never holds more than 50% in one coin. So the costs fall, and the Sharpe ratio after costs rises above `crypto-momentum-90d`'s.

## The mechanism

The signal is the same as in `crypto-momentum-90d`: crypto returns continue over weeks to months, through attention, slow adoption and leverage cycles (Liu and Tsyvinski 2021). The change is in sizing. A fixed slot per asset is the usual form of time-series momentum (Moskowitz, Ooi and Pedersen 2012 size each asset on its own signal, not on the others'). A coin's position then depends only on its own trend, so a flip of ETH doesn't move the BTC position. Who loses: as before, the holders through long crypto bear markets. The capped rule also gives up some return in weeks when only one coin trends up, since half the book then sits in bills.

## The sources

- Liu and Tsyvinski (2021), *Risks and returns of cryptocurrency*, *The Review of Financial Studies* 34(6), 2689–2727, as `crypto-momentum-90d` cites it. #1158 holds its review. Its sample end is not stated in the parts read, so the spec gives only the year it was published.
- Moskowitz, Ooi and Pedersen (2012), *Time series momentum*, *Journal of Financial Economics* 104(2), 228–250, reviewed in `docs/literature/time-series-momentum.md`, for sizing each asset on its own signal.
- Carver (2015), *Systematic Trading*, reviewed in `docs/literature/systematic-trading-carver.md`, for the limit that costs take less than a third of the Sharpe ratio.
- `crypto-momentum-90d`'s run and write-up.

## The exact rule

`crypto-momentum-90d`'s rule with one field added to `sizing`: `cap: 0.5`.

- Tickers: BTC-USD and ETH-USD, from Coinbase Exchange.
- Horizon: weekly, at the start of each ISO week.
- Parameters: `lookback: 90`, `zero: 0`.
- Condition: `return(price, lookback) > zero`.
- Sizing: `weights: equal`, `side: long`, `cap: 0.5`. Both coins qualify: 50% each. One coin qualifies: 50% in it and 50% in bills. None: 100% bills.
- Benchmark: 1/N of BTC-USD and ETH-USD, bought and held.
- `family: crypto-momentum`.

## The result expected, and what refutes it

Expected: turnover under `crypto-momentum-90d`'s 2.5% a period, lower costs, lower volatility, a shallower drawdown, and a Sharpe ratio after costs above `crypto-momentum-90d`'s +0.72.

Refuted if the Sharpe ratio after costs is not above +0.72, or if turnover doesn't fall. The DSR now counts five trials in the family, so a pass of the DSR is a high bar. Beating 1/N on return is not expected: the rule holds bills about a third of the time while two survivor coins compounded.

## The result

The test: `scripts/backtest.py crypto-momentum-90d-capped`, on Coinbase Exchange's daily BTC-USD and ETH-USD bars from 2015-10-20 to 2026-12-03 (4,063 periods). Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax.

**Verdict label: candidate.** The look-ahead oracle, the deflated Sharpe ratio (DSR 0.958 against 0.95, over the family's 5 trials), position, tax, survivorship and regulated venues passed. StepM failed: it doesn't reject zero alpha at a family-wise error of 10%. Excess after costs and tax failed: −0.000483 a period against 1/N.

| Metric | This rule (`cap: 0.5`) | `crypto-momentum-90d` | `crypto-momentum-180d` | The harness's benchmark | 1/N, held |
| --- | --- | --- | --- | --- | --- |
| A year | +52.7% | +31.8% | +63.1% | +60.8% | +58.8% |
| Volatility | 54.2% | 61.7% | 62.8% | 66.8% | — |
| Sharpe ratio | +1.01 | +0.72 | +1.06 | +1.01 | +1.00 |
| Max drawdown | −66.9% | −86.9% | −86.0% | −83.8% | −88.7% |
| Turnover a period | 1.61% | 2.51% | 1.66% | — | — |
| Mean gross exposure | 55.4% | 66.0% | 72.6% | 100% | 100% |

The 90-day rule's own numbers are from its rerun in this PR, on the same data.

**Did the thesis hold? Yes on its own test, with one part refuted.** The cap cut turnover by 36%, from 2.51% to 1.61% a period, and lifted the Sharpe ratio after costs from +0.72 to +1.01. It also cut the drawdown from 87% to 67%, the shallowest in the family, since the book never holds more than half in one coin. So the sizing, not only the lookback, was a cause of `crypto-momentum-90d`'s failure. But the costs still take 92% of the Sharpe ratio before costs, by the `trading speed` warning, against 90% for the 90-day rule. So the cap did not bring the costs under Carver's third. It cut the trades and the risk in about the same proportion as the return before costs.

**After the source.** The edge did not hold after Liu and Tsyvinski's publication. From 2022 to 2026 (1,798 periods), the Sharpe ratio was +0.01 against 1/N's +0.31, and before it +1.56 against +1.47. `crypto-momentum-90d` did worse after (−0.39), and `crypto-momentum-180d` did better (+0.36). So the gain over 1/N rests on the years before 2022.

It doesn't beat 1/N on return: it holds about 55% of the book on average in two survivor coins that compounded at nearly 60% a year. Its Sharpe ratio equals the harness's benchmark's and 1/N's, with a smaller drawdown.

## Its family's trials (2026-12-04, #1256)

This trial makes the family of `crypto-momentum` five trials. The rerun of the four earlier members counts 5 trials, not 4. No verdict changes: `crypto-momentum-180d` stays a candidate (DSR 0.965 to 0.960), and `crypto-momentum`, `crypto-momentum-90d` and `bitcoin-momentum-180d` stay rejected (`bitcoin-momentum-180d`'s DSR went from 0.946 to 0.938).

**2026-12-09 (draw-1209110201):** `crypto-momentum-180d-correction-capped` makes 9 trials in the family. Over 9 trials the deflated Sharpe ratio falls from 0.952 to 0.9496, under the level of 0.95, so the verdict changed from candidate to rejected. The Sharpe ratio stays +1.01.

## What it did without

- **A cross-section of coins with dead coins in it (#663).** The rule holds two survivor coins, so holding them is a hard benchmark to beat on return.
- **A cost model for a crypto exchange.** The harness's spread estimate from daily high-low ranges is wide on volatile crypto bars, so the costs may be overstated.
- **A buffer on the signal.** A coin near a 90-day return of zero can flip each week. A band around zero, or a sizing that scales with the signal (#1429), could cut the trades more than the cap did.

## Literature issues opened

None. #1158 holds the review of Liu and Tsyvinski (2021). Moskowitz, Ooi and Pedersen (2012) and Carver (2015) are reviewed in `docs/literature/`.
