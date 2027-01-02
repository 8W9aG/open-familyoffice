# Buy the side of Kalshi's GDP markets that a month's move in high-yield credit spreads favours

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1207161600`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side that `event_replay` cannot fill (`event_contracts.DATASETS` reads only `kalshi` and `polymarket`). So this unit uses `KALSHI-GDP` (`KXGDP`), the draw's quarterly contract series, paired with a daily financial-market leading indicator that no prediction-market strategy reads yet: the ICE BofA US High Yield Index Option-Adjusted Spread (FRED's `BAMLH0A0HYM2`). This thesis is committed before any code is written or any backtest is run.

## In brief

- **Claim:** Four-week moves of 50 bps in US high-yield credit spreads predict Kalshi quarterly GDP payouts faster than the contracts reprice.
- **Rule:** After a 28-day 50 bp move in BAMLH0A0HYM2, buy NO on widening or YES on tightening at 15c to 85c in GDP markets within 90 days.
- **Result:** +2.2% a year against bills' +3.7% a year (Sharpe −0.82) from 2021 to 2026, with a 7.4% drawdown and 0.23% exposure; rejected.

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

## The test

**Note, 2026-12-09 (#2297): the gain over bills below came from reading the spread too early.** The store marked each value as known one day after its date, and FRED posts it during the next business day. The rule decides at 00:00 UTC, so it read each value at least a day before FRED had it. With the right times, it returns +2.2% a year against +3.7% for bills, where it returned +5.1% with the early ones on the same data. Its Sharpe ratio is −0.84, against +0.57. Its mean excess over bills is −0.000040 a period, and its DSR is 0.010. The verdict is still rejected, and now the direction of the thesis is refuted too. Both runs have few fills, 36 and 32, so part of the difference can be chance. The text and tables below are from the run before the change.

`uv run python scripts/backtest.py kalshi-gdp-credit-spread`, 1 trial, on Kalshi's quarterly GDP markets (`KXGDP` and earlier `GDP` series) with FRED's `BAMLH0A0HYM2` read point-in-time from `2021-07-02` to `2026-12-07` (1,985 daily periods). The rule is `open_familyoffice/strategies/kalshi/macro/kalshi_gdp_credit_spread.py`, with unit tests in `tests/test_kalshi_gdp_credit_spread.py` (100% branch coverage; 87/87 mutants killed).

**Verdict label: rejected.** Despite beating three-month Treasury bills (`DTB3`) by `+1.4` percentage points a year after Kalshi's taker fees and passing both StepM (10% FWER) and mean excess return (`+0.000038`/period), the strategy failed two core checks: mean gross exposure was `0.67%` (below the `1.00%` position floor, with `13.5%` time in market), and the deflated Sharpe ratio was `0.934` against the `0.95` threshold over 1 trial. The look-ahead oracle passed, and `32` of `472` orders filled at later same-day taker trades (`$15,952` staked, `$458` in taker fees, `0.46%` of starting capital).

| Metric | Strategy, net | Treasury bills (`DTB3`) |
| --- | --- | --- |
| Total return | +31.3% | +22.0% |
| Return a year | +5.1% | +3.7% |
| Volatility | 2.4% | 0.1% |
| Sharpe ratio | +0.57 | — |
| Sortino ratio | +1.08 | — |
| Max drawdown | −2.5% | 0.0% |
| Mean gross exposure | 0.67% | — |

**The `after the source` check.** Split at Gilchrist and Zakrajšek (2012)'s sample end (`2009-12-31`), all `1,985` daily periods (`2021-07-02` to `2026-12-07`) are out of sample. The check **passed**: total Sharpe ratio `+2.09` against bills' `+40.67`, with positive mean excess return of `+0.004%` a period (`+0.000038`).

**The thesis partially held on direction, but was refuted on deployment and statistical threshold.** The direction and fee-adjusted return beat `DTB3`, yet two stated refutation conditions triggered: mean gross exposure (`0.67%`) fell below the `1%` position floor, and the verdict is `rejected` (`DSR 0.934 < 0.95`).

### Decomposition of the 32 filled contracts

Of the 32 filled contracts, 29 settled by `2026-12-07` and 3 remain open (`KXGDP-27JAN28`, `NO` side). Both directions won at nearly identical rates before fees:

| Side (settled) | Contracts | Wins | Dollars staked | Gross P&L | Gross ROI / dollar |
| --- | --- | --- | --- | --- | --- |
| `NO` (after ≥ +50 bp widening) | 11 | 8 / 11 (73%) | $4,717 | +$2,176 | +46.1% |
| `YES` (after ≤ −50 bp tightening) | 18 | 13 / 18 (72%) | $9,542 | +$6,141 | +64.4% |

Breaking down the 29 settled fills by quarterly GDP release shows how concentrated the sample remains:

| GDP release | Contracts | Wins | Dollars staked | Gross P&L | Gross ROI / dollar |
| --- | --- | --- | --- | --- | --- |
| `GDP-24OCT30` | 4 | 4 / 4 (100%) | $3,191 | +$1,726 | +54.1% |
| `KXGDP-25APR30` | 6 | 5 / 6 (83%) | $1,040 | +$547 | +52.6% |
| `KXGDP-25JUL30` | 11 | 9 / 11 (82%) | $7,706 | +$7,415 | +96.2% |
| `KXGDP-26APR30` | 4 | 1 / 4 (25%) | $1,645 | −$1,419 | −86.3% |
| `KXGDP-26OCT30` | 4 | 2 / 4 (50%) | $677 | +$48 | +7.0% |

Two structural limits explain why the run missed `candidate`:

1. **Same-day taker fill starvation (`440` of `472` orders unfilled).** Early 2021–2023 GDP markets produced zero fills because thin quarterly contracts rarely printed a same-day taker trade on the chosen side within the 24-hour decision step. That kept mean gross exposure at `0.67%` (failing the `1%` floor).
2. **Concentration in five quarterly releases.** Over half of settled capital (`$7,706` of `$14,259`) and nearly 90% of gross profit (`+$7,415` of `+$8,317`) came from a single episode — the May 2025 post-tariff-shock spread tightening (`KXGDP-25JUL30`) — while `KXGDP-26APR30` lost `−86.3%` (`1/4` wins). Five independent macro quarters are not yet enough to push DSR past `0.95`.

A natural future revision is to let orders rest across multiple days (`until`) or test the same credit-spread lead across a broader set of Kalshi macro series (`KALSHI-GDP`, `KALSHI-PAYROLLS`, `KALSHI-FED`) to resolve fill starvation and increase independent macro events.

## What it did without

- **No US election fills.** The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices` (prices without size or side), which `event_replay` cannot fill.
- **Historical Kalshi order book (`high` impact).** Quotes with size would fill a much larger share of the 440 unfilled GDP orders and directly test whether the signal clears the 1% exposure floor.
- **Gilchrist–Zakrajšek excess bond premium (`medium` impact).** Isolating the intermediary risk-bearing component from expected default risk in `BAMLH0A0HYM2` could reduce false triggers like April 2026.
- **Consensus quarterly GDP forecasts (`low` impact).** Filtering strikes relative to consensus would focus bets where credit-spread shocks move payout probabilities most.

These datasets are recorded under `wanted` in `registry/strategies/kalshi-gdp-credit-spread.yaml`.

## Literature

- Gilchrist and Zakrajšek (2012), "Credit Spreads and Business Cycle Fluctuations", is tracked in open literature issue #1896.
- Wolfers and Zitzewitz (2004), "Prediction Markets", is reviewed in `docs/literature/prediction-markets-survey.md`.
- Page and Clemen (2013), "Do Prediction Markets Produce Well-Calibrated Probability Forecasts?", is reviewed in `docs/literature/prediction-market-calibration.md`.
- No new literature issues were needed because all three cited sources are already covered.
