# BTC and ETH in quarters after a low bitcoin futures carry

Draw `draw-1209071833`: an explore draw (`strategies`, `crypto`, `quarterly`). This thesis is committed before any test.

## In brief

- **Claim:** Crypto earns more in a quarter after a low bitcoin futures carry, so holding it only then beats holding it always.
- **Rule:** At the start of each quarter, hold BTC-USD and ETH-USD when BITO fell behind BTC-USD by less than 3% over 63 days, else bills.
- **Result:** Sharpe -0.15 against 1/N of the two coins' -0.01 from 2022 to 2026, with a drawdown of 69% against 70%; rejected.

## The claim

At the start of each quarter, hold `BTC-USD` and `ETH-USD` in equal shares when bitcoin's futures carry over the last 63 days was low, and three-month Treasury bills otherwise. The carry is read from `BITO`, the ProShares Bitcoin Strategy ETF, which holds CME bitcoin futures and rolls them each month. When the futures trade above spot (contango), each roll sells the cheap expiring contract and buys the dear next one, so `BITO` falls behind spot bitcoin by about the carry. So `BITO`'s 63-day return less `BTC-USD`'s, measured as `return(ratio(BITO, BTC-USD), 63)`, is minus the carry earned over the quarter, plus the fund's fee and noise from the different closing times.

The claim is that crypto earns more in the quarter after a low carry than after a high carry, by enough to beat `1/N` buy-and-hold of the two coins after costs and tax.

No unit in the registry reads the crypto futures basis. `BITO` is in the registry only as a held fund (`bito-vol-managed`, `crypto-turn-of-month-bito`), never as a signal.

## The mechanism

The carry is the price that leveraged long buyers pay to hold crypto through futures. Schmeling, Schrimpf and Todorov (2023) find that it is large, above 10% a year on average and up to 60% a year, and that a high carry predicts future price crashes, as the crash-insurance price rises with it. A high carry means that the long side is crowded and levered. A fall in price then forces margin calls and liquidations, which deepen the fall.

The losers are the levered longs who hold through a high-carry quarter and are liquidated in a crash. The gain to the rule comes from the bills that it holds in those quarters.

## The sources

- Schmeling, M., Schrimpf, A. and Todorov, K. (2023). Crypto carry. BIS Working Paper 1087, published 4 April 2023. Its result is about crash risk, which this rule turns into a timing gate of its own: the paper tests no such gate. The landing page doesn't state the sample end, and the PDF's text could not be read, so the spec gives only `published: 2023-04-04`.

## The rule

- Tickers held: `BTC-USD` and `ETH-USD`, from `coinbase-exchange`. Read only: `BITO`, from `yahoo-finance`.
- At the start of each quarter, hold both coins in equal shares when `return(ratio(ticker(BITO), ticker(BTC-USD)), 63) > -0.03`, and bills otherwise. One gate decides both coins: there is no registered ether futures fund.
- The threshold of -0.03 is fixed before the test. It is the paper's average carry, 10% a year or 2.5% a quarter, plus `BITO`'s fee of 0.95% a year, about 0.25% a quarter. So the rule holds crypto when the carry was below its average.
- The 63-day window is one quarter of trading days. There is no sweep.
- `BITO` starts on 19 October 2021, so the first decision is at the start of 2022. The sample is short, about 19 quarters.

## The result expected, and what would refute it

Expected: in the quarters after a low carry, the coins return more than in the quarters after a high carry, and the rule's Sharpe ratio beats `1/N` of the two coins with a smaller drawdown.

Refuted: the rule's Sharpe ratio is not above the benchmark's, or the quarters after a high carry return as much as the others. With about 19 quarters, a lucky result can't be told from an edge, so a passing result is at most a weak candidate.

## The test

`uv run python scripts/backtest.py crypto-carry-low`, one trial, from 2 January 2022 to 8 December 2026 (1,802 daily periods, 20 quarters). The record is `backtests/crypto-carry-low.json`.

| | the rule | 1/N of BTC-USD and ETH-USD | BTC-USD |
|---|---|---|---|
| return a year | -9.8% | -11.3% | -7.7% |
| Sharpe ratio | -0.13 | +0.01 | +0.06 |
| max drawdown | -68.9% | -70.0% | -69.3% |

The verdict is **rejected**. Its mean excess over the benchmark after costs and tax is below 0, the DSR is 0.39 against 0.95, and StepM doesn't reject a zero alpha. The rule was in crypto 44% of the time. Costs take more than all of its small Sharpe ratio before costs.

## Did the thesis hold?

No. The gate held crypto in 10 quarters and bills in 10. 1/N of the two coins returned a mean of +3.0% in the quarters that the rule held, and +5.4% in the quarters that it sat out. The thesis expected the reverse.

The reason is plain in the quarters. The carry was low through all of 2022, when bitcoin's futures traded near or below spot in a bear market. So the gate held crypto through the 62% fall of 2022's second quarter. From mid-2023 to early 2026 the carry stayed high as the spot ETFs and the rally drew levered longs, and the gate sat out most of that rally (+48% in 2023's fourth quarter, +41% in 2024's fourth). A low carry marks a market that has already fallen and is out of favour, not a safe one. In this sample the carry tracked the recent trend more than it forecast a crash.

**After the source.** The split is at the paper's publication, 4 April 2023, as it states no sample end. After it, the rule's Sharpe ratio is +0.26 against the benchmark's +0.37, with a mean excess of -0.032% a period. So the edge didn't hold after the source either.

## What it had to do without

- **A direct carry.** `BITO`'s lag behind spot is a proxy for the CME basis. It also holds the fund's fee, its cash yield, and the gap between `BITO`'s 16:00 New York close and the coins' 00:00 UTC close. Databento's CME bitcoin futures would give the basis itself, each day.
- **Ether's own carry.** No ether futures fund is registered, so one bitcoin gate decides both coins.
- **A long sample.** `BITO` starts in October 2021, so there are 20 quarters, with one bear market and one bull market. The paper's perpetual-swap funding rates go back to 2019 and would give more quarters.

These are recorded under `wanted` in the spec.

## Literature

Schmeling, Schrimpf and Todorov (2023) is open for review in #1916. This unit's result is noted there.

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 2 of 1,809 days change by more than 0.02 points, and the largest change is 0.03 points. The Sharpe ratio goes from −0.152 to −0.151, the return a year stays −10.7%, and the largest drawdown stays 68.9%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
