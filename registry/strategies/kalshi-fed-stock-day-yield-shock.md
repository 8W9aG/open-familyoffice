# Buy the side of the Fed threshold in doubt that the 2-year yield took on a day of a large stock move

Draw `draw-1231163142`: a revise draw for a daily strategy in the prediction markets market, of `kalshi-fed-stock-selloff`. That unit is its family's first member, so this spec names `family: kalshi-fed-stock-selloff`. It is the family's third trial. This thesis was committed before any code was written or any test was run.

## What failed before

`kalshi-fed-stock-selloff` bought the side of a lower rate after every 5% fall in stocks over 14 days. `kalshi-fed-stock-move-yield-regime` chose the side from the 63-day correlation between stocks and the 2-year yield. Both were rejected. Their write-ups give three faults that a rule can address:

- **The side was a guess about the regime.** The first unit had one side for every fall. The second read an average over three months, and the correlation was near 0 at its three large wins. `docs/literature/review-4580.md` says it plainly: a rolling correlation describes recent conditions, and it can't classify today's shock.
- **Few events.** A 14-day move of 5% reached few meetings. The two units had 10 and 17 filled positions.
- **Uneven stakes.** Each order was 5% of the bankroll, and the market often could not fill it. So four positions decided the second unit's result.

This unit reads the shock on the day itself, at a smaller size of move, and stakes 2% in place of 5%.

## The claim

On a day when the S&P 500 moves 1.5% or more and the 2-year Treasury yield moves 0.05 points or more, the yield's direction says what the news means for the Fed. On each coming meeting's threshold in doubt, that side earns more than Treasury bills after Kalshi's fee.

## The mechanism

- **A large stock move marks a day of news that matters.** It can be about growth or about the Fed.
- **The 2-year yield says which way the news points for the Fed.** When stocks and the yield fall together, the news is weak growth, and the rate path is lower. When stocks fall and the yield rises, the news is a stricter Fed, and the rate path is higher. The same holds for rises. So the side is the yield's own sign on that day, whatever stocks did.
- **A thin market can lag.** Kalshi's Fed markets are retail, and some thresholds trade only a few times a day. A trader who sees the headline about stocks may buy the wrong side, or leave an old quote.
- **Who loses:** Kalshi traders who keep an old quote through the day, or who read every fall in stocks as a coming cut.
- **Why it may fail:**
  - The yield of a day is public only after that day, and the rule acts at the next 00:00 UTC. A price that lags by hours has moved by then.
  - The rules that follow bill yields on these markets found no reliable lag (`kalshi-fed-bill-lead`, `kalshi-fed-doubt-bill-lead`), and `kalshi-fed-post-decision-yield-agree`, which follows the 2-year yield after a statement, lost money.
  - A move of the 2-year yield can be a change in the path a year ahead, with nothing new about the next meeting.
  - Part of a yield's move is a change in the risk premium, not in the expected rate.

**Hindsight.** This author read both earlier write-ups, with their tables by meeting. So it was known which side won at about 15 meetings. No list of the days on which this rule trades was made before the test. The size of the yield's move, 0.05 points, was not compared with any result.

## The sources

- **Cieslak and Pang (2021), "Common Shocks in Stocks and Bonds"** (`docs/literature/review-4580.md`), the main source: growth news moves stocks and yields together, monetary news moves them apart, and the two explain about 80% of the daily variance of the 2-year yield. Its sample ends in 2017, and the working paper is of December 2020. So the whole Kalshi sample, from July 2021, comes after it. The paper doesn't study prediction markets.
- **Page and Clemen (2013)** (`docs/literature/prediction-market-calibration.md`): far from expiry, few traders correct a price.
- **`docs/tickers/KALSHI-FED.md`**, for how the markets behave. The rule is not one of its ideas.

## What the dependency graph says

The graph has no edge to or from `KALSHI-FED`, because the series has no price (`docs/tickers/KALSHI-FED.md`, section 4). So the thesis uses no edge, and it neither agrees nor disagrees with one.

## The exact rule

At 00:00 UTC each day:

- **The day:** the last day on which both SPY's close (`yahoo-finance`) and the 2-year yield (FRED's `DGS2`) are known at the decision. The changes run to it from the last earlier day that both have.
- **The shock:** act only when SPY's log change is 1.5% or more either way (`move: 0.015`), and the yield's change is 0.05 points or more either way (`yield_move: 0.05`), rounded to hundredths.
- **The side:** yes, the side of a higher rate, when the yield rose. No, when it fell.
- **The market:** for each meeting that closes within 60 days (`days_to_close: 60`), the threshold whose last trade is nearest 50c, as in the family's other members.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.02` of the bankroll, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once.
- **Benchmark:** cash, as three-month Treasury bills.

`days_to_close`, `low` and `high` are the family's. The new parameters were chosen before the test, and none is searched.

## The result expected, and what refutes it

Expected: 30 or more settled positions, a return above 0 on each dollar staked after fees, and a mean return a year above bills. The days when stocks and the yield moved apart, and the days when they moved together, should each earn more than 0 on each dollar staked.

Refuted if the return on each dollar staked after fees is at or below 0, or the strategy earns at or below bills. Fewer than 20 settled positions can't confirm it, whatever their return.
