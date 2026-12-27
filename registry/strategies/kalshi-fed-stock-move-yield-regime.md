# Buy the side of the Fed threshold in doubt that a large stock move and its link to yields imply

Draw `draw-1227202323`: a revise draw for a daily strategy in the prediction markets market, of `kalshi-fed-stock-selloff`. That unit is the family's first member, so this spec names `family: kalshi-fed-stock-selloff`. This thesis was committed before any code was written or any test was run.

## In brief

- **Claim:** After a 5% stock move, the way stocks and the 2-year yield move together says which side of a Fed market Kalshi underprices.
- **Rule:** After SPY moves 5% in 14 days, buy yes if the move and its correlation with the 2-year yield share a sign, else no.
- **Result:** Sharpe -0.07 and +3.6% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 4.8%; rejected.

## What failed before

`kalshi-fed-stock-selloff` bought no, the side of a lower rate, on each meeting's threshold in doubt after the S&P 500 fell 5% in 14 days. It was rejected: 10 positions lost 17% of each dollar staked. Its write-up gives two faults that a rule can address:

- **One side for every fall.** The side was right where a fall came from fear for growth, and wrong where it came from inflation and higher rates, as in 2022.
- **Few events.** Falls of 5% reached only 8 meetings, so the test had little power.

The open PR #3767 (`kalshi-fed-growth-selloff`) answers the first fault by dropping each fall that the 2-year yield doesn't join. It leaves 3 filled positions. This unit doesn't drop those falls. It takes the other side of them, and it trades large rises too.

## The claim

After the S&P 500 moves 5% or more in 14 days, the sign of the recent correlation between stocks and the 2-year Treasury yield says what the move means for the Fed. On each coming meeting's threshold in doubt, the side that the two imply together earns more than Treasury bills after Kalshi's fee.

## The mechanism

- **When stocks and yields move together, growth drives both.** Good news on growth lifts profits and the expected path of the Fed's rate. So a fall in stocks points to a lower rate, and a rise points to a higher one.
- **When they move apart, rates drive stocks.** News of inflation, or of a stricter Fed, raises yields and lowers stocks. So a fall in stocks points to a higher rate, and a rise points to a lower one.
- **A thin market can lag.** Few traders correct a price on Kalshi's Fed markets, and they are retail. A stock move is public, but its meaning for the Fed changes with the regime, so it is easy to misread. A trader who always expects the Fed to rescue stocks buys the wrong side when inflation drives the fall.
- **Who loses:** Kalshi traders who keep an old quote through a large stock move, or who read every fall as a coming cut.
- **Why it may fail:**
  - Fed funds futures reprice at once, and Kalshi's prices may follow them. Then the side is right about as often as its price says. `kalshi-fed-bill-lead` found no lag behind the bill yield.
  - The correlation looks back 63 days, so it is late when the regime turns.
  - A large rise is often a rebound from a fall, with no news about the Fed.

**Hindsight.** This author read the parent's table of results by meeting before writing this. So it was known that the side of a lower rate lost at five meetings in 2022, a year in which stocks and yields are widely known to have moved apart. The falls are therefore not a clean test of the new rule. The rises are cleaner, because no result for them was read. The write-up gives the two apart.

## The sources

- **Cieslak and Pang, "Common Shocks in Stocks and Bonds"**, *Journal of Financial Economics* 142(2), 2021, pp. 880–904, and NBER working paper 28184 of December 2020. It separates growth news from monetary news by how stocks and yields move together each day. NBER refused an automated read, so this thesis rests on a search's summary of the paper. That summary gives no last day for the sample, so none is stated here. The Kalshi sample starts in July 2021, after the working paper.
- **Campbell, Sunderam and Viceira (2017)** (`docs/literature/campbell-sunderam-viceira-bonds.md`): the covariance of stocks and bonds changes sign over time. The page records their rolling window of three months of daily data, which sets the window here.
- **Page and Clemen (2013)** (`docs/literature/prediction-market-calibration.md`): far from expiry, few traders correct a price.

## What the dependency graph says

The graph has no edge to or from `KALSHI-FED`, because the series has no price (`docs/tickers/KALSHI-FED.md`, section 4). So the thesis uses no edge, and it neither agrees nor disagrees with one.

## The exact rule

At 00:00 UTC each day:

