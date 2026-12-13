# Four monthly futures rules of four sources, inverse-volatility weights

Draw `draw-1213065207`: an explore draw for a monthly portfolio in the futures market, with `inverse_volatility` weighting suggested. The draw also suggested four strategies. Of these, only `commodity-open-interest-growth` (quarterly, commodity ETFs) and `metals-pre-announcement` (hourly) touch commodities, and neither is a monthly futures rule. An hourly member would make the whole portfolio hourly, on Yahoo's 730 days of hourly bars. So I use the suggested weighting and choose the members from the monthly futures rules, as the draw's market and horizon say. This thesis is committed before any test.

## In brief

- **Claim:** Trend, seasonality, volatility timing and an equity risk gate in futures earn at different times, so inverse-volatility weights on the four beat the best alone.
- **Rule:** Hold four monthly futures rules, each weighted by the inverse of its last 252 days' volatility, set again each month.
- **Result:** Sharpe +0.27 against buy and hold's +0.32 from 1997 to 2026, with a drawdown of 25% against 88%; rejected.

## The claim

Inverse-volatility weights over four monthly futures strategies, each of which earns from a different source, give a higher net Sharpe ratio over cash than the best of the four alone, on the days that they share:

- `time-series-momentum-futures-slots`: **trend.** Long-only twelve-month time-series momentum in eight CME futures (`ES`, `NQ`, `ZN`, `ZB`, `6E`, `GC`, `HG`, `ZC`), in fixed slots of 1/8, bills in an empty slot.
- `commodity-futures-same-season-broad`: **seasonality.** Long the four and short the four of sixteen commodity futures with the highest and lowest returns over the next three months in the past five years. It is market neutral in commodities.
- `volatility-managed-softs-metals`: **volatility timing.** A long basket of softs, platinum and micro gold, scaled to 15% volatility over the last 21 days, at a gross of at most 2.
- `es-gold-platinum`: **an equity risk gate.** `ES` long while the gold-to-platinum ratio is above its three-year mean, bills otherwise.

## The mechanism

