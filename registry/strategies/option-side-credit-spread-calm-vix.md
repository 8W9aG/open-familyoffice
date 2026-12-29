# Buy puts while credit spreads widen and the VIX stays calm, else sell calls

Draw `draw-1229203833`: a revise draw for a daily strategy in the options market, revising `option-side-credit-spread` as trial 2 of its family. This thesis is committed before any test.

## In brief

- **Claim:** Buying S&P 500 puts only when corporate credit spreads widen while the VIX stays calm beats selling calls throughout.
- **Rule:** Each day, hold `CBOE-PPUT` when the 21-day mean of `BAA10Y` is above its 126-day mean and the 21-day mean of `VIXCLS` is at or below its 126-day mean; otherwise hold `CBOE-BXMD`.
- **Result:** Sharpe +0.56 against +0.57 for `CBOE-BXMD` bought and held from 1990 to 2026, with a drawdown of 40.7% against 47.1%; candidate.

## The claim

Always hold the S&P 500 with one option trade beside it, and buy protection only when the corporate bond market warns before the stock option market reprices. Each day, hold `CBOE-PPUT` (the S&P 500 with a one-month 95% put bought each month) only while the 21-day mean of Moody's Baa spread over the 10-year Treasury (`BAA10Y`) is above its 126-day mean **and** the 21-day mean of the VIX (`VIXCLS`) is at or below its 126-day mean. On all other days, hold `CBOE-BXMD` (the S&P 500 with a one-month 30-delta call sold each month). This earns a higher net Sharpe ratio than `CBOE-BXMD` bought and held, and fixes the failure of Trial 1 (`option-side-credit-spread`), where bought puts lost money relative to sold calls across the 45% of days that credit spreads were widening.

## The mechanism

- **What failed in Trial 1.** In `option-side-credit-spread`, `BAA10Y` was above its 126-day mean on 45% of days (4,594 days). On those days, `CBOE-PPUT` returned 0.5 bp a day less than `CBOE-BXMD`. The signal identified higher volatility (19.0% versus 12.8%), not negative returns (`CBOE-BXMD` still earned +7.3% a year over bills during widening spreads). Because the VIX rises alongside credit spreads during stress and stays high after crash lows, Trial 1 paid elevated option prices for puts through mild widenings and post-crash rebounds.
- **Cross-market lag under Merton (1974).** Both the corporate credit spread and the VIX price the put on firms' assets. If the bond market reacts earlier than equity options during a slow credit deterioration, `BAA10Y` widens above its half-year average while the 21-day average VIX is still at or below its half-year average. In that divergence window, one-month puts are not yet priced for stress, so `CBOE-PPUT` can acquire protection cheaply before volatility expands.
- **Harvest the variance risk premium once options reprice.** Once the 21-day average VIX rises above its 126-day average, equity options already price stress and the variance risk premium (Carr and Wu 2009) makes bought puts expensive while paying sellers of calls. Switching back to `CBOE-BXMD` avoids paying crisis-level put premiums during prolonged high-volatility regimes and post-crash recoveries.
- **Who is on the other side.** During a credit-widening, calm-VIX divergence, the seller of index puts who prices only off recent equity volatility. During normal and high-VIX regimes, the investor who pays the variance risk premium for upside calls.

Against it:

- **Exiting puts right as a crash deepens.** In a sharp crash, the 21-day mean of the VIX rises above its 126-day mean within days or weeks. Switching back to `CBOE-BXMD` while credit is still widening exposes the portfolio to the rest of the drawdown—the exact tail losses (such as late 2008 and March 2020) that carried Trial 1's modest drawdown reduction.
- **Divergence may be benign.** Credit spreads can widen without a VIX rise when Treasury yields fall on growth fears or rate cuts, or when corporate issuance rises. In those periods, `CBOE-PPUT` still pays a put premium while stocks drift higher.
- **Both series react to the same macro news.** If equity options reprice as fast as Baa bond yields, the divergence window is mostly noise rather than an early warning, and holding `CBOE-PPUT` during it will still trail `CBOE-BXMD`.
- **Tax and turnover.** Switching between two 100% equity-overlay indices realizes capital gains on every switch. Even if switching is rarer than in Trial 1, any small pre-tax edge can be erased after UK tax.

## The sources

- **Merton, R. (1974).** On the Pricing of Corporate Debt: The Risk Structure of Interest Rates. *Journal of Finance*. Gives the structural link between corporate credit spreads and equity puts; states no trading rule. Open literature issue `#3898`.
- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. Reviewed in `docs/literature/variance-risk-premiums.md`. Establishes the variance risk premium that favors selling options (`CBOE-BXMD`) when options are not unusually cheap.
- **Welch, I. and Goyal, A. (2008).** A Comprehensive Look at the Empirical Performance of Equity Premium Prediction. Reviewed in `docs/literature/welch-goyal-equity-premium.md`. Evidence against the claim: default spreads did not reliably improve out-of-sample equity timing.
- **Trial 1 (`registry/strategies/option-side-credit-spread.md`, run 2026-12-27).** Diagnosed that `CBOE-PPUT` lost to `CBOE-BXMD` on widening-spread days because puts were too expensive, and suggested conditioning put purchases on calm VIX.

