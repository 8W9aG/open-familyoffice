# Four monthly futures families that earn alone, under hierarchical risk parity

Draw `draw-1216051505`: a revise draw of the portfolio `hierarchical-risk-parity`, in the futures market, at the monthly horizon. This is a new trial in the family of `hierarchical-risk-parity`, not a replacement of it. A portfolio can't name its family in its spec yet (#1554), so this write-up names it. This thesis is committed before any test of this portfolio.

## In brief

- **Claim:** Hierarchical risk parity over one monthly futures sleeve from each family that earns alone beats the best sleeve's Sharpe ratio.
- **Rule:** Hold four monthly futures rules (trend, two gold-platinum gates, volatility-managed softs), weighted by hierarchical risk parity over 252 daily bars, set again each month.
- **Result:** Sharpe +0.45 against buy and hold's +0.37 from 1997 to 2026, with a drawdown of 24% against 80%; paper trade.

## What failed in `hierarchical-risk-parity`

`hierarchical-risk-parity` held six multi-asset strategies under hierarchical risk parity (HRP) over 120 daily bars. It cut SPY beta and drawdown, but its net Sharpe ratio (+0.44 over cash) was below both `1/N` (+0.60) and `inverse-volatility` (+0.62) of the same six sleeves. Its write-up gives the cause: HRP reads only variances and correlations, with no estimate of return. So it moved capital out of the correlated SPY sleeves into `bond-risk-premia`, a quiet `rejected` sleeve that earned about +1.9% a year. The write-up's own fix is a pool of sleeves that each earn, so that de-concentrating moves capital into a sleeve that pays for it.

The revision makes two changes, and only these:

1. **Every sleeve earns alone.** The pool holds only strategies whose family has a recorded positive return over cash. The quiet low-return sleeve that took the first trial's capital has no place here.
2. **The market and horizon of the draw.** The sleeves are the registry's monthly futures rules, so the book rebalances each month, and the window is 252 daily bars (one year), not 120, so that sleeves that are often in bills give a stable correlation estimate.

## The claim

HRP weights over one member of each monthly futures family that earns alone give a higher net Sharpe ratio over cash than the best of the four sleeves alone, on the days that all four trade.

## The members, and a selection to declare

The registry has 14 monthly strategies that trade futures, in five families (by `family`, or by id when a strategy has none). I take the member with the highest recorded net Sharpe ratio (`strategy, net` in `backtests/<id>.json`) of each family whose best member's mean return is above bills:

| Family | Member taken | Recorded verdict | Recorded net Sharpe | Volatility | What it holds |
| --- | --- | --- | --- | --- | --- |
| `time-series-momentum` | `time-series-momentum-futures-slots` | rejected | +0.66 | 6.5% | Long-only twelve-month trend in eight CME futures (`ES`, `NQ`, `ZN`, `ZB`, `6E`, `GC`, `HG`, `ZC`), 1/8 slots |
| `es-gold-platinum` | `es-gold-platinum` | candidate | +0.37 | 16.5% | `ES` while the gold-to-platinum ratio is above its three-year mean |
| `platinum-cheap-against-gold` | `platinum-cheap-against-gold` | paper trade | +0.42 | 22.1% | `PL` while the same ratio is above its three-year mean |
| `volatility-managed-softs-metals` | `volatility-managed-softs-metals` | rejected | +0.17 | 17.5% | Softs, `PL` and `MGC` scaled to 15% volatility |

The fifth family, `commodity-futures-same-month` (four seasonal books), loses to bills in every member (net Sharpe −0.47 to −1.02), so it is out. That is the sleeve type that hurt `futures-monthly-four-sources-invvol`, which held `commodity-futures-same-season-broad`.

**This selection reads recorded results.** I chose the members by their full-sample records, which this test then uses again. So the test is not out of sample, and the selection is a trial of its own. It is the same kind of selection as `futures-weekly-three-families-minvar` made. Three of the four sleeves are also in `futures-monthly-four-sources-invvol` (net Sharpe over cash +0.47, rejected), so this book is close to that one with the seasonal sleeve swapped for `platinum-cheap-against-gold` and inverse volatility swapped for HRP.

