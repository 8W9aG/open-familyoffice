# Sell calls while futures speculators lean short

Draw `draw-1225123151`: an explore draw for a weekly strategy in the options market. This thesis is committed before any test.

## The claim

At the start of each week, read how large speculators are placed in E-mini S&P 500 futures. While their net position, as a share of open interest, is at or below its mean of the last three years, hold `CBOE-BXM`: the S&P 500 with a one-month at-the-money call sold each month. Otherwise hold `SPY`, with no call sold. This earns a higher Sharpe ratio, after costs, than the two held in equal shares.

## The mechanism

- **The seller of an index option is paid by those who want insurance.** On average, implied variance is above the variance that follows. A covered call at the money carries the same short option as a sold put.
- **The pay should grow with the demand.** Dealers can't hedge an option perfectly. So when more investors want protection, dealers ask more for it. Speculators who lean short in futures are a sign of the same fear, in a market where their positions are published each week.
- **The call costs its seller most in a strong rise.** If speculators have some skill, stocks rise less while they lean short. Then the sold call gives up less.
- **Who loses to it.** The investor who buys protection late, after the crowd has turned fearful, and pays the higher price.

Against it:

- **The crowd may be wrong at the lows.** Speculators can be most short just before a rebound. Then the rule sells the call that caps the rebound.
- **Futures positions aren't option demand.** A fund can be short futures against stocks that it holds, or as one leg of an arbitrage. Such a position says nothing about fear.
- **The option is fixed between rolls.** `CBOE-BXM` sells its call once a month, on the third Friday. A switch in the middle of the month buys a call that was priced earlier.
- **The report is late.** It holds a Tuesday's positions and comes out on the Friday. The VIX holds the same fear at once.

## The sources

- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. *Review of Financial Studies* 22(3), pp. 1311–1341. Reviewed in `docs/literature/variance-risk-premiums.md`. Its sample ends in February 2003, and it was published online on 10 April 2008. It finds that sellers of S&P 500 variance were paid on average. It supports the sale of the option. It tests no positions of futures traders, so the timing is this thesis's own step.
- **Wang, C. (2003).** Investor sentiment, market timing, and futures returns. *Applied Financial Economics* 13(12). Only its abstract was read, for `es-speculator-sentiment`. It says that large speculators' sentiment in S&P 500 futures is a price continuation indicator.
- **Gârleanu, N., Pedersen, L. H. and Poteshman, A. M. (2009).** Demand-Based Option Pricing. *Review of Financial Studies* 22. I name it from memory and have not read it in this run. As I recall it, demand that dealers can't hedge raises option prices. This draw opens a literature issue for it.

**Hindsight.** I have read these results, so the thesis isn't blind:

- `es-speculator-sentiment` held E-mini futures only while speculators leaned long, with the same signal. It was rejected: it had a lower Sharpe ratio than futures held throughout. So the signal didn't time stocks. This thesis needs it to time the option sale.
- `covered-call-when-options-dear` moves between the same two tickers each quarter on the VIX less realised volatility. It is a candidate with a lower Sharpe ratio than `SPY`.
- I know the dates of the crashes since 2002. I have computed no return for this rule.

## What the dependency graph says

`CBOE-BXM`, `SPY` and `COT-ES` have no report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 are empty. So the thesis uses no edge.

## The exact rule

- **Tickers:** `CBOE-BXM`, copied with listed options, and `SPY`. The harness charges the rolls and the switches.
- **Signal:** `noncomm_net` over `open_interest` in the CFTC's legacy report on the E-mini S&P 500 (`legacy.ES`). Each report is read only from its release.
- **Holding:** 100% in `CBOE-BXM` while the z-score of the signal over the last 156 reports is at or below 0, else 100% in `SPY`. The book is always invested.
- **Rebalance:** weekly, on daily bars.
- **Benchmark:** the default, which is the two held in equal shares.
- **Parameters:** `window: 156` and `zero: 0`, both taken from `es-speculator-sentiment`. This draw will try no other value.

## The result expected, and what refutes it

Expected: a Sharpe ratio up to 0.05 above that of the two in equal shares. The two hold the same stocks, so a failed check on the excess return is likely even if the thesis is true.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- The mean excess return over the equal shares is zero or below, after costs and tax.
- The rule does no better than its own choices moved to random dates.
