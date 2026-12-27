# Gold, broad commodities and base metals on three different signals, equal weights, weekly

Draw `draw-1216110535`: an explore draw for a weekly portfolio in the commodities market, with `equal` weighting suggested. This thesis is committed before any test.

## In brief

- **Claim:** Three commodity strategies that hold different parts of the market and leave it on different signals beat each alone in an equal-weight mix.
- **Rule:** Hold `gold-real-yield-shock-exit`, `commodity-etfs-financial-conditions` and `dbb-danish-rate-easing` at a third of the capital each; idle cash earns bills.
- **Result:** Sharpe +0.62 against buy and hold's +0.31 from 2004 to 2026, with a drawdown of 35% against 56%; candidate.

## The claim

An equal-weight portfolio of three commodity strategies has a higher net Sharpe ratio over cash than each strategy alone, and a smaller maximum drawdown than each strategy alone. Each strategy holds a different part of the commodity market, and each leaves it on a different signal:

- `gold-real-yield-shock-exit` (weekly): holds `GLD`, and holds bills only while FRED's 10-year TIPS yield (`DFII10`) is more than 0.5 percentage point above its level 20 daily bars before.
- `commodity-etfs-financial-conditions` (weekly): holds `DBA`, `DBB`, `DBE`, `GLD` and `SLV`, a fifth each, while the Chicago Fed's NFCI fell over its last 4 weekly values, and holds bills when it did not.
- `dbb-danish-rate-easing` (monthly): holds `DBB`, and holds bills while Denmark's three-month interbank rate (`IR3TIB01DKM156N`) is higher than three monthly values before.

Each strategy has a third of the capital at all times (`weighting: equal`). The portfolio's horizon is weekly, the finest of its members' horizons.

## The mechanism

- **Three exits on three different signals.** Each sleeve goes to bills on its own signal: a fast rise in the real yield, a tightening of US financial conditions, and a rise in a European short rate. The three signals agree only part of the time, so the sleeves are rarely in bills together and rarely in the market together. Their book returns should have a correlation below that of their assets.
- **Three different parts of the market.** Gold is a monetary asset, and its correlation with base metals and energy is low. The broad sleeve holds agriculture, energy and metals together. Base metals follow global industrial demand. So a fall in one part, as base metals in 2008 or gold in 2013, hits only a part of the book.
- **Each sleeve's exit cuts its own worst falls.** Each sleeve alone has a smaller drawdown than its asset held (−37.8% against −45.6% for `GLD`, −44.9% against −55.7% for the five ETFs, −31.5% against −60.6% for `DBB`). The falls of the three sleeves come at different times, so their mix should fall less than each.
- **Fixed weights read no variance.** The three sleeves have volatilities of 13% to 18%, so equal weights give approximately equal risk. With three sleeves, an estimated covariance adds error and little information (DeMiguel, Garlappi and Uppal 2009).

Who loses: the holders of commodities who stay in through a real-rate shock, a credit tightening or a rise in funding rates. Those are the times when leveraged and financed holders must sell.

## The sources

- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? *Review of Financial Studies* 22(5), 1915–1953 (`docs/literature/optimal-versus-naive-diversification.md`). This is the reason for the fixed weights. It gives no rule for these sleeves, so the spec has no `source`, and the backtest has no split at a source's date.
- Barsky, Epstein, Lafont-Mueller and Yoo (2021), the source of the gold sleeve, in `registry/strategies/gold-real-yield-shock-exit.md`.
- The broad sleeve rests on no reviewed source (`registry/strategies/commodity-etfs-financial-conditions.md`).
- The base-metals sleeve rests on the dependency graph's edge from `IR3TIB01DKM156N` to `DBB` in the build as of 2020-01-01 (`registry/strategies/dbb-danish-rate-easing.md`).

**A selection to declare.** The draw suggested no weekly commodity strategy. I read the 43 weekly and monthly strategies in the commodities market. No portfolio holds any of these three. I chose one sleeve for each part of the market: gold, the broad basket and base metals. In each part, I chose the strategy with the best recorded verdict. So I chose on known results, and this test is not out of sample. The known results, net, on the same store: `gold-real-yield-shock-exit` is `paper trade` (Sharpe +0.59, drawdown −37.8%, from 2004-11-23), `commodity-etfs-financial-conditions` is `candidate` (Sharpe +0.36, drawdown −44.9%, from 2004-11-23), and `dbb-danish-rate-easing` is `paper trade` (Sharpe +0.44, drawdown −31.5%, from 2007-02-02). I did not choose the four `gold-dollar-trend` revisions, because they hold `GLD` and would put two gold sleeves in the book.