**Two sleeves share one gate.** `es-gold-platinum` and `platinum-cheap-against-gold` both hold while the gold-to-platinum ratio is above its 756-bar mean. So they are in the market on the same days, and their returns correlate through `ES` and `PL`. That is the case HRP is for: the clustering should put the two in one branch, so the shared gate gets about one branch's risk, not two sleeves' risk. With four sleeves, HRP's bisection splits the ordered list 2 and 2, so a pair that clusters stays in one branch (with three sleeves, the split is 1 and 2 and can cut a pair).

## The mechanism

- **HRP's flaw is harmless when every sleeve earns.** HRP gives more capital to sleeves with lower variance and lower correlation to the rest (López de Prado 2016). That costs return only when the quiet sleeves earn less. Here the quietest sleeve, `time-series-momentum-futures-slots` (6.5% volatility), also has the highest recorded Sharpe ratio. So HRP's tilt goes to the best sleeve, not away from it.
- **Different sources, different losers.** Trend earns from slow reaction to news, then over-reaction (Moskowitz, Ooi and Pedersen 2012). The gold-platinum gate holds risk when the price of crash risk is high, and is paid that premium (Huang and Kilic 2019). Volatility timing earns because high variance predicts more variance but not more return (Moreira and Muir 2017). Low correlation between them lets a mix have less volatility than the mean of its sleeves', with about their mean return.
- **Correlation, not only variance.** Inverse volatility (as in `futures-monthly-four-sources-invvol`) would count the two gold-platinum sleeves as two independent risks. HRP sees their correlation and gives the pair about one branch of capital, which is the diversification claim the first trial could not test with a weak sleeve in the pool.

## The sources

