# Cross-sectional three-week momentum among the coins Coinbase listed by 2019

## In brief

- **Claim:** Among the coins Coinbase listed by 2019, the top three-week gainers beat the average coin over the next week (Liu, Tsyvinski and Wu).
- **Rule:** At the start of each ISO week, hold in equal shares the four of 14 coins with the highest 21-day return, long only.
- **Result:** Sharpe +0.10 against BTC-USD's +0.99 from 2015 to 2026, with a drawdown of 100% against 84%; rejected.

## What failed in `crypto-momentum`

`crypto-momentum` took Liu, Tsyvinski and Wu's crypto momentum and could not run it. The paper ranks a cross-section of coins each week and holds the winners. With only BTC-USD and ETH-USD registered, the parent judged each coin on the sign of its own 7-day return, a time-series rule that the paper doesn't test. It was rejected: a Sharpe ratio of +0.09 on Coinbase's prices against 1/N's +0.93, with a drawdown of 98%.

Its eight revisions kept the two coins and made the time-series signal slower (90 and 180 days), smoother or volatility-targeted. None of them tested the paper's claim, which is about the cross-section. Coinbase Exchange keeps its delisted coins (#663, #935), so a cross-section with no survivor screen can now be built. This revision tests the paper's rule itself: rank the coins, and hold the top.

## The claim

Among the coins that Coinbase listed against the US dollar by the end of 2019, the coins with the highest return over the last three weeks earn more over the next week than the average coin. So a book that holds the top four each week beats 1/N of the listed coins.

## The mechanism

Liu, Tsyvinski and Wu read the momentum as investor underreaction or slow attention to news about a coin. A coin's buyers in crypto are mostly retail, and news spreads over days through social media. So a coin's rise is followed by more rise, as late buyers arrive. The ones who lose are those late buyers, and holders who sell a rising coin too early.

## The sources

- **Main source:** Yukun Liu, Aleh Tsyvinski and Xi Wu, "Common risk factors in cryptocurrency", NBER working paper w25882, May 2019; *Journal of Finance* 77(2), 2022 (`docs/literature/crypto-risk-factors.md`). Its sample is 2014 to 2018, so its sample end is 2018 and it was published in 2019. Its momentum factor, CMOM, is long the top 30% of coins by three-week return and short the bottom 30%, rebalanced weekly. Three-week momentum gave a long-short return of 4.1% a week (t = 2.74), before costs. Momentum held only among the coins above the median size: 4.2% a week, against 0.6% below it.
- The authors chose three weeks because it gave the largest spread of the four lookbacks they tried. This revision takes three weeks from the paper and tries no other.

## The exact rule

- **Universe:** each Coinbase Exchange `*-USD` product, delisted ones too, that had a daily candle with volume in the 300 days to 2019-12-31, less stablecoins and wrapped or staked coins. The screen is `scripts/fil_overnight_data.py`'s, with the end set to 2019-12-31. It found 15 coins: ALGO, BCH, BTC, DASH, EOS, ETC, ETH, LINK, LTC, OXT, REP, XLM, XRP, XTZ and ZRX. EOS and REP were later delisted, and their bars end at their last trade.
- **XRP is left out.** Coinbase suspended its trading from January 2021 to July 2023, and its candles in that time are 904 days with no volume at a frozen price. A frozen price has a return of zero, so the ranking could buy a coin that can't be bought. The grammar can't read a coin's own volume, so the universe is the other 14 coins. This was decided from the data's volume, before any return was read.
- **Signal:** each coin's return over the last 21 daily bars (three weeks).
- **Book:** at the start of each ISO week, hold the four coins with the highest signal, in equal shares, long only. Four is 30% of 14, the paper's CMOM cut. A coin is ranked only from its first bar. Until more than four coins trade (October 2018), the book holds every listed coin.
- **No short leg.** The short side of most coins can't be had on a regulated venue, and the literature page finds the long side among large coins the version most likely to survive costs.
- **Costs:** Coinbase Advanced's fees, with the harness's spread estimate for each coin.
- **Benchmark:** 1/N of the 14 coins, as listed.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above 1/N's, after costs, from late 2018 when the ranking starts to choose. The edge should hold after 2018, the source's sample end.
- **Refuted:** a Sharpe ratio at or below 1/N's, or an edge that is there only up to 2018 and gone after. The book turns over much of itself each week, so costs could also eat a gross edge. That would refute the claim after costs.
- The family now has 10 trials, so a candidate verdict needs a deflated Sharpe ratio of 0.95 over all 10.

