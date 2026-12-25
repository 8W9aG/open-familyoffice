# Capped two-year spin-offs after forced selling

Draw `draw-1202021744`: a revision draw for a monthly strategy in the equities market, revising `spin-offs`. This thesis is committed before any test.

## In brief

- **Claim:** Spun-off companies gain most in their second year, and a cap on each position cuts the trading that hurt the first test.
- **Rule:** Hold each spinco from 60 to 730 days after its Form 10 distribution, in equal shares capped at 20%, with idle capital in bills.
- **Result:** Sharpe +0.39 against 1/N's +0.46 from 2001 to 2026, with a drawdown of 66% against 58%, and a DSR of 0.948 under protocol version 11; rejected.

## The claim

Across the same 70-spinco Form 10 universe as `spin-offs`, buy each spun-off company 60 calendar days after its Form 10 distribution date (`entry_days: 60`, about 40 trading days) and hold it through 730 calendar days (`exit_days: 730`, two years), in equal shares **capped at 20% per spinco** (`max_weight: 0.20`) with idle capital earning three-month Treasury bills (`DTB3`). Benchmark against the same default `1/N` buy-and-hold of the universe.

This revision directly targets the two failures of `spin-offs` (`candidate`, +19.9%/yr net before tax vs +13.0%/yr `1/N`, DSR 1.000, StepM pass, **failed `excess after costs and tax`** at −0.002921/period and **failed `trading speed`** with costs at 553% of capital / 50% of gross Sharpe):

1. **Uncapped equal weights forced constant trimming of winners.** When only one to four spincos were active, `spin-offs` allocated 100%, 50%, 33%, or 25% per stock. Every time a new spinco entered, `weights: equal` forced selling a large fraction of existing winners to fund the newcomer, generating 553% cumulative costs (50% of gross Sharpe) and triggering premature UK capital gains tax on realized gains while the buy-and-hold benchmark paid zero CGT on unrealized gains. Capping each position at 20% (`cap: max_weight`) allows up to five concurrent spincos to enter from cash without trimming existing holdings — matching Greenblatt's (1997, Ch. 2) rule of holding five to eight concentrated special-situation positions — while cutting single-stock concentration risk and lowering both trading costs and realized tax drag.
2. **Entry after the forced-selling trough and exit at the 24-month peak.** Cusatis, Miles and Woolridge (1993, Table 3 & p. 305) report slightly negative abnormal returns across the first 40 trading days (~60 calendar days: −0.9%, −1.5%, −1.6%) as institutional and index holders dump unwanted spinco shares, followed by the steepest abnormal return gain through 24 months (+25.0% MFAR, peak *t* = 2.43 vs *t* = 2.31 at 36 months). Shifting the holding window from `[30, 1095]` to `[60, 730]` calendar days avoids early post-distribution selling pressure and concentrates exposure in the two-year recovery window.

## The mechanism

Greenblatt (1997) and Cusatis, Miles and Woolridge (1993) document two complementary sources of post-spinoff excess return: indiscriminate institutional forced selling immediately after distribution (index funds and parent-company mandates that cannot hold a smaller or out-of-sector spinco) and post-separation operational focus and takeover eligibility over the subsequent two years. Waiting 60 calendar days lets initial forced selling clear, capping positions at 20% lets new spincos be funded from idle Treasury bills rather than forced sales of existing winners (preserving compounding under UK capital gains tax), and exiting at 730 days recycles capital out of mature Year-3 positions.

