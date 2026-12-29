# Buy puts while credit spreads widen and the VIX stays calm, else sell calls

Draw `draw-1229203833`: a revise draw for a daily strategy in the options market, revising `option-side-credit-spread` as trial 2 of its family. This thesis is committed before any test.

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
