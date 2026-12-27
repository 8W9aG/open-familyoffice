# Monthly commodity trend and gold on VIX spikes, equal weights

Draw `draw-1205005133`: a revise draw for `commodities-daily-trend-vix-equal`, a daily-horizon draw in the commodities market. This thesis was committed before any test.

`commodities-daily-trend-vix-equal` was rejected, and its thesis did not hold. Its Sharpe ratio over cash was +0.12, lower than the +0.25 of its trend sleeve alone. Its write-up gives two causes. First, costs took 49% of its Sharpe ratio before costs: its trend sleeve, `commodity-etf-trend-filter`, checks Faber's filter each day, so it trades each time a price crosses its 210-day mean. Second, the VIX sleeve gave 47% of the risk for 28% of the return. The write-up proposed the change that this revision makes: "A portfolio with a monthly trend sleeve would act at the daily horizon of the VIX sleeve but trade much less."

This revision changes one thing: the trend sleeve. It replaces `commodity-etf-trend-filter` with `time-series-momentum-long-commodities`, a trend rule on the same five ETFs that acts once a month. It keeps `gold-vix-safe-haven` and the equal weights.

## In brief

- **Claim:** A monthly trend sleeve in place of a daily one lets the commodity trend and gold-on-VIX mix pay less in costs and earn more over cash.
- **Rule:** Hold `time-series-momentum-long-commodities` and `gold-vix-safe-haven` at half of the capital each, with daily rebalancing; idle cash earns bills.
- **Result:** Sharpe +0.08 against buy and hold's +0.29 from 2004 to 2026, with a drawdown of 35% against 56%; rejected.

## The claim

An equal-weight portfolio of `time-series-momentum-long-commodities` and `gold-vix-safe-haven` has a higher net Sharpe ratio over cash than `commodities-daily-trend-vix-equal`, because its trend sleeve pays much less in costs for about the same Sharpe ratio.

## The mechanism

- **The same trend, traded less.** Both trend sleeves hold `DBA`, `DBB`, `DBE`, `GLD` and `SLV` long while their trend is up, and bills while it is down. In their own records, both have a Sharpe ratio over cash of about +0.25 a year. But costs take 40% of the daily filter's Sharpe ratio before costs, and 10% of the monthly rule's. The monthly rule turns over 0.8% of its book a day on average, against 3.1% for the daily filter. So the portfolio keeps the trend and pays less for it.
- **The hedge stays.** The VIX sleeve holds `GLD` in equity stress (Baur and Lucey 2010). In the parent run it earned in 2008, 2011, 2018 and 2023, when the daily trend filter lost. A monthly trend rule reacts more slowly to a reversal than a daily one, so it should lose more in a sharp fall, and the hedge has more to do.
- **Fixed weights read no variance.** The VIX sleeve is in bills about 89% of the time, so a windowed weighting would give it weight 0 or nearly all of the capital. Equal fixed halves can't do that (DeMiguel, Garlappi and Uppal 2009).

Who loses: as in the parent, holders of a commodity book that is not hedged against a sudden fall, and holders of gold through slow declines with no stress. The change itself takes no edge from anyone: it only pays less to market makers.

## The sources

- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? *Review of Financial Studies* 22(5), 1915–1953 (`docs/literature/optimal-versus-naive-diversification.md`). The reason for the fixed weights. It gives no rule for these sleeves, so the spec has no `source`, and the backtest has no split at a source's date.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. The source of the new trend sleeve, in `registry/strategies/time-series-momentum-long-commodities.md`.
- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? The source of the VIX sleeve, in `registry/strategies/gold-vix-safe-haven.md`.
- `commodities-daily-trend-vix-equal`'s run, from 2004-11-19 to 2026-12-02: Sharpe ratio over cash +0.12, raw +0.35, drawdown −29.5%, costs 49% of the Sharpe ratio before costs.

**A selection to declare.** I chose the new trend sleeve with its result known: in its own record, a Sharpe ratio over cash of +0.26 from 2005 to 2026, a drawdown of 38%, and costs of 10% of its Sharpe ratio before costs (rejected). It is one of several monthly rules on these five ETFs in the registry. I chose it because it is the closest to Faber's filter: a long-only rule per ticker, with bills when the trend is down. `commodities-etf-momentum` ranks the five and holds two, and `commodities-breakeven-trend` reads inflation, not prices. So this test is not out of sample.

## The exact rule