## What the dependency graph says

`docs/tickers/GLD.md`, section 4: the latest build has no usable edge into `GLD`. The base-metals sleeve rests on the edge from `IR3TIB01DKM156N` to `DBB` (lag of three months, negative sign) in the build as of 2020-01-01. That build saw no day after 2019-12-31, so the span from 2020 is out of sample for that sleeve. The portfolio adds no edge of its own, so the spec names no `edges`.

## The exact rule

- Holdings: `gold-real-yield-shock-exit` (`GLD`), `commodity-etfs-financial-conditions` (`DBA`, `DBB`, `DBE`, `GLD`, `SLV`) and `dbb-danish-rate-easing` (`DBB`), each with the parameters of its registered spec.
- Weighting: `equal`, so each strategy has a share of 1/3. There is no window.
- Horizon: weekly, the finest horizon of the three.
- Costs and tax: each sleeve's venue costs, the UK tax regime, the `DTB3` risk-free rate.
- Benchmarks: the harness's buy-and-hold of the tickers, cash (`DTB3`), and each strategy alone.

## The result expected, and what refutes it

Expected: correlations of the sleeves' daily net returns between +0.2 and +0.5, because `GLD` is in two sleeves and `DBB` in two; an annual volatility between 10% and 13%; a maximum drawdown between −25% and −35%; and a net Sharpe ratio over cash between +0.35 and +0.55. The mean of the three sleeves' Sharpe ratios is +0.46. So the portfolio beats the gold sleeve alone only if the diversification is large. I expect the verdict `candidate` or `paper trade`, and I expect the claim to fail on Sharpe against the gold sleeve and to hold on drawdown.

Refuted if the portfolio's net Sharpe ratio over cash is not higher than that of `gold-real-yield-shock-exit` alone in the same run, or if its maximum drawdown is not smaller than that of each sleeve alone.

## The result

The test: `scripts/backtest_portfolios.py --only commodities-weekly-three-sleeves-equal`, once, so the ledger counts 1 trial. It runs `portfolios.evaluate_portfolio` and wrote the record `backtests/portfolios/commodities-weekly-three-sleeves-equal.json`. The store was the local portfolio store, `CACHE/portfolios`, with FRED `IR3TIB01DKM156N` copied in from the base-metals sleeve's own store, because only that sleeve reads it. The data is Yahoo Finance daily bars of `GLD`, `SLV`, `DBA`, `DBB` and `DBE`, and FRED's `DFII10`, `NFCI`, `IR3TIB01DKM156N` and `DTB3`, as known at the time, from 2004-11-19 to 2026-12-15 (5,552 daily periods). The run uses the harness's default costs, the quoted spreads and UK tax.

