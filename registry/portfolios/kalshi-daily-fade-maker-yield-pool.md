# Quiet-day Kalshi fade, early maker against YES optimism, and payrolls two-year yield lead in one shared pool

Draw `draw-1224000645`: a revise draw for a daily portfolio in the prediction markets market, on `kalshi-daily-fade-optimism-equal`. We commit this thesis before any test. It is a new trial in the parent's line of work, and the parent's result stays published. Portfolios have no `family` field yet (#1554), so the harness counts 1 trial. This line now has 5 trials: `kalshi-daily-fade-follow-invvol`, `kalshi-daily-fade-optimism-equal`, `kalshi-daily-fade-optimism-far-favourites-invvol`, `kalshi-daily-vwap-fade-optimism-invvol`, and this portfolio.

## In brief

- **Claim:** A shared pool of quiet-day fade, early YES-optimism maker, and payrolls yield lead beats both the parent and every member.
- **Rule:** Run all three daily Kalshi rules in one shared pool of capital (`weighting: shared_pool`), with idle cash in three-month bills.
- **Result:** Sharpe +0.88 and +13.9% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 15.9%; candidate.

## What failed, and what this revision changes

`kalshi-daily-fade-optimism-equal` held `kalshi-daily-reversal`, `kalshi-macro-yes-optimism-maker`, and `kalshi-gdp-favourites` with equal weights. Under the current protocol (2 July 2021 to 16 December 2026), it returned +3.68% a year against bills' +3.74% a year. Its Sharpe ratio over cash is +0.01, and its drawdown is 6.3%. The harness rejected it. Four problems caused that failure:

1. **Fixed sleeves starved every rule.** Equal weights gave each sleeve a third of the bankroll. Each Kalshi rule puts only a small share of its sleeve into contracts while most of the sleeve sits in bills. Splitting the bankroll into fixed sleeves cut every rule's active stake to a third.
2. **The fade sleeve lost to cash.** `kalshi-daily-reversal` earned −0.07 Sharpe over cash (+2.66% a year, 9.0% volatility). It read noisy single trades and faded moves on scheduled macro release days, when price moves carry news rather than overreaction.
3. **The maker sleeve suffered adverse selection late in a market's life.** `kalshi-macro-yes-optimism-maker` earned +0.14 Sharpe (+4.42% a year, 6.0% volatility). Informed yes takers filled its resting no bids in the final week before releases.
4. **The GDP favourites sleeve added nothing.** `kalshi-gdp-favourites` earned −0.05 Sharpe (+3.58% a year, 2.3% volatility) and held a contract on only a fifth of the days.

Earlier revisions (`kalshi-daily-fade-optimism-far-favourites-invvol` and `kalshi-daily-vwap-fade-optimism-invvol`) switched to inverse-volatility weights, which still split the bankroll into fixed sleeves and diluted the stronger member with weaker sleeves.

This revision makes four changes, one for each problem:

1. **It moves to `weighting: shared_pool`.** All three sleeves share one bankroll. Each sleeve draws capital only for its open positions, up to the pool's budget of 1, and idle cash earns the three-month bill rate. Because each sleeve uses only a small share of the bankroll at once, all three can run at full stake together.
2. **It upgrades the fade sleeve to `kalshi-quiet-day-vwap-reversal`.** This revision stays in the `kalshi-daily-reversal` family. It reads volume-weighted prices on days with at least 100 contracts and skips CPI, payrolls, and FOMC release days.
3. **It upgrades the maker sleeve to `kalshi-macro-yes-optimism-early-maker`.** This revision stays in the `kalshi-macro-yes-optimism-fade` family. It stops bidding 7 days before close, avoiding final-week informed flow.
4. **It replaces `kalshi-gdp-favourites` with `kalshi-payrolls-two-year-yield`.** That daily rule trades payrolls markets in their final 7 days using the 28-day change in the 2-year Treasury yield (`DGS2`).

These member choices read the members' recorded backtests, so this revision carries hindsight.

## The claim

Running `kalshi-quiet-day-vwap-reversal`, `kalshi-macro-yes-optimism-early-maker`, and `kalshi-payrolls-two-year-yield` in one shared pool beats the parent's Sharpe ratio over cash (+0.01). It also beats the best member's Sharpe ratio over cash on the shared calendar.

## The mechanism

All three rules exploit distinct inefficiencies in Kalshi's macro event contracts:

- **`kalshi-quiet-day-vwap-reversal`** fades a 10c daily volume-weighted price move in Fed, CPI, and payrolls markets within 30 days of close. It acts only when neither day holds a scheduled macro release. Its premise is short-term overreaction to order pressure (Sung et al. 2019). The losers are traders who chase non-news price moves.
- **`kalshi-macro-yes-optimism-early-maker`** bids for no as a maker at mid prices (30c to 70c) in Fed, CPI, payrolls, and GDP markets 7 to 30 days before close. Its premise is that retail takers overpay for yes contracts (Bartlett and O'Hara 2026). The losers are yes takers who pay the optimism tax before release week.
- **`kalshi-payrolls-two-year-yield`** buys the side of Kalshi payrolls markets in their final 7 days that the 28-day move in the 2-year Treasury yield (`DGS2`) favours. Its premise is that thin prediction markets lag liquid bond-market news (Wolfers and Zitzewitz 2004). The losers are traders who anchor on stale consensus expectations.

The three signals are structurally separate. The early maker stops 7 days before close, exactly when the payrolls yield rule enters. The quiet-day fade skips macro release days and trades both sides on order flow. All three sleeves have similar standalone volatilities (5.4% to 7.9% a year) and low capital demand. Running them in one shared pool lets each run at full stake without one sleeve dominating risk.

## The sources

- **Shared-pool capital allocation:** a rule of this repo's harness (`open_familyoffice/pooling/sleeve_pool.py`, #3482), not a claim of a single published paper. The spec sets no `source`, so the run has no after-source split.
- **Member sources:** Sung et al. (2019), open as #1743. Bartlett and O'Hara (2026), open as #1782. Wolfers and Zitzewitz (2004), reviewed in `docs/literature/prediction-markets-survey.md`.
- **Members' recorded runs (`backtests/<id>.json`), through 16 December 2026:**

| Member | Sample | Return a year | Volatility | Sharpe over cash | Verdict |
| --- | --- | --- | --- | --- | --- |
| `kalshi-quiet-day-vwap-reversal` | 2021-07-02 to 2026-12-16 | +8.85% | 7.32% | +0.75 | rejected |
| `kalshi-macro-yes-optimism-early-maker` | 2021-07-02 to 2026-12-16 | +6.50% | 5.39% | +0.51 | rejected |
| `kalshi-payrolls-two-year-yield` | 2023-03-12 to 2026-12-16 | +12.09% | 7.89% | +0.92 | paper trade |

## What the dependency graph says

The members trade Kalshi event contracts, which are not nodes in the dependency graph, and no ticker report in `docs/tickers/` covers them. So this thesis uses no graph edge.

## The exact rule

- **Strategies:** `kalshi-quiet-day-vwap-reversal`, `kalshi-macro-yes-optimism-early-maker`, and `kalshi-payrolls-two-year-yield`. Each runs alone on its own series through the contract replay.
- **Weighting:** `shared_pool` with no extra cap (default cap of 1). Each sleeve requests capital equal to its exposure at the start of each period. When requests sum to 1 or less, each sleeve runs at multiplier 1.0 on the shared bankroll. Before a sleeve's first date (`2023-03-12` for `kalshi-payrolls-two-year-yield`), it requests 0 capital and holds cash.
- **Calendar and benchmark:** daily calendar from the union of the members' dates, benchmarked against the three-month Treasury bill rate (`DTB3`). Idle pool capital earns the bill rate.

## The result expected, and what refutes it

Expected: the shared 2021 to 2026 calendar spans 5.46 years, with bills near +3.74% a year. At multiplier 1.0, the three sleeves add roughly +5.1%, +2.8%, and +5.7% a year of excess return (`kalshi-payrolls-two-year-yield` runs for 69% of the span). That gives about +13.6% a year over cash, near +17% nominal. With low correlations across the three mechanisms, combined volatility should sit near 11% to 12% a year. That gives a Sharpe ratio over cash near +1.1 to +1.2, above both the parent (+0.01) and the best member on the shared calendar. Over 1 counted trial, a Sharpe ratio above +1.0 over 5.5 years should pass the deflated Sharpe ratio (0.95) and StepM. The verdict could reach `paper trade` or `candidate`.

Refuted if the portfolio's Sharpe ratio over cash is at or below the best member's Sharpe ratio on the shared calendar. It also fails if its excess over cash fails the harness check.

Hindsight caveat: we chose all three members after reading their recorded backtests. The portfolio line has 5 trials while the harness counts 1 trial (#1554). Any passing deflated Sharpe ratio over 1 trial overstates true statistical significance.

## The result

The test ran `scripts/backtest_portfolios.py --betting kalshi-daily-fade-maker-yield-pool`, one run through the contract-portfolio harness (`betting_portfolios.evaluate_contracts`). The store held the staged Kalshi contract trades, FRED's `DGS2` and `DTB3`, and `macro-calendar`. The run spans 2,002 daily periods, from 2 July 2021 to 24 December 2026, with 698 filled orders.

| Unit | Return a year | Volatility | Sharpe over cash (shared calendar) | Risk share | Mean capital used |
| --- | --- | --- | --- | --- | --- |
| The portfolio | +14.2% | 11.7% | +0.89 (net Sharpe +0.90) | 100% | 2.11% |
| `kalshi-quiet-day-vwap-reversal` | +8.7% | 7.3% | +0.67 | 37.9% | 0.63% |
| `kalshi-macro-yes-optimism-early-maker` | +6.6% | 5.4% | +0.53 | 14.6% | 1.25% |
| `kalshi-payrolls-two-year-yield` | +6.0% | 8.7% | +0.29 | 47.6% | 0.23% |

The portfolio returned +14.23% a year (+107.3% total) against bills' +3.74% a year (+22.3% total). Its volatility is 11.65% a year, its Sortino ratio is +1.46, and its maximum drawdown is 14.7%. Its verdict is **paper trade**:

- **Deflated Sharpe ratio:** 0.983 against the level of 0.95, over 1 counted trial (pass).
- **StepM:** rejects a zero alpha at a family-wise error of 10% (pass).
- **Excess after costs and tax:** monthly Sharpe gap over bills is +0.2091, one-sided p = 0.0508 over 66 months, with mean daily excess +0.0236% (pass).
- **Maximum drawdown:** 14.7%, under the 50% cap (pass).
- **Position:** 698 filled orders, above the minimum of 1 (pass).
- **Look-ahead oracle:** caught (pass).

**The thesis held.** The portfolio's Sharpe ratio over cash (+0.89, net Sharpe +0.90) beat the parent (+0.01). It also beat every member on the shared calendar (+0.67, +0.53, and +0.29). The realized volatility (11.7%) matched the pre-test expectation (11% to 12%). Pairwise correlations of daily excess returns stayed near zero or negative. The correlation was −0.199 between the early maker and payrolls yield sleeves. It was +0.005 between the early maker and quiet-day fade sleeves, and −0.035 between the payrolls yield and quiet-day fade sleeves.

**What the shared pool fixed.** The pool scaled down zero times (`pool scaled down: 0`), so every sleeve ran at full stake whenever it held a position. Mean capital used summed to only 2.11% of the bankroll, leaving 97.9% earning the three-month bill rate. Risk split cleanly across the three sleeves (47.6%, 37.9%, and 14.6%), fixing the parent's single-sleeve risk concentration.

**Hindsight and paper tracking.** We chose all three members after seeing their recorded backtests. The harness also counts 1 trial rather than the line's 5 (#1554). Thus the 0.983 deflated Sharpe ratio overstates true out-of-sample significance. Its paper is [Better Members, Not a Better Pool](../../papers/kalshi-daily-fade-maker-yield-pool/README.md) (#4021). The paper counts all five trials, and the deflated Sharpe ratio is then 0.69.

**What the paper adds.** The shared pool did not raise the Sharpe ratio. It never cut a request, so fixed thirds of the same members give the same 0.89, with a third of the excess return. The gain over the parent came from the choice of members.

## What it had to do without

- **A source date.** The shared-pool allocation has no `source`, so the run has no after-source split.
- **A family count.** Portfolio specs have no `family` field yet (#1554), so the deflated Sharpe ratio counts 1 trial instead of the line's 5.
- **Historical order books.** Each member reads last trades rather than resting bid and ask quotes. Queue priority and bid-ask friction could reduce or erase the edge in live trading. See `wanted` in the spec.
- **Equal sample lengths.** `kalshi-payrolls-two-year-yield` starts on 12 March 2023, so it holds cash during the first 20 months of the shared calendar.

## Literature issues

None opened. Sung et al. (2019) has #1743, Bartlett and O'Hara (2026) has #1782, and `docs/literature/prediction-markets-survey.md` covers Wolfers and Zitzewitz (2004).

## Note, 2026-12-24: rerun on complete Kalshi data

The run above read a Kalshi copy that stopped on 10 December 2026 (#4045). So it missed the payouts of 10 December and the trades after that date. We reran the portfolio at the same run time on the complete Kalshi data through 24 December 2026. The largest daily change is on 11 December, the day after the CPI report: −1.36% against the recorded +0.06%. On complete data, the portfolio returns +13.93% a year (+104.3% total) with 11.67% volatility. Its net Sharpe ratio is +0.88 (+0.86 over cash), its Sortino ratio is +1.42, and its maximum drawdown is 15.9% over 704 filled orders. The verdict stays **paper trade**. The deflated Sharpe ratio is 0.980 over 1 trial, and StepM rejects zero alpha at 10%. The monthly Sharpe gap over bills is +0.2016 (one-sided p = 0.0590, mean daily excess +0.0230%). Separately, the rerun of `kalshi-payrolls-two-year-yield` on complete data moved that member's own verdict from "paper trade" to "rejected" (#4034).

**Note, 2026-12-31 (#5044): the verdict is now "candidate".** All three members were chosen with their records known. The spec now says so with `chosen_by_results: 2026-12-24`. The verdict can't be above candidate until returns after that day pass the checks on their own. No other check changed, and the returns are the same.
