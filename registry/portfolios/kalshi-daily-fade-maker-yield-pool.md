# Quiet-day Kalshi fade, early maker against YES optimism, and payrolls two-year yield lead in one shared pool

Draw `draw-1224000645`: a revise draw for a daily portfolio in the prediction markets market, on `kalshi-daily-fade-optimism-equal`. We commit this thesis before any test. It is a new trial in the parent's line of work, and the parent's result stays published. Portfolios have no `family` field yet (#1554), so the harness counts 1 trial. This line now has 5 trials: `kalshi-daily-fade-follow-invvol`, `kalshi-daily-fade-optimism-equal`, `kalshi-daily-fade-optimism-far-favourites-invvol`, `kalshi-daily-vwap-fade-optimism-invvol`, and this portfolio.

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