No external source states this rule, so the spec sets no `source` and the backtest has no after-source split.

**Hindsight.** I have read the full write-up of Trial 1 (`option-side-credit-spread.md`), including its crisis table and post-mortem suggestion to buy puts only while VIX is low. This revision is therefore informed by Trial 1's sample and is counted as Trial 2 of the `option-side-credit-spread` family in the deflated Sharpe ratio. I have computed no return on this rule and no values of the combined signal.

## What the dependency graph says

Neither `CBOE-BXMD` nor `CBOE-PPUT` has a ticker report in `docs/tickers/`, and this revise draw provides no suggested dependency-graph edges. The thesis uses no graph edge.

## The exact rule

- Family: `option-side-credit-spread` (Trial 2).
- Tickers: `CBOE-BXMD` and `CBOE-PPUT`.
- Benchmark: `CBOE-BXMD` bought and held, because the revised rule holds `CBOE-BXMD` on most days and must earn its keep against simply selling calls throughout. (The write-up will also report equal shares of both indices and `CBOE-PPUT` alone for direct comparison with Trial 1.)
- Rebalance: daily, on daily bars.
- Signals: FRED `BAA10Y` (Moody's Baa yield minus 10-year Treasury yield) and FRED `VIXCLS` (Cboe VIX close), each read only as known after FRED posts it (`Store.as_of`, including the next-business-day posting lag for `VIXCLS`).
- Condition: hold 100% `CBOE-PPUT` when `mean(series(fred.BAA10Y), month) > mean(series(fred.BAA10Y), half)` and `mean(series(fred.VIXCLS), month) <= mean(series(fred.VIXCLS), half)`. Otherwise hold 100% `CBOE-BXMD`.
- Parameters: `month: 21`, `half: 126`, `one: 1`. Exact same windows as Trial 1, applied symmetrically to `VIXCLS` with no new window or level parameters. This draw will try no other values.
- Costs: the registry's roll cost and spread of each index (`CBOE-BXMD` and `CBOE-PPUT`).
- Sample: from mid-1990 (after 126 trading days of `VIXCLS`, which begins in January 1990) through the latest available bar in December 2026.

## The result expected, and what refutes it

Expected: `CBOE-PPUT` is held on roughly 10% to 25% of days (much less than Trial 1's 45%). Because `CBOE-BXMD` is held on most days, the net Sharpe ratio should sit close to `CBOE-BXMD` alone (within about 0.05), with a similar or slightly smaller drawdown than `CBOE-BXMD` alone, and I expect `excess after costs and tax` and `pool candidate` to fail because a calm-VIX filter exits puts once a crash lifts the 21-day mean VIX.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-BXMD` bought and held.
- The net Sharpe ratio is at or below that of equal shares of `CBOE-BXMD` and `CBOE-PPUT`.
- On the days when the rule holds `CBOE-PPUT`, `CBOE-PPUT` returns no more than `CBOE-BXMD` on average.
- On the days when the rule holds `CBOE-BXMD`, `CBOE-BXMD` returns no more than `CBOE-PPUT` on average.

## The test

`uv run python scripts/backtest.py option-side-credit-spread-calm-vix --family`, on 2026-12-29. It ran on daily bars from 1990-07-05 to 2026-12-28 (9,182 periods, 438 months). It charges each index's roll cost and spread and reads `BAA10Y` and `VIXCLS` only as known after FRED posts them (`Store.as_of`). It is Trial 2 of the `option-side-credit-spread` family; Trial 1 was rerun in the same call so both records count 2 trials. Nothing in the rule changed after the thesis was committed.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The `candidate` label reflects the long upward drift of the S&P 500 embedded in both indices: the deflated Sharpe ratio is 0.999 against 0.95 over 2 trials, and the maximum drawdown of 40.7% is under the 50% cap. Every test of whether timing adds value over simply holding `CBOE-BXMD` fails:

- **Excess after costs and tax:** fails. Monthly Sharpe ratio over bills trails `CBOE-BXMD` by −0.0242 (one-sided p = 0.8178 over 438 months; mean daily excess −0.000054).
- **Pool candidate:** fails. Null p = 0.290 against 0.05 (71.1st percentile of exposure-matched random timing), with in-market return +0.031% versus +0.031% for `CBOE-BXMD` and in-market PSR 1.000.
- **StepM:** fails (does not reject zero alpha at a 10% family-wise error rate).
- **Factors:** Fama–French five-factor plus momentum alpha is −0.5% ± 0.7% a year ($R^2 = 92.8\%$, market beta 0.83).
- **Trading speed:** passes. Costs take 2% of pre-cost Sharpe across 259 switches (7.1 a year).

All figures below are net of costs and before UK tax over 1990-07-05 to 2026-12-28. The first two columns come from the harness record; the last two compute `CBOE-PPUT` (net of its 1.1 bp/month roll cost) and a daily-rebalanced 50/50 split on the same dates for comparison with Trial 1.

| 1990 to 2026 | The rule | `CBOE-BXMD` (B&H) | `CBOE-PPUT` alone | Equal shares (50/50) |
| --- | --- | --- | --- | --- |
| Total | +2,899.5% | +3,024.2% | +1,276.5% | +2,049.3% |
| Return a year | +9.8% | +9.9% | +7.5% | +8.8% |
| Volatility | 15.2% | 15.4% | 13.4% | 13.8% |
| Max drawdown | −40.7% | −47.1% | −42.1% | −44.0% |
| Sharpe (harness) | +0.56 | +0.57 | — | — |
| Sharpe (daily excess, √252) | +0.511 | +0.514 | +0.401 | +0.483 |

**Did the thesis hold? No.** One of the four pre-registered refutation tests failed outright, and the put-day advantage was essentially zero:

| Test fixed in the thesis | Result |
| --- | --- |
| Net Sharpe above `CBOE-BXMD` bought and held | **No** (+0.56 against +0.57 in the harness; +0.511 against +0.514 raw) |
| Net Sharpe above equal shares of both indices | Yes (+0.511 against +0.483), because holding `CBOE-BXMD` 80% of the time beats 50/50 |
| `CBOE-PPUT` returned more on the days the rule held it | Barely: +0.03 bp/day over 1,853 days (+0.25 vs +0.21 bp/day) |
| `CBOE-BXMD` returned more on the days the rule held it | Yes: +1.27 bp/day over 7,329 days (+5.30 vs +4.03 bp/day) |

**Why the calm-VIX filter failed.** The counter-mechanism stated in the thesis played out directly. The rule held `CBOE-PPUT` on 1,853 of 9,182 days (20.2%, inside the 10% to 25% expected). Conditioning on calm VIX did remove Trial 1's −0.5 bp/day drag on put-held days, lifting the put-day spread to +0.03 bp/day, and it trimmed maximum drawdown from −47.1% to −40.7%. However, whenever a crash lifted the 21-day average VIX above its 126-day average, the rule exited `CBOE-PPUT` and moved back into `CBOE-BXMD` before the deepest losses:

| Span | The rule | `CBOE-BXMD` | `CBOE-PPUT` | Equal shares | Days in `CBOE-PPUT` |
| --- | --- | --- | --- | --- | --- |
| Sep 2000 to Oct 2002 | −34.8% | −39.6% | −35.2% | −37.3% | 18% |
| Sep to Nov 2008 | −34.5% | −38.1% | −16.5% | −27.6% | 21% |
| Mar to Dec 2009 rebound | +54.2% | +67.1% | +36.8% | +51.3% | 16% |
| Feb to Mar 2020 | −32.3% | −32.3% | −11.8% | −22.2% | 0% |
| Jan to Oct 2022 | −16.1% | −21.8% | −21.4% | −21.5% | 26% |

In February–March 2020, VIX jumped above its 126-day mean immediately, leaving the rule 0% in puts and taking the full −32.3% fall of `CBOE-BXMD`. In September–November 2008, it held puts on only 21% of days and lost −34.5% against Trial 1's −16.5%. Across the calm-VIX credit-widening days that remained, puts merely broke even against sold calls before switch costs and taxes.

**Family update.** Rerunning Trial 1 (`option-side-credit-spread`) over 2 trials through 2026-12-28 leaves its verdict `candidate` (DSR 1.000 over 2 trials, StepM passes, Sharpe +0.55, max drawdown −39.9%, excess after costs and tax fails at p = 0.8240, pool candidate fails at p = 0.200). Across both trials, neither an unconditional credit-spread filter nor a calm-VIX credit-spread filter beats passive exposure after costs and tax.

## What it did without

- **Strike-specific put pricing.** `VIXCLS` averages implied volatility across strikes, whereas `CBOE-PPUT` buys a one-month 95% put. Direct 95%-put implied volatility (`spx-option-quotes-by-strike` under `wanted`) would measure put richness more accurately, though the core tension—exiting puts when volatility rises during a crash—would remain.
- **Pre-2008 option quotes.** As in Trial 1, the harness applies a single roll cost estimated from 2008–2026 quotes (`spx-option-quotes-before-2008` under `wanted`).
- **Pre-1990 sample.** `VIXCLS` begins in January 1990, shortening the sample by four years relative to Trial 1 (missing the 1987 crash).

## Literature issues opened

None. Merton (1974) is already tracked in open issue `#3898`, and Carr and Wu (2009) and Welch and Goyal (2008) already have literature reviews in `docs/literature/`.
