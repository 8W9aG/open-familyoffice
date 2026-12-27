# Long-only and long-short time-series momentum, equal weights, monthly

Draw `draw-1203111130`: an explore draw for a monthly portfolio in the futures market, with `equal` weighting suggested and `time-series-momentum-futures-slots` among the suggested strategies. This thesis is committed before any test.

## In brief

- **Claim:** A long-short trend book earns in the bear markets where a long-only one sits in bills, so an equal mix beats each alone.
- **Rule:** Hold `time-series-momentum-futures-slots` and `time-series-momentum` at half of the capital each, rebalanced each month.
- **Result:** Sharpe +0.49 against buy and hold's +0.57 from 1993 to 2026, with a drawdown of 14% against 70%; candidate.

## The claim

An equal-weight portfolio of two monthly time-series momentum strategies has a higher net Sharpe ratio than each of the two strategies alone:

- `time-series-momentum-futures-slots`: long-only trend in eight CME futures (`ES`, `NQ`, `ZN`, `ZB`, `6E`, `GC`, `HG`, `ZC`). Each contract has a fixed slot of 1/8. A slot is long while the contract's 252-weekday return is above 0, and in bills when it is not.
- `time-series-momentum`: long-short trend in six assets (`SPY`, `TLT`, `GC`, `CL`, `EURUSD`, `BTC-USD`). Each asset is long after a positive 252-weekday return and short after a negative one, with inverse-volatility weights over 63 bars, at a gross of 1.

Each strategy has half of the capital at all times (`weighting: equal`).

## The mechanism

- **The long-only book misses the short side.** Hurst, Ooi and Pedersen (2017) find that trend following earns most in long bear markets, and much of that comes from short positions. The slots book can't be short: in a bear market its slots go to bills, so it earns bills where a full trend book earns from the fall. The long-short sleeve is short in those periods, for example in bonds in 2022 and in crude oil and stocks in 2008.
- **The two books hold different assets.** Only gold (`GC`) is in both. The long-short sleeve adds crude oil and Bitcoin, which the slots book doesn't hold. The slots book adds the Nasdaq, the ten-year note, copper and corn. So the two sleeves' returns are not the same series, even though both read the same 252-day signal.
- **Fixed weights read no variance.** The slots book is in bills for part of the time, so its spread is low then. A windowed weighting would move capital away from the sleeve with the higher spread, which here is the long-short sleeve. Fixed halves can't do that (DeMiguel, Garlappi and Uppal 2009).

Who loses: the holders of trend that is cut off at the start of a trend reversal, as in Moskowitz, Ooi and Pedersen (2012): investors who under-react to news and then over-react later, and hedgers who pay to move risk. In a bear market, the short side earns from the sellers who sell late.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (`docs/literature/time-series-momentum.md`). The rule of both sleeves.
- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing. *Journal of Portfolio Management* 44(1), 15–29 (`docs/literature/century-of-trend-following.md`). The reason to expect earnings from the short side in bear markets.
- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification (`docs/literature/optimal-versus-naive-diversification.md`). The reason for fixed weights.

None of these sources gives a rule for this mix of two books, so the spec has no `source`, and the backtest has no split at a source's date.

**A selection to declare.** The registry has six monthly strategies that trade futures. Three of them are long-only trend books on the same eight contracts (`-long`, `-slots`, `-slow`), and a mix of two of them would hold almost one series. `commodity-futures-same-month` has a net Sharpe ratio of −0.42, so it can't improve a mix. That leaves `time-series-momentum` as the only partner with a different side and different assets. I know both sleeves' results on their own samples: `time-series-momentum-futures-slots` is `rejected` (Sharpe +0.38, drawdown −16%, 2001–2026), and `time-series-momentum` is `rejected` (Sharpe +0.27, drawdown −24%, 1994–2026). I didn't compute their correlation before this thesis. This test is not out of sample.

## The exact rule

- Holdings: `time-series-momentum-futures-slots` and `time-series-momentum`, each with the parameters of its registered spec.
- Weighting: `equal`, so each strategy has a share of 1/2. There is no window.
- Horizon: `monthly`, the horizon of the two holdings.
- Venue and tax: the harness's default venue and the UK tax regime, with `DTB3` as the risk-free rate. Orders of the two strategies on `GC` net out before costs.
- Benchmarks: the harness's buy-and-hold of the tickers, cash (`DTB3`), and each strategy alone.

## The result expected, and what refutes it

Expected: a correlation of the two sleeves' monthly net returns between +0.2 and +0.6; a net Sharpe ratio over the shared sample above that of each sleeve alone, between +0.35 and +0.55; and a maximum drawdown smaller than that of `time-series-momentum` alone. In 2008 and 2022 the portfolio should earn more than the slots sleeve alone.

Refuted if the portfolio's net Sharpe ratio, on the shared sample, is not higher than that of the better sleeve alone on the same days. It is also refuted if, in both 2008 and 2022, the long-short sleeve earns less than the slots sleeve, because then the short side did not earn in the bear markets.

## The result