## The result

The test: `scripts/backtest.py crypto-momentum-cross-section-3w`, on Coinbase Exchange's daily bars of the 14 coins from 2015-08-18 to 2026-12-08 (4,131 periods). Each coin enters on its first bar. Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax.

| | The strategy, net | BTC-USD bought and held | 1/N of the listed coins |
| --- | --- | --- | --- |
| A year | −23.9% | +58.4% | +22.5% |
| Sharpe ratio | +0.10 | +0.99 | +0.63 |
| Largest drawdown | 100% | 84% | 94% |

**The verdict is rejected.** The deflated Sharpe ratio is 0.036 over the family's 10 trials, against the level of 0.95. Its mean excess over the benchmark after costs and tax is −0.16% a period, and StepM doesn't reject a zero alpha. The verdict reads buy and hold, which holds BTC-USD alone, as the other coins list later.

**The thesis didn't hold.** The book lost 95% of its capital over the run, with a drawdown of 99.97%.

- **Before and after the source.** Up to the source's sample end, 2018-12-31, the Sharpe ratio was +1.35 against the benchmark's +1.41 (1,232 periods). In that time the book held every listed coin until October 2018, so it was close to 1/N. After 2018, when the ranking chose four coins of up to 14, the Sharpe ratio was −0.40 against the benchmark's +0.83 (2,899 periods). So the edge was never there in this universe, and after the source the ranking lost money.
- **Costs.** The book turns over 8.3% of itself a day, about 58% a week. Costs take 83% of its Sharpe ratio before costs, over Carver's limit of a third. But even before costs its Sharpe ratio, about +0.6, is under 1/N's +0.63. So costs make a loss of a strategy with no edge, and they don't hide an edge.
- **A likely reason, not tested here.** The paper finds momentum only among the larger coins: 4.2% a week above the median size, and 0.6% below it. This rule has no market values, so it can't keep to the large coins. Its top four often include smaller coins, and a smaller coin's three-week rise may reverse more often than it goes on. This write-up didn't test that reason.

## Its family's trials

This trial makes 10 in the family of `crypto-momentum`, so the 9 earlier members were rerun, on data to 2026-12-08. Four verdicts changed, each from candidate to rejected, on the deflated Sharpe ratio alone: `crypto-momentum-180d` (0.954 to 0.894), `crypto-momentum-180d-correction` (0.976 to 0.938), `crypto-momentum-180d-correction-capped` (0.979 to 0.944) and `bitcoin-momentum-180d-vol-target` (0.951 to 0.885). The new trial's Sharpe ratio is far below the others, so it widens the spread of the family's Sharpe ratios, and the DSR's bar rises with that spread. Each write-up has a dated note. The family now has no candidate.

## What it did without

- **Market values.** The paper weights each portfolio by market value, and finds momentum only among the coins above the median size. This rule weights equally and can't screen on size. `wanted` records the data that would let it.
- **A short leg.** The paper's factor is long-short. A regulated venue doesn't lend most of these coins, so this is the long leg only.
- **A wider cross-section.** The paper ranks 109 to 1,583 coins a year. Coinbase listed 15 by 2019, and few in 2015 to 2018, so the ranking chooses only from October 2018.
- **Quoted spreads.** The coins' spreads are the harness's estimates, not quotes.

## Literature issues opened

None. The source has its page, `docs/literature/crypto-risk-factors.md`.