- **Four sources, four sets of losers.** Trend earns from investors who under-react to news, then over-react (Moskowitz, Ooi and Pedersen 2012). Seasonality earns from the yearly cycle of hedging and storage demand in commodities (Keloharju, Linnainmaa and Nyberg 2016). Volatility timing earns because a month of high variance predicts more variance but not more return, so the holder of a fixed exposure through a shock takes risk at a low price (Moreira and Muir 2017). The gold-platinum gate holds stocks when crash risk is priced high, so that it is paid the larger premium (Huang and Kilic 2019). These are different trades, on mostly different contracts: only `GC` (with `MGC`) and `ES` appear in two members.
- **Low correlation lets the weights diversify.** When the four sleeves' returns have low correlation, a mix has less volatility than the mean of the sleeves' volatilities, but about their mean return. So its Sharpe ratio can pass the best sleeve's, if the sleeves' Sharpe ratios are not far apart.
- **Inverse volatility, not equal weights.** The sleeves' volatilities are far apart: the seasonal sleeve is market neutral, the slots sleeve is often in part bills, and the volatility-managed sleeve can run at a gross of 2. Equal weights would let the volatility-managed and `ES` sleeves set the risk of the mix. Inverse volatility gives each sleeve about the same risk. It reads no correlations, so it has fewer estimates to get wrong than minimum variance (DeMiguel, Garlappi and Uppal 2009). The window is 252 daily bars, one year, so that a short shock does not move the weights much.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (`docs/literature/time-series-momentum.md`).
- Keloharju, M., Linnainmaa, J. T. and Nyberg, P. (2016). Return seasonalities. *Journal of Finance* 71(4) (#1651).
- Moreira, A. and Muir, T. (2017). Volatility-managed portfolios. *Journal of Finance* 72(4) (`docs/literature/volatility-managed-portfolios.md`).
- Huang, D. and Kilic, M. (2019). Gold, platinum, and expected stock returns. *Journal of Financial Economics* 132(3), 50–75 (#2216).
- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification (`docs/literature/optimal-versus-naive-diversification.md`). The reason for a weighting that reads no correlations.

Each source gives the rule of one member, and each member's spec splits its own backtest at its source's date. No source gives a rule for this mix, so the portfolio's spec has no `source`, and its backtest has no split.

## What the dependency graph says

No member names an edge in `edges`, and this portfolio rests on none. Its claim is about how the four sleeves' returns move together, not about one series that predicts a ticker. So the graph neither supports nor refutes it.

## A selection to declare

The registry has 12 monthly strategies that trade futures. Four are long-only trend books on the same eight contracts (`-long`, `-slots`, `-slow`, `-vote`), which hold almost one series, so I take one: `-slots`, the one with the fewest trades. Three are seasonal books, and I take the broadest, `-broad`, with equal weights; its inverse-volatility twin weights inside the book, which this portfolio does at the level above. `commodity-futures-same-month` is the other seasonal book. `volatility-managed-softs-platinum` is the same basket as `-softs-metals` without `MGC`, so I take one. `time-series-momentum` holds ETFs, a currency and Bitcoin as well as `GC` and `CL`, and an earlier portfolio (`futures-monthly-trend-sides-equal`) already tested it with the slots sleeve. That leaves `es-gold-platinum` as the only equity-timing rule.

I know each member's recorded result on its own sample: the slots sleeve is `rejected` (Sharpe over cash about +0.35 from 2001 to 2026), the seasonal sleeve `rejected` (Sharpe −0.01 over bills from 2005), the volatility-managed sleeve `rejected` (Sharpe +0.30 from 1998), and the gold-platinum gate `candidate` (Sharpe +0.33 from 2003). I chose the members by their source of return, not by these results, and I did not compute their correlations before this thesis. The test is not out of sample.

## The exact rule

- Holdings: `time-series-momentum-futures-slots`, `commodity-futures-same-season-broad`, `volatility-managed-softs-metals` and `es-gold-platinum`, each with the parameters of its registered spec.
- Weighting: `inverse_volatility`, each sleeve weighted by 1/σ of its last 252 daily book returns, read only from closes up to now. A sleeve with no spread yet, as before its first trade, gets weight 0.
- Horizon: `monthly`, the horizon of every holding.
- Venue and tax: the harness's default venue and the UK tax regime, with `DTB3` as the risk-free rate. Orders on a contract that two sleeves hold net out before costs.
- Benchmarks: the harness's buy-and-hold of the tickers, cash (`DTB3`), and each strategy alone.

## The result expected, and what refutes it

Expected: pairwise correlations of the sleeves' daily net returns between −0.2 and +0.4, with the highest between the slots sleeve and the gold-platinum gate, which both hold `ES`. Annual volatility between 4% and 8%, because the seasonal sleeve, with the lowest volatility, takes the largest weight. A net Sharpe ratio over cash between +0.30 and +0.50 from 2006, when every sleeve trades, and a maximum drawdown smaller than that of each long-only sleeve alone. I expect the verdict `rejected` or `candidate`, as the excess over buy-and-hold of the tickers is likely below 0.

Refuted if, from the first day on which all four sleeves trade, the portfolio's net Sharpe ratio over cash is not higher than that of the best sleeve alone on the same days. The mechanism is refuted if the mean pairwise correlation of the sleeves' daily net returns is above +0.5, because then the four sources do not earn at different times.

## The result

The test: `scripts/backtest_portfolios.py --only futures-monthly-four-sources-invvol --pull`, once, in its own scratch store, so the ledger counts 1 trial. It runs `portfolios.evaluate_portfolio` and wrote the record `backtests/portfolios/futures-monthly-four-sources-invvol.json`. The data is Yahoo's continuous front-month series of the 22 futures (`ES`, `NQ`, `ZN`, `ZB`, `6E`, `GC`, `HG`, `ZC`, `CL`, `NG`, `HO`, `SI`, `PL`, `ZW`, `ZS`, `LE`, `HE`, `KC`, `SB`, `CT`, `CC`, `MGC`), with FRED `DTB3`, from 1997-10-30 to 2026-12-11 (7,355 daily periods, 29.1 years). Idle cash earns `DTB3`. Fills pay the harness's default costs (`ibkr-us-stocks`) and the estimated spreads. The run is before tax, because the seasonal sleeve holds shorts, which the UK tax rules here don't cover. The harness's benchmark is buy-and-hold of the tickers.

**Verdict label: candidate.** The look-ahead oracle, position (67.5% mean gross exposure), the **deflated Sharpe ratio** (**DSR 0.995** against 0.95, over 1 trial) and **StepM** (it rejects zero alpha at a family-wise error of 10%) passed. **Excess after costs and tax** failed: the mean excess over buy-and-hold is **−0.000258** a period. It is not a pool candidate (null p = 0.994). Warnings: `trading speed`, because costs take **34%** of the Sharpe ratio before costs, just over Carver's limit of a third; unadjusted futures rolls in all 22 contracts (#464); the default borrow fee for the seasonal shorts (#554); a lower tail exponent of 2.43 ± 0.13 (#455). The run covers LTCM and Russia, the financial crisis and the Covid crash (#557).

**The sleeves start on different days.** The volatility-managed sleeve first trades on 1998-01-05, the slots sleeve on 2001-09-05, the gold-platinum gate on 2003-10-02 and the seasonal sleeve on 2005-02-02. Before a sleeve trades, its book is bills, with no spread, so it gets weight 0. The thesis is about the days that all four share, from 2005-02-02, so I give both spans.

| Net | Total | A year | Volatility | Raw Sharpe | Sharpe over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| **Full run, 1997-10-30 to 2026-12-11** | | | | | | |
| **`futures-monthly-four-sources-invvol`** | **+407.9%** | **+5.7%** | **7.8%** | **+0.75** | **+0.47** | **−22.6%** |
| `time-series-momentum-futures-slots` alone | +335.0% | +5.2% | 6.4% | +0.82 | +0.48 | −15.7% |
| `volatility-managed-softs-metals` alone | +474.2% | +6.2% | 17.5% | +0.43 | +0.30 | −66.7% |
| `es-gold-platinum` alone | +382.0% | +5.5% | 14.9% | +0.44 | +0.29 | −56.8% |
| `commodity-futures-same-season-broad` alone | +65.4% | +1.7% | 11.7% | +0.21 | +0.02 | −38.2% |
| Buy-and-hold of the tickers | +456.9% | +6.1% | 35.3% | +0.35 | +0.29 | −89.4% |
| Cash (`DTB3`) | +89.5% | +2.2% | — | — | — | 0.0% |
| **All four trade, 2005-02-02 to 2026-12-11** | | | | | | |
| **`futures-monthly-four-sources-invvol`** | **+224.8%** | **+5.5%** | **7.2%** | **+0.79** | **+0.53** | **−14.4%** |
| `time-series-momentum-futures-slots` alone | +203.9% | +5.2% | 7.0% | +0.76 | +0.50 | −15.7% |
| `es-gold-platinum` alone | +266.6% | +6.1% | 17.2% | +0.43 | +0.33 | −56.8% |
| `volatility-managed-softs-metals` alone | +226.2% | +5.6% | 17.9% | +0.39 | +0.29 | −66.7% |
| `commodity-futures-same-season-broad` alone | +30.0% | +1.2% | 13.5% | +0.16 | +0.02 | −38.2% |
| Buy-and-hold of the tickers | +109.1% | +3.4% | 36.2% | +0.28 | +0.23 | −89.4% |
| Cash (`DTB3`) | +49.0% | +1.8% | — | — | — | 0.0% |

I computed the rows from the record: its daily net returns, each holding's returns alone on the same days, the benchmark and the bill rate. The Sharpe ratios are annualised with √252, and "a year" divides by 252 periods a year. The record's own Sharpe ratio over cash for the full run is +0.47 (`strategy, net`), the same as mine. To three places, from 2005-02-02, the Sharpe ratios over cash are +0.533 for the portfolio and +0.500 for the slots sleeve.

The buy-and-hold benchmark is not a fair yardstick here. It holds 22 front-month series with unadjusted rolls, so each roll is a price jump that no one could trade (#464). Its drawdown of −89.4% and its +146.4% in 2025 come mostly from such jumps and from the 2024–2025 cocoa price, not from a book that anyone could hold.

The daily net returns' correlations, from 2005-02-02:

| | Seasonal | Gold-platinum | Slots | Volatility-managed |
| --- | --- | --- | --- | --- |
| Seasonal | 1.00 | +0.02 | +0.08 | +0.03 |
| Gold-platinum | +0.02 | 1.00 | +0.44 | +0.19 |
| Slots | +0.08 | +0.44 | 1.00 | +0.36 |
| Volatility-managed | +0.03 | +0.19 | +0.36 | 1.00 |

The mean pairwise correlation is +0.19. The record's mean weights over the full run are 0.45 for the slots sleeve, 0.25 for the volatility-managed sleeve, 0.18 for the seasonal sleeve and 0.12 for the gold-platinum gate. The harness's contribution metrics give the slots sleeve 38% of the mean return, the volatility-managed sleeve 34%, the gold-platinum gate 19% and the seasonal sleeve 8%.

By calendar year, net:

| Year | Portfolio | Slots | Volatility-managed | Gold-platinum | Seasonal | Cash |
| --- | --- | --- | --- | --- | --- | --- |
| 2005 (from 2 February) | +9.5% | +9.0% | +31.0% | −0.2% | +0.9% | +3.0% |
| 2006 | +13.4% | +20.5% | +7.1% | +14.9% | +0.7% | +4.9% |
| 2007 | +15.7% | +13.0% | +19.6% | +11.0% | +17.7% | +4.6% |
| 2008 | +0.6% | −3.8% | +22.8% | −38.1% | +13.0% | +1.5% |
| 2009 | +7.2% | +4.2% | +22.1% | −1.5% | +3.6% | +0.2% |
| 2010 | +18.3% | +13.0% | +19.2% | +24.5% | +23.9% | +0.1% |
| 2011 | −8.9% | −4.6% | −27.7% | −1.7% | −7.8% | +0.1% |
| 2012 | +0.6% | +1.0% | −6.7% | +12.3% | +1.9% | +0.1% |
| 2013 | +2.4% | +2.2% | −19.2% | +14.5% | −5.3% | +0.1% |
| 2014 | +2.2% | +2.3% | +2.9% | +0.0% | +1.1% | +0.0% |
| 2015 | −2.3% | −0.5% | −13.5% | −0.8% | −5.3% | +0.1% |
| 2016 | −1.8% | −5.8% | −2.0% | +8.6% | −2.5% | +0.3% |
| 2017 | +10.4% | +11.1% | −7.1% | +19.9% | +8.3% | +0.9% |
| 2018 | +1.3% | −4.0% | −10.3% | −6.0% | +26.6% | +2.0% |
| 2019 | +12.0% | +8.2% | +25.5% | +30.1% | +1.4% | +2.1% |
| 2020 | +3.8% | +12.4% | +3.2% | +13.3% | −26.2% | +0.4% |
| 2021 | +13.8% | +8.9% | +10.4% | +11.6% | +15.4% | +0.0% |
| 2022 | −2.7% | −2.4% | −4.0% | −14.4% | −0.5% | +2.0% |
| 2023 | +9.8% | +9.2% | +22.5% | +19.6% | −3.3% | +5.2% |
| 2024 | +19.7% | +8.7% | +66.7% | +27.8% | +17.3% | +5.2% |
| 2025 | +7.8% | +16.7% | +12.6% | +18.8% | −15.9% | +4.2% |
| 2026 (to 11 December) | −5.5% | +0.3% | −12.9% | −3.0% | −19.5% | +3.7% |

**Did the thesis hold? Yes, by a small margin.** From 2005-02-02, when all four sleeves trade, the portfolio's Sharpe ratio over cash is +0.53, against +0.50 for the best sleeve alone, `time-series-momentum-futures-slots`, on the same days. Its drawdown, −14.4%, is smaller than that of every sleeve. The mechanism held too: the mean pairwise correlation is +0.19, far below the +0.5 that would refute it, and the seasonal sleeve has almost no correlation with any other. In 2008 the volatility-managed and seasonal sleeves earned +22.8% and +13.0% while the gold-platinum gate lost 38.1%, and the portfolio ended the year at +0.6%.

But the margin is small, and it is in sample: 0.03 of Sharpe ratio, on members whose results I knew. Over the full run the slots sleeve alone (+0.48) is a little above the portfolio (+0.47), because from 1998 to 2001 the portfolio held only the volatility-managed sleeve, which lost 16.1% in 2001. The seasonal sleeve earned almost nothing over bills, so it added diversification but little return. The portfolio may beat its best sleeve only because the slots sleeve has the lowest volatility and so takes the largest weight.

Of the other expectations: the correlations held for five of the six pairs, from +0.02 to +0.36; the sixth, +0.44, is just above the +0.4 expected. It is the slots sleeve with the gold-platinum gate, as expected, since both hold `ES`. The volatility held (7.2%, between 4% and 8%). The Sharpe ratio held (+0.53, a little above the +0.30 to +0.50 expected). The drawdown held. The weights did not go as expected: the seasonal sleeve's volatility is 13.5%, not the lowest, so it took a mean weight of 0.18, and the slots sleeve took the largest, 0.45. There is no `source` in the spec, so the harness has no `after the source` check.

**What the portfolio had to do without.** Yahoo's continuous front months with unadjusted rolls, in every sleeve and in the benchmark (#464). Spreads estimated from each bar's range for most contracts. A sample in which the sleeves share only 21.9 years. Norgate's back-adjusted futures would remove the roll jumps and lengthen the shared sample; it is under `wanted` in the spec.

**Literature issues.** None opened. Moskowitz, Ooi and Pedersen (2012), Moreira and Muir (2017) and DeMiguel, Garlappi and Uppal (2009) have pages in `docs/literature/`, and Keloharju, Linnainmaa and Nyberg (2016) and Huang and Kilic (2019) have issues #1651 and #2216.

## Note, 2026-12-13: protocol version 10

From 2026-12-13 (#2836), the harness back-adjusts Yahoo's continuous futures by ratio at each roll of a stated rule. The gap between two contract months is then no longer a return, and each roll pays two fills on its own bar. On the rerun, the Sharpe ratio is +0.27, against +0.47 before, and the DSR is 0.928, against 0.995. The verdict moves from "candidate" to "rejected". The deflated Sharpe ratio and StepM checks now fail. So the answer above to "Did the thesis hold?" was on the unadjusted prices.