**Verdict label: paper trade.** The look-ahead oracle, the **deflated Sharpe ratio** (**DSR 0.998** against 0.95, over 1 trial), **StepM** (it rejects zero alpha at a family-wise error of 10%), **excess after costs and tax** (its Sharpe ratio over bills beats the benchmark's, #2948; its mean excess over buy-and-hold is −0.000054 a period), the maximum drawdown (31.3%, under the cap of 50%) and position (69.2% mean gross exposure) passed. It is a pool candidate (exposure-null p = 0.001). One warning does not change the verdict: the lower tail exponent is 2.73 ± 0.16, so kurtosis-based errors may not hold. Costs take 11% of the Sharpe ratio before costs. Turnover is 0.017 a period. The run covers the financial crisis and the Covid crash, but not LTCM and Russia (#557).

**The sleeves start on different days.** In the portfolio, the gold sleeve and the broad sleeve first trade on 2004-11-23, and the base-metals sleeve on 2008-03-04. Before that, its book is bills, with no spread, so it gets weight 0, and the other two sleeves have half of the capital each. So the table gives the full run and the span on which all three trade.

| Net | Total | A year | Volatility | Raw Sharpe | Sharpe over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| **Full run, 2004-11-19 to 2026-12-15** | | | | | | |
| **`commodities-weekly-three-sleeves-equal`** | **+499.3%** | **+8.5%** | **11.7%** | **+0.76** | **+0.60** | **−31.3%** |
| `gold-real-yield-shock-exit` alone | +918.9% | +11.1% | 17.9% | +0.68 | +0.58 | −37.8% |
| `commodity-etfs-financial-conditions` alone | +236.8% | +5.7% | 12.8% | +0.49 | +0.35 | −44.9% |
| `dbb-danish-rate-easing` alone | +317.7% | +6.7% | 15.0% | +0.51 | +0.39 | −31.6% |
| Buy-and-hold of the tickers | +250.5% | +5.9% | 17.4% | +0.41 | +0.31 | −55.7% |
| Cash (`DTB3`) | +49.8% | +1.8% | — | — | — | 0.0% |
| **All three trade, 2008-03-04 to 2026-12-15** | | | | | | |
| **`commodities-weekly-three-sleeves-equal`** | **+264.5%** | **+7.1%** | **11.9%** | **+0.64** | **+0.52** | **−31.3%** |
| `gold-real-yield-shock-exit` alone | +370.9% | +8.6% | 17.7% | +0.55 | +0.47 | −37.8% |
| `commodity-etfs-financial-conditions` alone | +110.1% | +4.0% | 12.4% | +0.38 | +0.26 | −44.9% |
| `dbb-danish-rate-easing` alone | +266.5% | +7.2% | 16.3% | +0.51 | +0.42 | −31.6% |
| Buy-and-hold of the tickers | +68.9% | +2.8% | 16.8% | +0.25 | +0.16 | −55.7% |
| Cash (`DTB3`) | +31.4% | +1.5% | — | — | — | 0.0% |

I computed the rows from the record: its daily net returns, each sleeve's returns alone on the same days (`members`), the benchmark and the bill rate. The Sharpe ratios are annualised with √252. The record's own net Sharpe ratio for the full run is +0.63 (`strategy, net`), against buy-and-hold's +0.31. The base-metals sleeve's maximum drawdown here (−31.6%) differs a little from its own record (−31.5%), because the portfolio run starts it later.

The daily net returns' correlations, from 2008-03-04:

| | Gold | Broad | Base metals |
| --- | --- | --- | --- |
| Gold | 1.00 | +0.54 | +0.18 |
| Broad | +0.54 | 1.00 | +0.42 |
| Base metals | +0.18 | +0.42 | 1.00 |

The mean pairwise correlation is +0.38. The highest is between the gold sleeve and the broad sleeve, which holds `GLD` and `SLV` for two fifths of its book. Of the summed contributions to the mean return, the gold sleeve gives 46%, the base-metals sleeve 29% and the broad sleeve 24%.

By calendar year, net, from the first year in which all three trade:

| Year | Portfolio | Gold | Broad | Base metals | Buy and hold | Cash |
| --- | --- | --- | --- | --- | --- | --- |
| 2008, from 03-04 | −2.2% | +0.8% | −2.3% | −14.1% | −39.9% | +1.0% |
| 2009 | +42.9% | +24.0% | +23.1% | +92.4% | +38.2% | +0.2% |
| 2010 | +18.2% | +29.6% | +24.2% | −1.4% | +27.6% | +0.1% |
| 2011 | +2.4% | +9.6% | +0.3% | −4.2% | −5.7% | +0.1% |
| 2012 | +5.2% | +6.6% | +5.1% | +3.4% | +3.7% | +0.1% |
| 2013 | −11.7% | −18.1% | −9.2% | −9.2% | −17.9% | +0.1% |
| 2014 | −4.9% | −2.2% | −10.9% | +1.4% | −14.1% | +0.0% |
| 2015 | −9.5% | −10.7% | −12.8% | −12.4% | −20.0% | +0.1% |
| 2016 | +13.1% | +8.0% | +5.3% | +21.4% | +14.5% | +0.3% |
| 2017 | +8.1% | +12.8% | −0.6% | +7.2% | +9.4% | +0.9% |
| 2018 | −6.0% | −1.9% | −7.9% | −1.8% | −10.4% | +2.0% |
| 2019 | +3.4% | +17.9% | +0.3% | −0.4% | +10.3% | +2.1% |
| 2020 | +17.8% | +19.2% | +18.1% | +11.5% | +11.7% | +0.4% |
| 2021 | +9.9% | −4.1% | +9.5% | +16.6% | +16.9% | +0.0% |
| 2022 | +4.2% | +8.5% | −7.0% | +18.7% | +5.5% | +2.0% |
| 2023 | +3.9% | +12.7% | −6.0% | +5.2% | +1.6% | +5.2% |
| 2024 | +16.2% | +26.7% | +9.1% | +13.2% | +18.4% | +5.2% |
| 2025 | +36.1% | +63.7% | +35.1% | +16.1% | +38.5% | +4.2% |
| 2026, to 12-15 | +2.1% | −14.7% | +17.3% | +3.7% | +1.6% | +3.7% |

**Did the thesis hold? Yes, but by a small margin.** Both tests of refutation pass. On the full run, the portfolio's Sharpe ratio over cash is +0.60 against the gold sleeve's +0.58. On the span on which all three trade, it is +0.52 against +0.47. Its maximum drawdown, −31.3%, is smaller than each sleeve's, but only 0.3 point smaller than the base-metals sleeve's. The volatility (11.7%) and the drawdown are in the expected ranges. The Sharpe ratio is above the expected range of +0.35 to +0.55. The correlation of the gold and broad sleeves (+0.54) is a little above the expected range of +0.2 to +0.5. Against my expectation, the mix beat the gold sleeve on Sharpe. The diversification is real: the volatility fell to 11.7%, against 12.8% to 17.9% for the sleeves, while the return was 8.5% a year. The gain over the gold sleeve is small next to the error of a Sharpe ratio over 22 years (about ±0.21), so it is not evidence that the mix is better than gold alone.

**Where it lost.** The worst years are 2013 (−11.7%), when gold fell 28% and the gold sleeve lost 18.1%, and 2015 (−9.5%), when all three sleeves lost. In 2013 to 2015 all three parts of the market fell together, and the three exits did not take the book out. The drawdown of −31.3% is from that span. So the three signals did not protect against a long, slow fall of all commodities, in which none of the three signals fired.

**The out-of-sample span of the base-metals edge.** The base-metals sleeve rests on a graph edge from the build as of 2020-01-01. From 2020 to 2026, it returned +11.5%, +16.6%, +18.7%, +5.2%, +13.2%, +16.1% and +3.7% (2026 to 12-15), so it earned in each year. It held the portfolio up in 2021 and 2026, when gold fell.

## What it had to do without

- **Selection on known results.** I chose each sleeve by its recorded verdict on the same sample. So the DSR's 1 trial understates the search: the choice read 43 strategies' results. A portfolio can't name a family yet (#1554).
- **A short sample for the base-metals sleeve.** It trades from 2008-03-04, so the portfolio has only two sleeves for its first 3.3 years.
- **Two sleeves share tickers.** `GLD` is in the gold and broad sleeves, and `DBB` in the broad and base-metals sleeves. So the mix is less diverse than three parts of the market suggest.

The sleeves' own specs list the datasets that would make them better, such as the LBMA gold price from 1968. The portfolio adds no `wanted` entry of its own.

## Literature

The thesis cites DeMiguel, Garlappi and Uppal (2009), which `docs/literature/optimal-versus-naive-diversification.md` covers, and the sleeves' own sources, which their write-ups cover. So I opened no literature issue. Its verdict is "paper trade", so #3235 asks for its paper, and `papers/awaiting_paper/commodities-weekly-three-sleeves-equal.txt` holds its place.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.63 to +0.63, the maximum drawdown from 31% to 34%, and the turnover from 1.73% to 1.72% a period. The verdict stays "paper trade". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Rerun with a registered spread (2026-12-27, #4485)

This portfolio holds, through its members, `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +8.23% | +8.29% |
| Sharpe ratio, net | +0.613 | +0.617 |
| Maximum drawdown | -34.6% | -34.6% |
| Costs, of capital | 69.5% | 64.0% |
| Deflated Sharpe ratio | 0.998 | 0.998 |

The verdict does not change.
