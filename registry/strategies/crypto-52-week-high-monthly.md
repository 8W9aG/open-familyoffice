# The four of the 14 coins Coinbase listed by 2019 nearest their 52-week high, monthly

Draw `draw-1211134251`: an explore draw for a monthly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** Among the coins Coinbase listed by 2019, the coins nearest their 52-week high earn more next month than the average coin (George and Hwang).
- **Rule:** At the start of each month, hold in equal shares the four of 14 coins whose close is nearest their 365-day high, long only.
- **Result:** Sharpe +0.68 against buy and hold's +0.73 from 2016 to 2026, with a drawdown of 89% against 92%; candidate.

## The claim

A coin whose price is near its 52-week high keeps beating a coin whose price is far below its own 52-week high. So, at the start of each month, hold the four coins of the 14 that are nearest their 52-week high, in equal shares and long only. This book earns more than 1/N of the listed coins.

## The mechanism

The 52-week high is an anchor. Traders who see a price near its high doubt that it can go higher, so they sell good news too early and the price under-reacts. A price far below its high under-reacts to bad news in the same way. When the news is fully priced in, the coin near its high rises further and the coin far from its high falls further (George and Hwang, 2004). Crypto has many retail traders, who are likely to use a round, visible anchor, so the effect could be stronger here than in stocks. The traders who lose to the rule sell a rise early at the anchor, and buy a coin that fell far below its old high in the hope that it returns there.

The nearness ratio also differs from plain momentum. A coin that fell 80% and then doubled has a high past return, but it is still far from its high. So the rule tests something that the registry's crypto momentum rules (`crypto-momentum-cross-section-3w`, `crypto-beat-bitcoin-quarterly`) do not.

## The sources

- George, T. J. and Hwang, C.-Y. (2004). The 52-week high and momentum investing. *Journal of Finance*, 59(5), 2145–2176. doi:10.1111/j.1540-6261.2004.00695.x. The main source, read from the authors' copy. Its tables report "average monthly portfolio returns from July 1963 through December 2001", so the sample end is **2001-12-31**. The issue is October 2004, and the paper gives no day, so the spec gives the year **2004**. Its strategy ranks stocks each month on the ratio of the current price to the highest price of the past 12 months, holds the top 30% long and the bottom 30% short in equal weights, and holds each portfolio for 6 months. The source is on US stocks, so all of the crypto sample is after it: the whole test is out of sample for the anchor idea.
- Liu, Tsyvinski and Wu (2022), *Common Risk Factors in Cryptocurrency* (`docs/literature/crypto-risk-factors.md`): crypto has a momentum factor at horizons of one to four weeks. It does not test the 52-week high.
- `commodity-etf-52-week-high`, the same anchor on five commodity ETFs, was rejected. That is one market with five assets, so it says little about crypto.

## What the dependency graph says

The graph (`registry/graphs/all.json`, built 2026-12-08) has members for Yahoo's BTC-USD and ETH-USD only, and no other coin of the 14. No ticker research report covers a coin. The rule ranks the coins against each other on their own prices, so it uses no edge of the graph.

## The exact rule

- Tickers: the 14 coins of `crypto-low-volatility-monthly`: each Coinbase Exchange coin quoted in US dollars that traded in the 300 days to 2019-12-31, delisted ones too, less stablecoins and XRP. They are BTC, ETH, LTC, BCH, ETC, ZRX, XLM, EOS, REP, LINK, XTZ, ALGO, DASH and OXT.
- Horizon: monthly.
- Score: the nearness ratio, the close over the highest close of the last `lookback: 365` daily bars. Coinbase trades every day, so 365 bars are 52 weeks. In the grammar: `ratio(price, max(price, lookback))`.
- Sizing: `side: long`, `top: 4`, equal weights. Four of 14 is about the source's top 30%. The rule is long only, because a coin can't be sold short on Coinbase's spot market. Until a coin has 365 bars it isn't ranked. Until more than four coins can be ranked, it holds every coin that can.
- Holding: one month, not the source's six, because the draw is monthly.
- Benchmark: the default, 1/N of the listed coins.

## The result expected, and what refutes it

Expected: a Sharpe ratio above 1/N's, with a smaller drawdown, because a coin far below its high, such as a coin in a long fall to delisting, is never held. A candidate verdict is possible but not likely, with 14 coins and about eight years of ranked months.

Refuted: a mean return at or below 1/N's over the whole sample.

## The test

`uv run python scripts/backtest.py crypto-52-week-high-monthly`, one trial, from 2016-08-02 to 2026-12-10 (3,783 daily periods), after costs and before UK tax. The benchmark is the default buy and hold of the listed coins in equal shares, which shares the book again when a coin lists.

| | Strategy | Buy and hold | 1/N, rebalanced |
| --- | --- | --- | --- |
| Return a year | +26.6% | +29.9% | +17.7% |
| Sharpe ratio | +0.67 | +0.70 | +0.59 |
| Maximum drawdown | −88.8% | −92.4% | −93.6% |

The verdict is **candidate**. The deflated Sharpe ratio is 0.984, over 1 trial, above the level of 0.95. The check of excess after costs and tax fails: the mean excess over buy and hold is −0.0099% a day. StepM does not reject a zero alpha. The book is not a shared-pool candidate: against random books of the same exposure, its null p-value is 0.996. Its beta to buy and hold is 0.91. Costs take 13% of its Sharpe ratio before costs.

## Did the thesis hold

No. The claim was that the book beats 1/N of the listed coins, and it doesn't beat the verdict's benchmark, buy and hold: its mean return is lower, and its Sharpe ratio is 0.03 lower. It beats 1/N rebalanced each month, but buy and hold lets the coins that rose keep their larger share, and that is a form of momentum too. The drawdown is 4 points smaller than buy and hold's, as expected, but a drawdown of 89% is not protection.

The source's sample ends in December 2001, before any coin traded, so the whole test is after the source. The `after the source` check gives a Sharpe ratio of +0.70 against the benchmark's +0.73, with a mean excess below 0. The anchor that George and Hwang found in US stocks does not show here, at a one-month holding and long only.

## What it did without

- **No short side.** The source holds the bottom 30% short. Coinbase's spot market can't short a coin, so this book holds only the top four, and keeps the market's whole beta.
- **A one-month holding,** where the source holds six months. The draw is monthly.
- **Fourteen coins,** where the source ranks every US stock. The top four of 14 is about the source's top 30%, but the ranks of 14 coins are noisy.
- **No market values.** The source weights equally, as this rule does, so this matters less here than for a size test. But a coin near its high is often a large coin, and a test within size groups needs each coin's market value.

## Wanted

`crypto-market-values` from CoinGecko (in the YAML): each coin's daily market value, to test the anchor within size groups.

## Literature

George and Hwang (2004) has no page in `docs/literature/`. #2698 asks for its review.

## Note, 2026-12-30: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held up to 124% of its capital. Now the purchase waits for the sale (#4243). The reruns of #4271 missed this record, and #4883 found it. The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from +0.673 to +0.677, and the largest drawdown goes from 89.0% to 88.8%. The verdict stays *candidate*. The text above keeps the figures of the earlier run.
