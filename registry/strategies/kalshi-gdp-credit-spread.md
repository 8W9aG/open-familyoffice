# Buy the side of Kalshi's GDP markets that a month's move in high-yield credit spreads favours

Draw `draw-1207161600`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side that `event_replay` cannot fill (`event_contracts.DATASETS` reads only `kalshi` and `polymarket`). So this unit uses `KALSHI-GDP` (`KXGDP`), the draw's quarterly contract series, paired with a daily financial-market leading indicator that no prediction-market strategy reads yet: the ICE BofA US High Yield Index Option-Adjusted Spread (FRED's `BAMLH0A0HYM2`). This thesis is committed before any code is written or any backtest is run.

## The claim

When US high-yield corporate credit spreads (`BAMLH0A0HYM2`) widen by 50 basis points or more over four weeks, financial conditions have tightened and quarterly US real GDP growth is more likely to fall short of Kalshi's thresholds than Kalshi's thinly traded GDP contracts price in; conversely, when high-yield spreads tighten by 50 basis points or more over four weeks, real activity is firmer and GDP is more likely to beat Kalshi's thresholds. Buying `NO` after a 50 bp widening and `YES` after a 50 bp tightening on open Kalshi GDP threshold contracts closing within 90 days, at 15c to 85c as a taker and holding to settlement, earns a positive excess return over three-month Treasury bills (`DTB3`) after Kalshi's fees.

## The mechanism

- **Corporate credit spreads lead quarterly real GDP growth.** Gilchrist and Zakrajšek (2012) show that shocks to corporate bond credit spreads — especially their excess bond premium reflecting financial-intermediary risk-bearing capacity — strongly predict real US GDP growth over the subsequent one to four quarters. Widening spreads reflect tightening credit supply and deteriorating growth expectations; tightening spreads reflect easing financial conditions and improving growth expectations.
- **Bond markets reprice faster than thin quarterly prediction markets.** US high-yield credit spreads update every trading day across institutional bond and credit-derivative markets. Kalshi's quarterly GDP contracts (`KALSHI-GDP`) are retail-heavy, thinly traded markets that remain open up to a quarter before the BEA's advance estimate release, so prices can stay stale or underreact to shifts in financial conditions (Wolfers and Zitzewitz 2004; Page and Clemen 2013). Unlike the Atlanta Fed's `GDPNOW` (tested in `kalshi-gdp-nowcast`), which updates sporadically on BEA/Census releases and is explicitly cited by Kalshi participants, `BAMLH0A0HYM2` moves daily with market-wide risk appetite and credit supply.
- **Who loses:** passive Kalshi GDP participants who leave stale quotes or fail to reprice quarterly GDP threshold probabilities after sustained four-week moves in corporate credit conditions.

## The sources

- **Primary source:** Gilchrist, S. and Zakrajšek, E. (2012), "Credit Spreads and Business Cycle Fluctuations", *American Economic Review* 102(4), 1692–1720, doi:10.1257/aer.102.4.1692 (tracked in literature issue #1896). Their baseline empirical dataset covers US nonfinancial corporate bonds and quarterly macroeconomic activity from January 1973 to December 2009. **Sample end: `2009-12-31`. Published: `2012`.** Because Kalshi's GDP series begins in 2021, the entire backtest is out of sample after both the sample end and publication date.
- **Secondary sources:**
  - Wolfers, J. and Zitzewitz, E. (2004), "Prediction Markets", *Journal of Economic Perspectives* 18(2), 107–126 (reviewed in `docs/literature/prediction-markets-survey.md`), noting that thin prediction markets can lag deeper financial markets.
  - Page, L. and Clemen, R. T. (2013), "Do Prediction Markets Produce Well-Calibrated Probability Forecasts?", *Economic Journal* 123(568), 491–513 (reviewed in `docs/literature/prediction-market-calibration.md`), documenting weaker calibration and slower adjustment far from contract expiry.

## The exact rule

Each day at `00:00 UTC`, read FRED's `BAMLH0A0HYM2` (ICE BofA US High Yield Index Option-Adjusted Spread, in percentage points) as known at the decision time (`params["signals"]`):

- Compute the four-week spread change $\Delta = \text{OAS}_{\text{last}} - \text{OAS}_{\text{older}}$, where $\text{OAS}_{\text{older}}$ is the last bar dated at least `lookback` = 28 days before the newest bar (reusing `kalshi_fed_bill_lead.change`).
- **Direction (inverse of spread change):**
  - If $\Delta \ge +0.50$ percentage points (`move: 0.50`, credit spreads widened sharply): chosen side is `NO` ("real GDP growth will not exceed the threshold").
  - If $\Delta \le -0.50$ percentage points (credit spreads tightened sharply): chosen side is `YES` ("real GDP growth will exceed the threshold").
  - Otherwise (`|\Delta| < 0.50` or fewer than 28 days of history): submit no orders.
- **Contract filter:** For each open `KALSHI-GDP` contract with a numeric threshold in its id (`kalshi_gdp_nowcast.threshold`), at least one trade by the decision time, closing within `days_to_close` = 90 days (`c.closes - at <= 90 days`), and whose chosen side's last traded price lies in `[low, high]` = `[0.15, 0.85]`, submit a taker order spending `stake` = `0.03` (3% of bankroll), held to settlement. The replay buys each market at most once and pays Kalshi's taker fee; idle cash earns `DTB3`.
- **Benchmark:** `cash` (three-month Treasury bills, `DTB3`).
- **Parameters (fixed before the test, not tuned):** `days_to_close: 90`, `lookback: 28`, `move: 0.50`, `low: 0.15`, `high: 0.85`, `stake: 0.03`.

## What it does without

- **Historical Kalshi order book.** `event_replay` fills taker orders only against later same-side taker trades within the decision step, so thin GDP contracts that do not trade on the chosen side that day go unfilled — a constraint already seen on `kalshi-gdp-nowcast` (0.98% mean gross exposure) and `kalshi-fed-bill-lead` (0.84%).
- **Excess bond premium decomposition.** Gilchrist and Zakrajšek (2012) split corporate spreads into expected default risk and an excess bond premium (EBP), finding most forecasting power in the EBP; `BAMLH0A0HYM2` is the raw high-yield OAS, which mixes both components.
- **Threshold calibration against macro consensus.** A fixed directional bet buys `YES` or `NO` on all open mid-priced thresholds (15c–85c) regardless of how far a specific strike sits from consensus GDP forecasts.

## Expected result and what refutes it

- **Expected:** A net annualized return above three-month Treasury bills (`DTB3`) after Kalshi's taker fees, positive net Sharpe ratio, positive mean excess return over cash across the post-2009 out-of-sample span (2021–2026), and a verdict of `candidate` or better.
- **Refuted if:** Net annualized return is at or below `DTB3`, net Sharpe ratio is at or below 0, mean excess return over cash after fees is at or below 0, mean gross exposure falls below the 1% position floor due to thin fills, or the harness verdict is `rejected`.
