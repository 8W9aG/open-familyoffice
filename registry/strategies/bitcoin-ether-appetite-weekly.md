# Bitcoin in weeks when ether is beating it

Draw `draw-1223090131`: an explore draw for a weekly strategy in the crypto market. This thesis is committed before any test.

## In brief

- **Claim:** Bitcoin earns more for its risk in weeks after ether has beaten it over a quarter.
- **Rule:** Each week, hold bitcoin when the ether to bitcoin ratio has risen over 90 days, else bills.
- **Result:** Sharpe +0.28 against BTC-USD's +0.97 from 2016 to 2026, with a drawdown of 84% against 84%; rejected.

## The claim

Bitcoin earns more for its risk in weeks after ether has beaten it over a quarter. So a book that holds bitcoin only in those weeks, and bills in the others, has a higher Sharpe ratio and a smaller drawdown than bitcoin held always.

No unit in the registry reads the ether to bitcoin ratio as a gauge of the whole market. `eth-btc-rotation-monthly`, `eth-btc-momentum-hourly` and `eth-btc-ratio-hourly` read it to choose between the two coins, and they are always in one of them.

## The mechanism

Ether is the more speculative of the two large coins. Buyers who enter crypto with a wish for risk move from bitcoin to ether and then to smaller coins. When they lose that wish, they sell in the reverse order. So the ratio of ether to bitcoin shows whether the marginal buyer is adding risk or shedding it, apart from the level of the market itself.

The ratio can lead bitcoin only if some holders don't watch it. Many hold bitcoin alone, as a store of value or a hedge, and don't follow the rest of crypto. News about the demand for crypto risk then reaches ether first and bitcoin later. This is the slow spread of news between segments that Menzly and Ozbas (2010) describe in stocks.

The ones who lose to it are the bitcoin-only holders who buy or keep the coin while money is already leaving the riskier part of the same market.

## The sources