- López de Prado, M. (2016). Building diversified portfolios that outperform out of sample. *Journal of Portfolio Management* 42(4) (`docs/literature/hierarchical-risk-parity.md`). The weighting.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum (`docs/literature/time-series-momentum.md`).
- Huang, D. and Kilic, M. (2019). Gold, platinum, and expected stock returns. *Journal of Financial Economics* 132(3) (#2216, open).
- Moreira, A. and Muir, T. (2017). Volatility-managed portfolios (`docs/literature/volatility-managed-portfolios.md`).
- Raffinot, T. (2018). The hierarchical equal risk contribution portfolio (#1037, open). Its cut of the dendrogram would not split a pair in any pool size; here four sleeves avoid the split.

Each member's spec splits its own backtest at its own source's date. No source gives a rule for this mix, so the portfolio's spec has no `source`, and its backtest has no split.

## What the dependency graph says

No member names an edge in `edges`, and the portfolio rests on none. `docs/tickers/` has no report for `ES`, `PL`, `GC` or the softs, so there is no section 4 to read. The claim is about how four sleeves' returns move together, so the graph neither supports nor refutes it.

**Note, 2026-12-16, after the test.** A report on `PL` merged to `main` while this PR was open (`docs/tickers/PL.md`, `data_through: 2026-12-15`). Its section 4 says the latest build has no usable edge for `PL`, so the paragraph above still holds. It also says that `PL`'s correlation with GLD is 0.489 and with SPY 0.167. That fits this run's result that `platinum-cheap-against-gold` clusters with the sleeve that holds `PL` and `MGC`, not with `es-gold-platinum`. Its section 8 proposes to rerun the two gold-platinum sleeves with `PL`'s gaps of 2006 to 2009 filled. Those gaps are in this run too.

## The exact rule

- Holdings: `time-series-momentum-futures-slots`, `es-gold-platinum`, `platinum-cheap-against-gold` and `volatility-managed-softs-metals`, each with the parameters of its registered spec.
- Weighting: `hrp`, over each sleeve's last 252 daily book returns, read only up to now: single-linkage clustering on the distance √(½(1 − ρ)), then recursive bisection by inverse cluster variance (`portfolio_weights.hrp_from_covariance`). A sleeve with no spread yet gets weight 0.
- Horizon: `monthly`, the horizon of every holding.
- Venue and tax: the harness's defaults (`ibkr-us-stocks` costs, UK tax, `DTB3` bills). Orders on a contract that two sleeves hold (`PL`) net out before costs.
- Benchmarks: the harness's buy-and-hold of the tickers, cash (`DTB3`), and each sleeve alone on the same days.

## The result expected, and what refutes it

Expected: the two gold-platinum sleeves have the highest pairwise correlation of daily net returns (about +0.3 to +0.5), and HRP puts them in one branch. The slots sleeve takes the largest mean weight (above 0.4). Annual volatility of 6% to 9%. A net Sharpe ratio over cash of +0.50 to +0.65 from 2004-01-06, when all four trade, and a drawdown smaller than every sleeve's alone except the slots sleeve's. The verdict is likely `candidate`: the excess over buy-and-hold of 22 unadjusted futures series is likely below 0.

Refuted if, from the first day on which all four sleeves trade, the portfolio's net Sharpe ratio over cash is not higher than that of the best sleeve alone on the same days. The fix to the first trial is refuted if the book's net Sharpe ratio over cash is below that of `futures-monthly-four-sources-invvol` (+0.47 on the full run), which held a sleeve that loses to bills.

## The result

The test: `scripts/backtest_portfolios.py --only futures-monthly-earning-families-hrp`, once, so the ledger counts 1 trial. It runs `portfolios.evaluate_portfolio` and wrote the record `backtests/portfolios/futures-monthly-earning-families-hrp.json`. Before the run, the store was filled with only the 32 series that the four sleeves read, through the same calls as `pull_held` (`seed_cache` from the Modal Volume, then `pull_through`). `--pull` fills the store for every registered portfolio, which here meant pulling SEC EDGAR filings that no sleeve reads. The data is Yahoo's continuous front-month series of the sleeves' futures, with FRED `DTB3`, from 1997-10-30 to 2026-12-11 (7,355 daily periods). The run uses the harness's default costs, the estimated spreads and UK tax.

**Verdict label: paper trade.** The look-ahead oracle, the **deflated Sharpe ratio** (**DSR 0.993** against 0.95, over 1 trial), **StepM** (it rejects zero alpha at a family-wise error of 10%), **excess after costs and tax** (its Sharpe ratio over bills beats the benchmark's, #2948; its mean excess over buy-and-hold is −0.000368 a period) and position (62.9% mean gross exposure) passed. It is not a pool candidate (exposure-null p = 1.000). Two warnings don't change the verdict: the lower tail exponent is 2.31 ± 0.12, so kurtosis-based errors may not hold, and the benchmark is buy-and-hold of unadjusted futures series. Costs take 23% of the Sharpe ratio before costs. Turnover is 0.010 a period.

**The sleeves start on different days.** In the portfolio, `volatility-managed-softs-metals` first trades on 1998-01-05, `time-series-momentum-futures-slots` on 2001-09-05, `es-gold-platinum` on 2003-10-02 and `platinum-cheap-against-gold` on 2006-01-04. Before a sleeve trades, its book is bills, with no spread, so it gets weight 0. The thesis is judged from 2006-01-04.

| Net | Total | A year | Volatility | Raw Sharpe | Sharpe over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| **Full run, 1997-10-30 to 2026-12-11** | | | | | | |
| **`futures-monthly-earning-families-hrp`** | **+403.4%** | **+5.7%** | **7.8%** | **+0.75** | **+0.47** | **−24.2%** |
| `time-series-momentum-futures-slots` alone | +431.0% | +5.9% | 6.1% | +0.97 | +0.61 | −15.8% |
| `es-gold-platinum` alone | +414.2% | +5.8% | 14.7% | +0.45 | +0.31 | −55.2% |
| `platinum-cheap-against-gold` alone | +531.9% | +6.5% | 19.1% | +0.43 | +0.31 | −62.7% |
| `volatility-managed-softs-metals` alone | +204.1% | +3.9% | 17.5% | +0.31 | +0.18 | −74.8% |
| Buy-and-hold of the tickers | +1077.9% | +8.8% | 34.2% | +0.42 | +0.36 | −79.7% |
| Cash (`DTB3`) | +89.5% | +2.2% | — | — | — | 0.0% |
| **All four trade, 2006-01-04 to 2026-12-11** | | | | | | |
| **`futures-monthly-earning-families-hrp`** | **+219.8%** | **+5.7%** | **7.3%** | **+0.80** | **+0.56** | **−13.8%** |
| `time-series-momentum-futures-slots` alone | +220.7% | +5.7% | 6.7% | +0.86 | +0.60 | −15.8% |
| `es-gold-platinum` alone | +286.2% | +6.7% | 17.3% | +0.46 | +0.36 | −55.2% |
| `platinum-cheap-against-gold` alone | +382.1% | +7.8% | 22.5% | +0.45 | +0.37 | −62.7% |
| `volatility-managed-softs-metals` alone | +86.8% | +3.0% | 17.9% | +0.26 | +0.16 | −74.8% |
| Buy-and-hold of the tickers | +277.4% | +6.5% | 35.4% | +0.36 | +0.31 | −79.7% |
| Cash (`DTB3`) | +44.6% | +1.8% | — | — | — | 0.0% |

I computed the rows from the record: its daily net returns, each sleeve's returns alone on the same days (`members`), the benchmark and the bill rate. The Sharpe ratios are annualised with √252. The record's own net Sharpe ratio for the full run is +0.45 (`strategy, net`), against buy-and-hold's +0.37.

The daily net returns' correlations, from 2006-01-04:

| | Slots | Gold-platinum `ES` | Gold-platinum `PL` | Volatility-managed |
| --- | --- | --- | --- | --- |
| Slots | 1.00 | +0.45 | +0.36 | +0.36 |
| Gold-platinum `ES` | +0.45 | 1.00 | +0.21 | +0.19 |
| Gold-platinum `PL` | +0.36 | +0.21 | 1.00 | +0.46 |
| Volatility-managed | +0.36 | +0.19 | +0.46 | 1.00 |

The mean pairwise correlation is +0.34. The record's mean weights over the full run are 0.66 for the slots sleeve, 0.21 for the volatility-managed sleeve, 0.08 for `es-gold-platinum` and 0.04 for `platinum-cheap-against-gold`. The slots sleeve gives 62% of the summed contributions to the mean return.

By calendar year, net, from the first year in which all four trade:

| Year | Portfolio | Slots | Gold-platinum `ES` | Gold-platinum `PL` | Volatility-managed | Buy and hold | Cash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2006 | +13.8% | +15.7% | +13.7% | +29.7% | −2.3% | +21.3% | +4.9% |
| 2007 | +9.2% | +8.1% | +6.8% | +34.3% | +13.8% | +42.2% | +4.6% |
| 2008 | +2.0% | −0.2% | −36.8% | +4.1% | +17.0% | −40.2% | +1.5% |
| 2009 | +6.1% | +3.7% | +0.9% | +9.9% | +15.9% | +69.9% | +0.2% |
| 2010 | +14.9% | +15.9% | +14.3% | +19.5% | +22.6% | +25.8% | +0.1% |
| 2011 | −7.1% | +0.2% | +2.0% | −20.4% | −24.7% | −23.8% | +0.1% |
| 2012 | +3.3% | +2.8% | +13.4% | +10.2% | −7.7% | +6.3% | +0.1% |
| 2013 | +8.1% | +7.6% | +16.0% | −9.1% | −24.5% | −14.7% | +0.1% |
| 2014 | +3.0% | +3.6% | +0.0% | +0.0% | −0.7% | −12.5% | +0.0% |
| 2015 | −2.1% | −0.9% | +1.1% | −26.8% | −17.4% | −33.4% | +0.1% |
| 2016 | −2.1% | −3.4% | +11.2% | +0.8% | −3.2% | −0.9% | +0.3% |
| 2017 | +12.0% | +11.7% | +19.8% | +2.0% | −10.3% | +15.4% | +0.9% |
| 2018 | −5.1% | −3.5% | −3.1% | −12.1% | −14.9% | −20.0% | +2.0% |
| 2019 | +11.6% | +10.3% | +30.1% | +26.2% | +14.9% | +53.4% | +2.1% |
| 2020 | +15.8% | +19.5% | +33.1% | +10.5% | +4.3% | +44.2% | +0.4% |
| 2021 | +13.7% | +12.4% | +12.5% | +22.8% | +11.4% | +6.3% | +0.0% |
| 2022 | −3.0% | −2.6% | −16.6% | +1.2% | −1.2% | −19.9% | +2.0% |
| 2023 | +6.9% | +4.7% | +16.9% | +10.7% | +32.8% | +26.3% | +5.2% |
| 2024 | +11.7% | +6.1% | +20.0% | −3.4% | +88.3% | +53.6% | +5.2% |
| 2025 | +14.9% | +15.2% | +14.1% | +79.0% | +15.0% | +113.7% | +4.2% |
| 2026 (to 11 December) | −1.8% | −1.5% | −2.8% | +15.6% | −15.2% | −40.0% | +3.7% |

## Whether the thesis held

- **The claim is refuted.** From 2006-01-04, the book's net Sharpe ratio over cash is +0.56, and the slots sleeve's alone is +0.60. The book is not above its best sleeve. HRP gave the slots sleeve two thirds of the capital, so the book is mostly that sleeve, with three noisier sleeves that lower its Sharpe ratio a little more than they lower its volatility.
- **The fix to the first trial held.** The test against `futures-monthly-four-sources-invvol` holds against that portfolio's current record: its net Sharpe ratio over cash is now +0.28 on the full run (its write-up's table, and so this thesis, gave +0.47 from an older run), and this book's is +0.47. From 2006, the two are +0.56 and +0.23. Against the old figure of +0.47 that the thesis named, the two are equal at two decimals, so not below. `hierarchical-risk-parity` itself has +0.31 over cash from 1993 and +0.11 from 2006. With no sleeve that loses to bills, HRP's tilt to the quietest sleeve went to the best sleeve, as the mechanism said.
- **The mechanism about the shared gate was wrong.** I expected the two gold-platinum sleeves to be the most correlated pair, because they hold on the same days. Their correlation is +0.21, among the lowest. `ES` and `PL` move apart enough on the days that both hold. The most correlated pairs are the slots sleeve with `es-gold-platinum` (+0.45, both hold `ES`) and `platinum-cheap-against-gold` with the volatility-managed sleeve (+0.46, both hold `PL`). So the clustering grouped sleeves by the contracts they hold, not by the gate.
- **The other expectations:** volatility 7.3% (expected 6% to 9%), the slots sleeve's mean weight 0.66 (expected above 0.4), and a drawdown of 13.8% from 2006, smaller than every sleeve's alone, the slots sleeve's 15.8% too (expected: smaller than all but the slots sleeve's). The verdict is `paper trade`, better than the `candidate` I expected, because the excess check now compares Sharpe ratios over bills (#2948).
- **The pool-score climb (#596)** chose `time-series-momentum-futures-slots` first, the same sleeve that HRP weights most.

There is no `after the source` check: the portfolio's spec has no `source`. The selection read every sleeve's full-sample record, so none of this is out of sample.

**The family.** This is a new trial in the family of `hierarchical-risk-parity`. A portfolio's spec can't name a family yet (#1554), so the ledger counts it in its own family, and the first trial's record is not rerun with a new count.

## What the portfolio had to do without

- Yahoo's continuous front months with unadjusted rolls, in every sleeve, in the covariance that HRP clusters on, and in the benchmark (#464). The benchmark's −79.7% drawdown comes mostly from roll jumps that no one could trade.
- Spreads estimated from each bar's range for most contracts.
- A shared sample of 20.9 years, from 2006, because `platinum-cheap-against-gold` needs 756 bars of `PL` and `GC` before its first trade.
- Only four monthly futures families that earn alone, two of which hold one contract each. HRP needs more separate sources to diversify; with four, it mostly holds the quietest one.

Norgate's back-adjusted futures would remove the roll jumps and lengthen the shared sample; they are under `wanted` in the spec.

## Literature issues

No new source. The thesis cites `docs/literature/hierarchical-risk-parity.md`, `docs/literature/time-series-momentum.md` and `docs/literature/volatility-managed-portfolios.md`, and the open issues #2216 (Huang and Kilic 2019) and #1037 (Raffinot 2018, HERC). This run is unattended, so it searched no new sources.