The test: `scripts/backtest_portfolios.py`'s steps for this one portfolio (`portfolios.evaluate_portfolio`, then the record), on Yahoo Finance daily bars of the twelve tickers, with FRED `DTB3`, from 1993-02-01 to 2026-12-03 (10,022 daily periods, 39.8 years). Idle cash earns `DTB3`. Fills pay the harness's default costs (`ibkr-us-stocks`) and the estimated spreads, under the UK tax regime. The harness's benchmark is buy-and-hold of the tickers. I ran the steps for this portfolio alone, because the script's `run_all` stops on `main` today: two other portfolios read `GLD` as hourly and as daily bars, which one run can't mix (#840).

**Verdict label: candidate.** The look-ahead oracle, position (73.5% mean gross exposure), the **deflated Sharpe ratio** (**DSR 0.976** against 0.95, over 1 trial) and **StepM** (it rejects zero alpha at a family-wise error of 10%) passed. **Excess after costs and tax** failed: the mean excess over buy-and-hold is **−0.000220** a period. A portfolio's verdict doesn't need that check to pass. Warnings: `trading speed` failed, because costs take **49%** of the Sharpe ratio before costs; `tax`, because the book holds shorts, so the run is before tax; unregulated venues for `BTC-USD` and `EURUSD` (#231); unadjusted futures rolls (#464); the default borrow fee (#554); a lower tail exponent of 2.73 ± 0.12 (#455). The run covers LTCM and Russia, the financial crisis and the Covid crash (#557).

**The slots sleeve is in bills before 2001.** Yahoo's CME series start in 2000 and 2001, and the slots rule needs 252 weekdays of each. So from 1993 to September 2001 the portfolio is half bills and half `time-series-momentum`. The harness's verdict counts those years. The thesis is about the shared sample, from 2001-09-05, so I give both.

| Net | Total | A year | Volatility | Raw Sharpe | Sharpe over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| **Full run, 1993-02-01 to 2026-12-03** | | | | | | |
| **`futures-monthly-trend-sides-equal`** | **+404.7%** | **+4.2%** | **6.8%** | **+0.63** | **+0.32** | **−16.3%** |
| `time-series-momentum-futures-slots` alone | +338.6% | +3.8% | 5.5% | +0.70 | +0.31 | −16.0% |
| `time-series-momentum` alone | +442.7% | +4.3% | 10.9% | +0.44 | +0.25 | −24.0% |
| Buy-and-hold of the tickers | +2,708.4% | +8.7% | 17.1% | +0.58 | +0.45 | −55.4% |
| Cash (`DTB3`) | +135.8% | +2.2% | 0.2% | — | — | 0.0% |
| **Shared sample, 2001-09-05 to 2026-12-03** | | | | | | |
| **`futures-monthly-trend-sides-equal`** | **+133.4%** | **+2.8%** | **6.3%** | **+0.47** | **+0.24** | **−16.3%** |
| `time-series-momentum-futures-slots` alone | +190.8% | +3.5% | 6.2% | +0.58 | +0.35 | −16.0% |
| `time-series-momentum` alone | +82.4% | +1.9% | 8.6% | +0.27 | +0.10 | −24.0% |
| Buy-and-hold of the tickers | +858.8% | +7.5% | 17.1% | +0.51 | +0.43 | −55.4% |
| Cash (`DTB3`) | +56.4% | +1.4% | 0.1% | — | — | 0.0% |

I computed the rows from the portfolio's record: its daily net returns, each holding's returns alone on the same days, the benchmark and the bill rate. The Sharpe ratios are annualised with √252. The record's own Sharpe ratio for the full run is +0.34, against buy-and-hold's +0.49. My Sharpe ratio over cash for the same days is +0.32, against +0.45; I record the difference, but I did not find its cause. The "a year" rates divide by 252 periods a year.

By calendar year:

| Year | Portfolio | Slots alone | Long-short alone | Buy-and-hold | Cash |
| --- | --- | --- | --- | --- | --- |
| 1993 (from 1 February) | +2.8% | +2.8% | +2.8% | +8.3% | +2.8% |
| 1994 | −3.7% | +4.4% | −11.4% | +0.0% | +4.4% |
| 1995 | +13.8% | +5.7% | +22.2% | +37.6% | +5.7% |
| 1996 | +13.5% | +5.2% | +22.1% | +22.1% | +5.2% |
| 1997 | +18.7% | +5.3% | +33.2% | +33.2% | +5.3% |
| 1998 | +16.7% | +5.0% | +28.4% | +28.4% | +5.0% |
| 1999 | +12.5% | +4.8% | +20.2% | +20.2% | +4.8% |
| 2000 | −1.3% | +6.1% | −8.7% | −9.9% | +6.1% |
| 2001 | +12.3% | +0.9% | +23.6% | −11.9% | +3.6% |
| 2002 | +8.8% | +6.9% | +10.4% | −21.8% | +1.6% |
| 2003 | +1.5% | +8.5% | −5.2% | +27.9% | +1.0% |
| 2004 | +6.2% | +6.0% | +6.3% | +10.4% | +1.4% |
| 2005 | +4.0% | +4.6% | +3.4% | +4.6% | +3.2% |
| 2006 | +8.8% | +16.8% | +1.4% | +15.5% | +4.9% |
| 2007 | +8.7% | +8.9% | +8.5% | +4.8% | +4.6% |
| 2008 | +0.6% | −4.8% | +6.4% | −37.0% | +1.5% |
| 2009 | −3.8% | +4.2% | −11.4% | +25.9% | +0.2% |
| 2010 | +9.8% | +12.9% | +6.6% | +14.7% | +0.1% |
| 2011 | −5.9% | −4.6% | −7.3% | +1.6% | +0.1% |
| 2012 | −2.1% | +0.7% | −4.9% | +15.6% | +0.1% |
| 2013 | +5.1% | +2.2% | +7.9% | +31.9% | +0.1% |
| 2014 | +3.4% | +2.3% | +4.4% | +13.1% | +0.0% |
| 2015 | −0.5% | −0.5% | −0.7% | +0.9% | +0.1% |
| 2016 | −2.9% | −6.0% | +0.2% | +11.6% | +0.3% |
| 2017 | +14.1% | +10.8% | +17.5% | +21.4% | +0.9% |
| 2018 | −6.5% | −4.8% | −8.1% | −4.8% | +2.0% |
| 2019 | +4.5% | +6.0% | +2.9% | +30.9% | +2.1% |
| 2020 | +5.9% | +12.7% | −0.8% | +18.0% | +0.4% |
| 2021 | +4.8% | +9.0% | +0.7% | +28.5% | +0.0% |
| 2022 | +0.4% | −2.6% | +3.4% | −18.4% | +2.0% |
| 2023 | +2.8% | +7.1% | −1.6% | +25.9% | +5.3% |
| 2024 | +8.0% | +5.4% | +10.6% | +24.6% | +5.2% |
| 2025 | +11.8% | +13.7% | +10.0% | +17.5% | +4.2% |
| 2026 (to 3 December) | +0.2% | +0.4% | −0.2% | +9.1% | +3.6% |

On the shared sample, the two sleeves' monthly net returns have a correlation of +0.44 (304 months), and their daily returns +0.42. Each has a fixed weight of 0.5. The harness's contribution metrics give the long-short sleeve 56% of the mean return and 74% of the risk, and the slots sleeve 44% of the return and 26% of the risk.

**Did the thesis hold? No.** Its first refutation happened: on the shared sample, the portfolio's Sharpe ratio over cash (+0.24) is lower than that of the slots sleeve alone (+0.35), and so is its raw Sharpe ratio (+0.47 against +0.58). Its second refutation did not happen: in 2008 the long-short sleeve earned +6.4% against the slots sleeve's −4.8%, and in 2022 +3.4% against −2.6%. So the mechanism held in the two bear markets, and the portfolio beat the slots sleeve in both. But the long-short sleeve lost in many other years, as in 2003, 2009, 2012, 2020 and 2023, when trends turned and its shorts were caught. Over 25 years its Sharpe ratio over cash is only +0.10, so half of the capital in it costs more than its bear-market gains give.

Of the other expectations, the correlation held (+0.44, between +0.2 and +0.6), and the drawdown held (−16.3%, smaller than the long-short sleeve's −24.0%). The raw Sharpe ratio on the shared sample (+0.47) was in the range expected (+0.35 to +0.55), but it was not above the slots sleeve's. The `candidate` label comes from the full run, whose first eight years are half bills and half the long-short sleeve in the 1990s bond and stock trends. On the full run the portfolio's Sharpe ratio over cash (+0.32) is only 0.01 above the slots sleeve's (+0.31), and that sleeve is in bills for those years. So the label does not show that the mix is better than its best sleeve. There is no `source` in the spec, so the harness has no `after the source` check.

## What it did without

- **Futures history before 2001.** Yahoo's continuous CME series start in 2000 and 2001, so the slots sleeve is in bills for the first eight years of the run, and the full run is not a test of the mix.
- **Back-adjusted futures.** Both sleeves read Yahoo's continuous front-month series, which jump at each roll (#464). A roll jump can change the sign of a 252-day return.
- **Spot proxies.** The long-short sleeve holds `SPY`, `TLT`, `EURUSD` and `BTC-USD`, not their futures, so it pays stock and FX costs and a default borrow fee, and two of its assets trade on unregulated venues.
- **Tax.** The book holds shorts, so the run is before tax.

## Datasets wanted

`norgate-futures` (Norgate Data, paid): back-adjusted continuous futures for the eight CME contracts and for the long-short sleeve's assets, from the 1980s. It would give the two sleeves a shared sample that starts before 2001, with no roll jumps, so the comparison would not rest on the 25 years from 2001 alone.

## Literature

No new issues. The three sources have pages in `docs/literature/`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +5.83% | +5.83% |
| Sharpe ratio, net | +0.485 | +0.485 |
| Maximum drawdown | -13.8% | -13.8% |
| Costs, of capital | 191.6% | 191.8% |
| Deflated Sharpe ratio | 0.998 | 0.998 |

The verdict does not change.