- Holdings: `time-series-momentum-long-commodities` (at each month's start, long each of `GLD`, `SLV`, `DBA`, `DBB` and `DBE` whose 252-weekday return is above 0, weighted by 1/σ over 63 bars, capped at 25% each, the rest in bills) and `gold-vix-safe-haven` (each day, long `GLD` while the z-score of FRED `VIXCLS` over 252 days is above 1, otherwise bills), each with the parameters of its registered spec.
- Weighting: `equal`, so each strategy has a share of 1/2. There is no window.
- Horizon: daily, the finest horizon of the two holdings.
- Venue and tax: Interactive Brokers US stocks (`ibkr-us-stocks`), UK tax regime, `DTB3` risk-free rate. Orders of the two sleeves on `GLD` net out before costs.
- Benchmarks: the harness's buy-and-hold of the tickers, cash (`DTB3`), and each strategy alone.

## The result expected, and what refutes it

Expected: a net Sharpe ratio over cash between +0.15 and +0.25, above the parent's +0.12; costs below a third of the Sharpe ratio before costs, so `trading speed` may pass (the VIX sleeve alone still pays 58%, so it may not); annual volatility between 6% and 9%; and a maximum drawdown between −20% and −35%. The VIX sleeve's share of the risk stays near half, because this revision does not change it. The verdict will be `rejected`: the DSR is unlikely to pass with a mean excess this small.

Refuted if the portfolio's net Sharpe ratio over cash is not above +0.12, the parent's, or if costs do not take a smaller share of the Sharpe ratio before costs than the parent's 49%.

## The result

The test: `scripts/backtest_portfolios.py --only commodities-daily-tsmom-vix-equal`, which runs `portfolios.evaluate_portfolio` on Yahoo Finance daily bars of `DBA`, `DBB`, `DBE`, `GLD` and `SLV`, with FRED `VIXCLS` and `DTB3`, from 2004-11-19 to 2026-12-04 (5,545 daily periods, 22.0 years). Idle cash earns `DTB3`. Fills pay Interactive Brokers US stock costs and the quoted spreads, and the returns are before UK tax. The harness's benchmark is buy-and-hold of the five tickers, which is `GLD` alone until the other four start trading.

**Verdict label: rejected.** The look-ahead oracle and position (34.6% mean gross exposure) passed. The **deflated Sharpe ratio** failed (**DSR 0.614** against 0.95, over 1 trial). **StepM** does not reject zero alpha at a family-wise error of 10%. **Excess after costs and tax** failed: the mean excess over the benchmark is **−0.000347** a period. Warnings: `trading speed` failed, because costs take **51%** of the Sharpe ratio before costs; a lower tail exponent of 1.84 ± 0.11 (#455). The run covers the financial crisis and the Covid crash, but not LTCM and Russia (#557).

| Net, 2004-11-19 to 2026-12-04 | Total | A year | Volatility | Raw Sharpe | Sharpe over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| **`commodities-daily-tsmom-vix-equal`** | **+55.1%** | **+2.0%** | **8.5%** | **+0.28** | **+0.06** | **−30.1%** |
| `commodities-daily-trend-vix-equal` (the parent, to 2026-12-02) | +73.2% | +2.5% | 8.1% | +0.35 | +0.12 | −29.5% |
| `time-series-momentum-long-commodities` alone | +147.0% | +4.2% | 11.5% | +0.41 | +0.26 | −38.2% |
| `gold-vix-safe-haven` alone | +27.1% | +1.1% | 9.9% | +0.16 | −0.03 | −27.0% |
| Buy-and-hold of the five tickers | +681.6% | +9.8% | 18.3% | +0.60 | +0.50 | −45.6% |
| Cash (`DTB3`) | +49.6% | +1.8% | 0.2% | — | — | 0.0% |

I computed the rows from the evaluation record: the portfolio's daily net returns, each holding's returns alone on the same days, the benchmark and the bill rate. The Sharpe ratios are annualised with √252. The parent's row is from its own record.

By calendar year:

| Year | Portfolio | Monthly trend alone | VIX sleeve alone | Buy-and-hold | Cash |
| --- | --- | --- | --- | --- | --- |
| 2005 | +1.7% | +3.8% | −1.1% | +17.8% | +3.2% |
| 2006 | −2.8% | +9.3% | −13.5% | +22.5% | +4.9% |
| 2007 | +10.0% | +8.9% | +10.1% | +30.5% | +4.6% |
| 2008 | −3.4% | −15.0% | +11.5% | +4.9% | +1.5% |
| 2009 | +4.3% | +11.5% | −1.5% | +24.0% | +0.2% |
| 2010 | +6.1% | +22.1% | −3.8% | +29.3% | +0.1% |
| 2011 | +0.5% | −5.3% | +6.9% | +9.6% | +0.1% |
| 2012 | −3.3% | −5.4% | +0.1% | +6.6% | +0.1% |
| 2013 | −5.9% | +2.1% | −12.2% | −28.3% | +0.1% |
| 2014 | −7.9% | −8.7% | −7.0% | −2.2% | +0.0% |
| 2015 | −1.4% | −5.4% | +0.2% | −10.7% | +0.1% |
| 2016 | +2.3% | −5.2% | +5.3% | +8.0% | +0.3% |
| 2017 | +3.7% | +7.0% | +0.3% | +12.8% | +0.9% |
| 2018 | −2.7% | −6.3% | +4.9% | −1.9% | +2.0% |
| 2019 | +4.2% | +8.1% | +0.7% | +17.9% | +2.1% |
| 2020 | +7.0% | +15.9% | +3.1% | +24.8% | +0.4% |
| 2021 | +3.1% | +12.1% | −0.8% | −4.1% | +0.0% |
| 2022 | −1.7% | +0.3% | −2.9% | −0.8% | +2.0% |
| 2023 | −0.8% | −5.3% | +5.2% | +12.7% | +5.2% |
| 2024 | +11.9% | +17.0% | +7.7% | +26.7% | +5.2% |
| 2025 | +24.2% | +34.9% | +18.7% | +63.7% | +4.2% |
| 2026 (to 4 December) | −0.4% | +9.0% | −2.5% | −12.5% | +3.6% |

The two sleeves' daily net returns have a correlation of +0.33, against +0.23 in the parent.

**Did the thesis hold? No.** It set two refutations, and both happened:

- The portfolio's Sharpe ratio over cash (+0.06) is lower than the parent's (+0.12), not higher.
- Costs take 51% of its Sharpe ratio before costs, more than the parent's 49%, not less.

The sleeve did what the thesis expected of it alone: over the same days, the monthly trend rule has a Sharpe ratio over cash of +0.26, about that of the daily filter, and its turnover is a quarter of the daily filter's. But in the portfolio it did not trade monthly. The harness acts at the finest horizon of the holdings, and at each time it acts, `portfolios.combined` asks each sleeve for its targets again (#2068). So in this daily portfolio, the monthly rule computes its 252-day trend and 63-day inverse-volatility weights each day, and its share of the book goes back to them each day. The evidence:

- The portfolio's turnover is 4.3% of its book a day. Its two sleeves alone turn over 0.8% and 5.1%, a mean of 2.9%.
- Its mean daily return is 0.93 × 10⁻⁴, against 1.26 × 10⁻⁴ for half of each sleeve's mean alone. The gap, about 0.8% a year, is a quarter of the sleeves' return. In the parent, whose two sleeves are both daily, the same gap was 0.07 × 10⁻⁴.

So this run tested a daily inverse-volatility trend rule beside the VIX sleeve, not the monthly one. The tick does the same (`tick.act_portfolio`), so a paper trade of this spec would trade the same way. The thesis's mechanism was not tested, and the spec as it is written is rejected.

The hedge acted as in the parent. In 2008 the VIX sleeve earned +11.5% when the monthly trend lost −15.0%, more than the daily filter lost (−2.8%), as the thesis expected of a slower rule. In 2011, 2016, 2018 and 2023 the VIX sleeve also earned when the trend lost. It still lost in 2006 and 2013. There is no `source` in the spec, so the harness has no `after the source` check.

## What it did without

- **A sleeve that keeps its own horizon.** The harness can't hold a slower sleeve's book between its due times in a faster portfolio (#2068). With that fix, this spec should be run again as a new trial of the same family.
- **An out-of-sample choice of sleeve.** I chose the monthly trend rule knowing its result on this sample.
- **The DB funds before 2007.** `DBA`, `DBB` and `DBE` start on 2007-01-05, so before that the trend sleeve holds only `GLD` and `SLV`.

## Literature issues opened

None. DeMiguel, Garlappi and Uppal (2009) is in `docs/literature/optimal-versus-naive-diversification.md`. Moskowitz, Ooi and Pedersen (2012) and Baur and Lucey (2010) are cited by the sleeves' own write-ups. Harness issue opened: #2068.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.02 to +0.06, the maximum drawdown from 33% to 36%, and the turnover from 4.26% to 3.15% a period. The verdict stays "rejected". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Note, 2026-12-20: each member's book drifts between its decisions

Before 2026-12-20, the portfolio rebalanced each member to its last target weights each time the portfolio acted, also between the member's own decisions (#2068). Now the member's book drifts with its tickers' prices between its decisions, as it does when the member runs alone. On the rerun at the same date, the Sharpe ratio goes from +0.06 to +0.09, the maximum drawdown from 36% to 35%, and the turnover from 3.15% to 3.02% a period. The verdict stays "rejected". The line "Result" above gives the new numbers.

## Rerun with a registered spread (2026-12-27, #4485)

This portfolio holds, through its members, `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.21% | +2.23% |
| Sharpe ratio, net | +0.081 | +0.084 |
| Maximum drawdown | -35.0% | -35.0% |
| Costs, of capital | 40.7% | 39.9% |
| Deflated Sharpe ratio | 0.648 | 0.653 |

The verdict does not change.
