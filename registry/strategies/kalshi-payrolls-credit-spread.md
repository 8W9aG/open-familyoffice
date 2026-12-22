# Buy the side of Kalshi's payrolls markets that a month's move in high-yield credit spreads favours

Draw `draw-1222012728`: an explore draw for a monthly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, which holds prices with no size or side. The contract replay cannot fill orders on it. The three `KALSHI-FED` report ideas already have units (`kalshi-fed-hike-follow`, `kalshi-fed-doubt-bill-lead` and `kalshi-fed-post-decision-follow`). The `POLYMARKET-BTC-MONTHLY` touch-price idea needs each market's strike, which our copy does not hold. This unit uses `KALSHI-PAYROLLS`, whose monthly reports match the draw's horizon. It reads a daily credit signal that no payrolls strategy reads yet: the ICE BofA US High Yield Index Option-Adjusted Spread (FRED's `BAMLH0A0HYM2`). I commit this thesis before writing any code or running any test. I read only the write-ups of `kalshi-gdp-credit-spread`, `kalshi-payrolls-two-year-yield` and `kalshi-payrolls-unemployment-trend` first, never a price, payout or spread value of this test.

## The claim

In the final week before a US payrolls release, a 28-day move of 25 bps or more in high-yield credit spreads predicts Kalshi's payouts. Widening spreads favour `no` (payrolls below the threshold), and tightening spreads favour `yes` (payrolls above the threshold). Buying that side at 15c to 85c as a taker and holding to settlement beats three-month Treasury bills (`DTB3`) after Kalshi's fees.

## The mechanism

- **Corporate credit spreads forecast payroll employment.** Gilchrist and Zakrajšek (2012) show that shocks to corporate bond spreads predict declines in monthly US nonfarm payroll employment (`PAYEMS`). Widening spreads reflect tighter credit supply and weaker corporate risk appetite, which slow hiring and raise layoffs. Tightening spreads reflect easier financing conditions and firmer labour demand.
- **High-yield spreads isolate credit conditions better than short yields.** The 2-year Treasury yield (`DGS2`, tested in `kalshi-payrolls-two-year-yield`) moves heavily on CPI surprises and FOMC rhetoric. High-yield credit spreads track corporate balance-sheet stress directly, so a month's move carries a cleaner signal about employer demand.
- **Thin retail prediction markets lag institutional credit markets.** High-yield spreads update every trading day across institutional bond and credit-derivative desks. Kalshi's monthly payrolls markets are smaller and retail-heavy, so quotes can lag a sustained four-week shift in credit conditions (Wolfers and Zitzewitz 2004).
- **Who loses:** passive Kalshi traders who anchor on consensus payroll forecasts or prior releases and do not update quotes when corporate credit spreads shift.
- **Why it may fail:** credit spreads forecast employment most strongly at three-to-twelve-month horizons rather than a single monthly print. Monthly payrolls are noisy, and taker orders pay Kalshi's fee and face adverse selection (Bürgi, Deng and Whelan 2025). `kalshi-gdp-credit-spread` tested the same FRED series on `KALSHI-GDP` and failed after fixing ALFRED's one-business-day posting lag.

## The sources

- **Primary source:** Simon Gilchrist and Egon Zakrajšek (2012), "Credit Spreads and Business Cycle Fluctuations", *American Economic Review* 102(4), 1692–1720 (`doi:10.1257/aer.102.4.1692`, tracked in open literature issue `#1896`). Their monthly empirical dataset covers January 1973 to December 2009. **Sample end: `2009-12-31`. Published: `2012`.** Because Kalshi's payrolls series starts in 2023, the entire backtest is out of sample after both dates.
- **Secondary sources:**
  - Justin Wolfers and Eric Zitzewitz (2004), "Prediction Markets", *Journal of Economic Perspectives* 18(2), 107–126 (`docs/literature/prediction-markets-survey.md`), noting price lag on thin prediction markets.
  - Clint Bürgi, Wanying Deng and Karl Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market" (`docs/literature/kalshi-makers-takers.md`), documenting taker losses and fees on Kalshi.

No source tests this exact Kalshi rule, its lookback window or its spread threshold. Those parameters are this unit's own choices.

## What the dependency graph says

The dependency graph (`registry/graphs/all.json`) has no node for `KALSHI-PAYROLLS`, because the contract series has no price series. There is no ticker research report for `KALSHI-PAYROLLS` in `docs/tickers/`. So this thesis uses no edge of the graph, and it neither agrees nor disagrees with one.

## The exact rule

At `00:00 UTC` each day, read FRED's `BAMLH0A0HYM2` (ICE BofA US High Yield Index Option-Adjusted Spread, in percentage points) from `params["signals"]`. `Store.as_of` reads each value as known then and respects ALFRED's one-business-day posting lag:

- **Signal:** compute the 28-day spread change (`lookback: 28`), using `kalshi_fed_bill_lead.change`. That is the newest known value less the last value dated at least 28 days earlier.
- **Side (inverse of spread change):**
  - If the change is `+0.25` percentage points (`move: 0.25`) or more, choose `no`.
  - If the change is `-0.25` percentage points or less, choose `yes`.
  - Otherwise, or when fewer than 28 days of history exist, submit no orders.
- **Contract filter:** check each open `KALSHI-PAYROLLS` contract with at least one trade by the decision time and closing within `days_to_close: 7` days. Submit a taker order when the chosen side's last traded price lies in `[low, high]` = `[0.15, 0.85]`.
- **Size and holding:** spend `stake: 0.05` (5% of the bankroll) on each qualifying contract as a taker who pays Kalshi's fee, and hold to settlement. The replay buys each market at most once, on the first day it qualifies.
- **Benchmark:** `cash` (three-month Treasury bills, `DTB3`).
- **Parameters (fixed before the test, not searched):** `days_to_close: 7`, `lookback: 28`, `move: 0.25`, `low: 0.15`, `high: 0.85`, `stake: 0.05`.

The window (`7` days), price band (`0.15` to `0.85`) and stake (`0.05`) match `kalshi-payrolls-claims` and `kalshi-payrolls-two-year-yield`. Twenty-eight days covers one month of credit-market moves between payroll reports. A 25-basis-point threshold filters out routine daily noise while firing more often than the 50-basis-point threshold used in quarterly `kalshi-gdp-credit-spread`.

## The result expected, and what refutes it

- **Expected, if the claim holds:** a net annualized return above three-month Treasury bills (`DTB3`) after Kalshi's taker fees. The mean excess return over bills should be positive across the post-2009 out-of-sample span. Gains should appear on both sides and across many reports, with a verdict of `candidate` or better.
- **Refuted if:** the net annualized return is at or below `DTB3`, or the mean excess return over bills after fees is at or below zero. The thesis is also refuted if the harness verdict is `rejected`.