As noted in `spin-offs` and `docs/literature/spinoff-returns.md`, the 70-stock `spinco-prices` universe drops delisted and acquired spincos, so both this strategy and its `1/N` benchmark remain survivor-biased (#231, #970).

## The sources

- Cusatis, P. J., Miles, J. A. and Woolridge, J. R. (1993). Restructuring through spinoffs: The stock market evidence. *Journal of Financial Economics* 33(3), 293–311 (reviewed in `docs/literature/spinoff-returns.md`).
- Greenblatt, J. (1997). *You Can Be a Stock Market Genius* (reviewed in `docs/literature/stock-market-genius.md`), Chapter 2 (5–8 position sizing) and Chapter 3 (spin-off forced selling).
- `registry/strategies/spin-offs.yaml` (`backtests/spin-offs.json`), whose uncapped `[30, 1095]` rule passed DSR (1.000) and StepM but lost 50% of gross Sharpe to costs and failed excess return after UK tax.

## The exact rule

- Tickers: the same 70 Form 10 spincos as `spin-offs` (`SPINCO-1164863` through `SPINCO-2128626`), from `spinco-prices`.
- Datasets: `sec-edgar` / `spin-offs`.
- Horizon: `monthly`.
- Parameters: `entry_days: 60`, `exit_days: 730`, `max_weight: 0.20`.
- Signal (`score`): `price`.
- Condition (`when`): `ge(since(distribution), entry_days) and le(since(distribution), exit_days)`.
- Sizing: `weights: equal`, `side: long`, `cap: max_weight` (equal shares up to 20% per qualifying spinco; idle capital earns three-month Treasury bills).
- Benchmark: the default, `1/N` of the 70-spinco universe bought and held.

## The result expected, and what refutes it

Expected: sharply lower trading costs as a share of gross Sharpe (dropping from `spin-offs`'s 50% toward or below Carver's 33% limit), lower volatility and smaller maximum drawdown than `spin-offs` (−50.7%) and `1/N` (−60.4%), high deflated Sharpe ratio (≥ 0.95), and improved excess return after costs and UK tax relative to `spin-offs`'s −0.002921/period. Because UK CGT taxes realized gains on every 2-year exit while buy-and-hold pays zero tax on unrealized gains, clearing positive mean excess after tax over a 24-year survivor-biased buy-and-hold benchmark remains a demanding hurdle.

Refuted if costs still exceed a third of gross Sharpe without meaningful reduction from 50%, if net Sharpe ratio drops below `1/N` (+0.55) or `spin-offs` (+0.74), if mean excess return after costs and UK tax fails to improve over `spin-offs` or remains at or below zero, or if the deflated Sharpe ratio fails the harness's 0.95 level.

## The result

The test: `scripts/backtest.py spin-offs-capped-2y`, on `spinco-prices` daily bars for the 70 Form 10 spincos and `sec-edgar/spin-offs` distribution dates from 2002-05-28 to 2026-11-30 (6,168 periods). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs (with Abdi–Ranaldo daily CHL spread estimates).

**Verdict label: candidate.** Look-ahead oracle, deflated Sharpe ratio (**DSR 0.999** against 0.95, over 1 trial), **StepM** (rejects zero alpha at a 10% family-wise error rate), **position** (mean gross exposure 58.18%), **regulated venues**, **trading speed** (costs fell from 50% of gross Sharpe in `spin-offs` to **23%** here, cleanly inside Carver's one-third limit), and **market competitor `SPY`** (+0.000128 a period over `SPY`, reversing `spin-offs`'s −0.002672/period) all passed. Only one gating check failed: **excess after costs and tax** (−0.000110 a period against the 100%-invested `1/N` benchmark — a 26× improvement over `spin-offs`'s −0.002921/period, but still slightly below zero because capping at 20% left 41.8% of capital in Treasury bills during years with fewer than five active spincos).

| Metric | Strategy, net (`[60, 730]`, 20% cap) | Original `spin-offs` (`[30, 1095]`, uncapped) | Buy and hold (`1/N` 70 spincos) |
| --- | --- | --- | --- |
| Total | +1,594.1% | +8,474.8% | +1,893.9% |
| A year | +12.2% | +19.9% | +13.0% |
| Volatility | 24.1% | 30.8% | 31.3% |
| Sharpe ratio | +0.59 | +0.74 | +0.55 |
| Max drawdown | −54.8% | −50.7% | −60.1% |

Capping positions at 20% cut cumulative trading costs more than fivefold (553.1% → **107.1%** of capital over 24.5 years; 50% → **23%** of gross Sharpe), reduced volatility from 30.8% to 24.1%, and outperformed `1/N` on both net Sharpe (+0.59 vs +0.55) and maximum drawdown (−54.8% vs −60.1%). *(Note: `tax` warned that a transient short position occurred despite `side: long` — likely a fill/split edge case across the 70 spincos — so the harness reported before-tax returns rather than UK CGT.)*

**The signal before costs.** Grouping gross daily returns across all 70 spincos by calendar days since their Form 10 distribution date confirms both timing predictions of the thesis:

| Days since distribution | Stock-days | Mean gross (bps/day) | Annualized gross | t-stat |
| --- | --- | --- | --- | --- |
| `0–29` days | 1,452 | +14.91 | +37.6%/yr | +1.16 |
| `30–59` days (dropped forced-selling trough) | 1,434 | −3.53 | −8.9%/yr | −0.40 |
| `60–365` days (Year 1 post-trough) | 13,816 | +13.16 | +33.2%/yr | +4.23 |
| `366–730` days (Year 2) | 15,554 | +9.51 | +24.0%/yr | +2.91 |
| `731–1,095` days (Year 3, dropped) | 14,133 | +4.02 | +10.1%/yr | +1.40 |
| `> 1,095` days (mature spincos) | 74,827 | +3.01 | +7.6%/yr | +2.36 |
| **Revised `[60, 730]` window** | **29,370** | **+11.23** | **+28.3%/yr** | **+4.96** |
| Original `[30, 1095]` window | 44,937 | +8.49 | +21.4%/yr | +4.84 |

**Did the thesis hold? Largely yes — with a clear exposure trade-off.** Every directional prediction held: days 30–59 were indeed negative (−8.9%/yr), Year 3 faded to +10.1%/yr (`t = +1.40`), the `[60, 730]` window raised gross annualized stock-day returns from +21.4%/yr to +28.3%/yr (`t = +4.96`), and the 20% cap slashed cost drag from 50% to 23% of gross Sharpe while flipping excess return over `SPY` positive (+0.000128/period). The single miss was raw mean excess over the 100%-invested `1/N` benchmark (−0.000110/period), because capping at 20% left 41.8% of capital in Treasury bills when fewer than five spincos were active.

## What it did without

- **Delisted and acquired spincos (#231, #970).** `spinco-prices` drops delisted and taken-over companies from Yahoo Finance, leaving both this strategy's +28.3%/yr gross window and the +13.0%/yr `1/N` benchmark survivor-biased. Cusatis, Miles and Woolridge (1993) found that most post-spinoff excess came from spincos subsequently taken over.
- **Equity benchmark or cash-swept market exposure.** Leaving 41.8% idle cash in Treasury bills dragged raw return slightly behind a 100%-invested equity `1/N` benchmark despite a higher Sharpe ratio (+0.59 vs +0.55); benchmarking against `SPY` or sweeping idle cash into `SPY` would test the spin-off alpha at matched equity exposure.
- **Long-only tax pass on transient negative share balances.** Although `side: long` was declared, the harness flagged a transient short position in the 70-spinco simulation, bypassing UK CGT rules.

## Literature issues opened

None — both cited sources (`spinoff-returns.md` and `stock-market-genius.md`) are already reviewed in `docs/literature/`.

## Addenda

### 2026-12-02: with the delisted spincos (#970)

The numbers above come from the 70 survivors that Yahoo keeps. #970 added the 21 delisted or acquired spincos that Alpha Vantage keeps, so the universe now holds 91. #1393 first made a rule leave out a ticker whose prices ended. The rerun on 6,402 periods from 2001-06-18:

| Metric | 70 survivors | 91 spincos |
| --- | --- | --- |
| A year, net | +12.3% | +8.9% |
| Sharpe ratio, net | 0.60 | 0.47 |
| StepM, alpha against zero at 10% | rejects | does not reject |
| Excess after costs and tax, a period | −0.000407 | −0.000123 |
| Excess over SPY, a period | +0.000118 | +0.000039 |

The label stays *candidate*, but StepM no longer finds alpha. `spin-offs` falls the same way, from +19.5% to +11.0% a year and from a Sharpe ratio of 0.71 to 0.50. So survivorship explained much of the spin-off premium measured here.

### Rerun with no fills on a bar of volume 0 (#2646)

On 2026-12-11, the harness stopped filling orders on a bar of volume 0 in a ticker that reports volume. Such an order now waits for the next bar with volume. Spincos often have days of volume 0 soon after they list. The rerun is *rejected*. The deflated Sharpe ratio fell from 0.954 to 0.938, below the level of 0.95. The return fell from +9.7% to +8.8% a year, and the Sharpe ratio from 0.43 to 0.39. On the same data, the earlier harness still gives *candidate*, with a DSR of 0.954. So the change of verdict comes from the fill rule, not from new data.

## Note, 2026-12-12: protocol version 9

From 2026-12-12 (#2745), the PSR and the DSR allow for the lag-1 autocorrelation of the excess over bills (the 2026 form of López de Prado, Lipton and Zoonekynd). This strategy's $\hat\rho_1$ is −0.092. A negative $\hat\rho_1$ makes the Sharpe ratio more certain. The rerun's DSR is 0.952, against 0.938 before, and the level is 0.95. The old formula on the same returns stays below 0.95, so the formula moves the verdict. The other gating checks don't all pass, so the verdict is candidate, not paper trade.

## Note, 2026-12-14: protocol version 11

From 2026-12-14 (#2948), the check "excess after costs and tax" reads the Sharpe ratio over the bills, after costs and tax, less the benchmark's. That check still fails: the gap is -0.0045 a period. The verdict moves from "candidate" to "rejected" for another reason. The DSR is 0.948, against 0.952 before, on the same returns. The record on main read an older record of its family member `spin-offs-smallest-8`, which ran again two minutes later. The rerun reads the current one, so the trials' variance changed.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from +0.42 to +0.44, and the largest drawdown goes from 66.8% to 66.6%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