- **The move:** the log change of SPY's close (`yahoo-finance`) over 14 days (`lookback: 14`) up to its last close known at the decision. Below 5% either way (`move: 0.05`), buy nothing.
- **The link:** the correlation of SPY's daily log return with the daily change of the 2-year yield (FRED's `DGS2`), over the last 63 days (`window: 63`) on which both are known. Each change runs from one common day to the next. With fewer than 63 changes, or a correlation of 0 or undefined, buy nothing.
- **The side:** yes, the side of a higher rate, when the move and the correlation have the same sign. No, when they have opposite signs.
- **The market:** for each meeting that closes within 60 days (`days_to_close: 60`), the threshold whose last trade is nearest 50c, as in the parent.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.05` of the bankroll, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once.
- **Benchmark:** cash, as three-month Treasury bills.

Every parameter but `window` is the parent's. None is searched.

## The result expected, and what refutes it

Expected: 20 or more settled positions, a return above 0 on each dollar staked after fees, and a mean return a year above bills. The rises alone should also earn more than 0 on each dollar staked.

Refuted if the return on each dollar staked after fees is at or below 0, or the strategy earns at or below bills. If the falls earn and the rises lose, the gain is most likely hindsight, and the claim is not supported. Fewer than 20 settled positions can't confirm it, whatever their return.

## The test

`uv run python scripts/backtest.py kalshi-fed-stock-move-yield-regime --family` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's Fed decision markets, from 4 July 2021 to 27 December 2026. The rule is `open_familyoffice/strategies/kalshi/fed/kalshi_fed_stock_move_yield_regime.py`, and its tests are in `tests/test_kalshi_fed_stock_move_yield_regime.py`. It is the family's second trial. The unit ran again after the `wanted` datasets joined its spec, with the same rule and the same end time. No other set of parameters was tried.

The parent ran again too, on the same data. Its verdict is still rejected.

## The result

**Rejected.** The bankroll earned +3.6% a year against bills' +3.7% a year: a total of +21.3% against +22.3%. Its Sharpe ratio was -0.07 and its drawdown 4.8% (`backtests/kalshi-fed-stock-move-yield-regime.json`). The deflated Sharpe ratio is 0.41 against the level of 0.95, over 2 trials, and StepM doesn't reject. The source was published before the sample starts, so the whole test comes after it. The mean excess over bills was not above 0.

The thesis is refuted. Of 147 orders, 17 filled, and 16 of those positions have settled. They won 10 times, but lost 6% of each dollar staked. That is also fewer than the 20 settled positions that the thesis asked for.

| Group | Settled | Won | Staked | Net | Per dollar |
|---|---|---|---|---|---|
| After a fall | 9 | 5 | $10,052 | +$3,708 | +37% |
| After a rise | 7 | 5 | $11,004 | −$5,011 | −46% |
| Stocks and yields together | 9 | 6 | $6,906 | +$2,397 | +35% |
| Stocks and yields apart | 7 | 4 | $14,150 | −$3,700 | −26% |
| All | 16 | 10 | $21,056 | −$1,303 | −6% |

**The falls earned and the rises lost.** The thesis named this pattern before the test, and said that it most likely means hindsight. The author knew how the parent's falls ended. No result for the rises was known, and they lost.

Four positions hold most of the money:

| Order | Threshold | Side | Move | Correlation | Net |
|---|---|---|---|---|---|
| March 2022 | above 0.75%, May 2022 | yes | +6.9% | +0.04 | +$1,825 |
| August 2024 | above 5.00%, September 2024 | no | −7.0% | +0.08 | +$1,765 |
| March 2025 | above 4.25%, May 2025 | yes | −6.8% | −0.09 | +$3,137 |
| August 2026 | above 3.75%, September 2026 | no | +5.7% | −0.38 | −$6,407 |

- **The correlation was near 0 at the three wins.** A small change in the window could turn the side of each. So these wins say little about the regime.
- **The largest loss had a clear regime.** In August 2026 stocks rose while they moved against yields, so the rule read the rise as easier policy. The Fed raised its rate in September 2026.
- **In 2022 the regime came late.** The correlation was still just above 0 in April and June 2022, so the rule bet on lower rates after those falls, as the parent did. It turned negative only by the end of July.

The position on "above 4.25%" at the January 2027 meeting, for $13, has not settled.

## What it had to do without

- **Even stakes.** An order fills only at later taker trades on its side. So 8 of the 17 positions cost under $100, and four positions decide the result.
- **Fed funds futures.** Their probability for each meeting would show whether Kalshi's price lagged at all. Without them, the test sees only whether the side won.
- **The cause of each day's move.** A correlation over 63 days averages growth news with rate news. The daily shocks of Cieslak and Pang might do better, but would be a new trial.

## Literature

Cieslak and Pang (2021) has no page in `docs/literature/`, so #4580 asks for a review. Campbell, Sunderam and Viceira (2017) and Page and Clemen (2013) have pages, linked above.