- **Main source:** Lior Menzly and Oguzhan Ozbas, "Market Segmentation and Cross-predictability of Returns", *Journal of Finance* 65(4), 2010 (`docs/literature/market-segmentation-cross-predictability.md`). Stocks in related industries predict each other's returns, more so where fewer informed investors are present. It was published in 2010. Our page read a 2006 draft, whose sample ends in December 2002, and not the published article. So the spec gives only the publication year. The paper holds no coin and tests no gate: the step to ether and bitcoin is this thesis's own.
- **Support in this registry:** `crypto-junk-rally` holds bitcoin and ether after junk stocks beat quality stocks. It is a candidate, with a Sharpe ratio of +0.76 against BTC-USD's +0.99. So risk appetite read from stocks cut the drawdown, and did not beat bitcoin's Sharpe ratio. This unit reads the appetite inside crypto.
- **The case against:** Baker and Wurgler (2006, `docs/literature/baker-wurgler-investor-sentiment.md`) find that speculative stocks earn less after high sentiment. If ether's lead is a late sign of a mania, bitcoin should do worse after it, not better.
- No web search was made: this is an unattended run (#1528).

## What the dependency graph says

`registry/graphs/suggested-edges.json`, the build as of 2020-01-01, has no edge that touches a coin. There is no ticker report on `BTC-USD` or `ETH-USD`. The thesis uses no edge, and sets no `edges`.

## Hindsight

The rule was written with a general knowledge of crypto's history. Ether beat bitcoin in 2017 and in 2020 to 2021, which were strong years, and lagged it for most of 2022 to 2025, which holds both a crash and a long rally. So the first part of the sample favours the thesis by memory, and the second part doesn't. The spans before and after the end of 2021 are reported apart for that reason.

## The exact rule

- **Held:** `BTC-USD` on Coinbase Exchange. **Read only:** `ETH-USD` on the same venue.
- **Gate:** at the start of each week, hold bitcoin when the ratio of ether's close to bitcoin's has risen over the last 90 daily bars. Otherwise hold three-month bills.
- **Parameters:** `quarter: 90`, `zero: 0`. The window is a quarter, long enough that the gate doesn't flip each week at Coinbase's fees. No other value is tried.
- **Benchmark:** `BTC-USD`, bought and held.
- **Costs:** Coinbase Advanced's fees, with the harness's spread.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio after costs above bitcoin's, a clearly smaller drawdown, and a higher mean return a day for bitcoin in open weeks than in shut ones.
- **Refuted:** a Sharpe ratio at or below bitcoin's after costs, or a mean return of bitcoin in shut weeks at or above its mean in open weeks. A smaller drawdown alone only shows that the book holds less.
- **Also asked:** whether bitcoin's own 90-day return explains the gate. If the open weeks are only the weeks when bitcoin itself rose, the ratio adds nothing to a trend rule.

## The result

The test: `scripts/backtest.py bitcoin-ether-appetite-weekly`, one trial, on Coinbase Exchange's daily bars from 2016-08-23 to 2026-12-22 (3,774 periods). Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax.

| | The strategy, net | Bitcoin, bought and held |
| --- | --- | --- |
| A year | +3.6% | +53.0% |
| Sharpe ratio | +0.29 | +0.98 |
| Volatility | 47% | 67% |
| Largest drawdown | 83.4% | 83.8% |

**The verdict is rejected.** The deflated Sharpe ratio is 0.821 over 1 trial, against the level of 0.95. StepM does not reject a zero alpha. The monthly Sharpe ratio is 0.188 below the benchmark's, and the drawdown is over the cap of 50%.

**The thesis is refuted by both of its own tests.** The Sharpe ratio is far below bitcoin's. Bitcoin also earned more in the shut weeks than in the open ones:

| Bitcoin's mean return a day | Gate open | Gate shut | t of the gap |
| --- | --- | --- | --- |
| All periods | +0.135% (standard error 0.095%) | +0.211% (0.071%) | −0.64 |
| To the end of 2021 | +0.185% (0.133%) | +0.449% (0.132%) | −1.41 |
| From 2022 | +0.042% (0.114%) | +0.037% (0.076%) | +0.04 |

The gap has the wrong sign and is not significant. So the ratio tells us nothing about bitcoin's next week here, in either direction. It is not evidence for the reverse rule.

- **Ether follows bitcoin's rallies.** The gate was shut from August 2017 to January 2018, when bitcoin rose 270%. It was shut from November 2020 to January 2021, when bitcoin rose 166%. In both, bitcoin rose first and ether caught up later. So in these rallies the order was the reverse of the thesis.
- **The first half was expected to flatter the rule, and it did not.** Under *Hindsight*, the thesis says that memory favours it before 2022. The gap was at its worst there. A strong year for ether was not the same as strong weeks for bitcoin after ether's rise.
- **The drawdown did not fall.** It runs from 2017-08-16 to 2020-03-12. The gate opened on 2018-01-09, near the peak, and bitcoin fell 55% before it shut. It was open again for the crash of March 2020.
- **Bitcoin's own trend doesn't explain the gate.** Bitcoin was up over its last 90 days in 61% of the open days and 57% of the shut ones, so the ratio is nearly separate from the trend. When bitcoin was up, its mean was +0.165% a day with the gate open and +0.377% with it shut. The best state was bitcoin rising with ether behind.
- **Costs are not the main cause.** The book was in the market 42% of the time, in 28 spells, and costs take 34% of the Sharpe ratio before costs. Without any cost or tax, the Sharpe ratio would be about +0.48, still half of bitcoin's.
- **Against chance.** The rule ranks at the 11th percentile of random books with the same exposure (p = 0.893).
- **After the source.** Every period is after 2010, so there is no earlier span to compare. The mean excess over bitcoin is −0.139% a period.

Baker and Wurgler's case, that a taste for speculative assets comes before low returns, has the sign of the gap before 2022. The test is too weak to support it.

## What the unit had to do without

- **Many turns of the ratio.** A 90-day window over ten years gives 28 spells, and a few of them carry most of the result.
- **A wider measure of appetite.** The ratio of two coins also moves on ether's own news, such as its change to proof of stake in September 2022. The share of all coins' market value outside bitcoin would be a broader gauge. It is recorded under `wanted`.

## Literature

The thesis cites Menzly and Ozbas (2010) and Baker and Wurgler (2006). Both have a page in `docs/literature/`, so no literature issue is opened. This run was unattended and made no web search (#1528).

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 15 of 3,774 days change by more than 0.02 points, and the largest change is 0.04 points. The Sharpe ratio goes from +0.280 to +0.282, the return a year stays 3.4%, and the largest drawdown stays 83.6%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
