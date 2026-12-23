# Long Treasuries and high-yield bonds at equal risk, measured on a month of hourly bars

Draw `draw-1223030007`: an explore draw for an hourly strategy in the bonds market. `TLT` and `HYG` are two of the draw's suggested tickers. This thesis was written before any test.

## In brief

- **Claim:** Long Treasuries and high-yield bonds at equal risk earn a higher net Sharpe ratio than the two funds in equal shares.
- **Rule:** Each hour, weight TLT and HYG by the inverse of their volatility over 147 hourly bars, within a 25% buffer, always invested.
- **Result:** Sharpe +0.33 against the two funds' +0.22 bought and held, from 2002 to 2026, with a drawdown of 23% against 32%; rejected.

## The claim

A bond book has two main risks: duration (`TLT`) and credit (`HYG`). A book that gives the two equal risk, and resets the shares from hourly volatility, earns a higher net Sharpe ratio than the same two funds in equal shares, and than the two bought and held.

## The mechanism

- **Leverage aversion.** Asness, Frazzini and Pedersen (2012) argue that many investors can't or won't borrow. They buy the riskier asset to reach their return target, and so its return for each unit of risk is too low. A book at equal risk holds more of the safer asset. Investors who need high returns without debt pay for it.
- **Two risks that offset.** Long Treasuries tend to rise when credit falls, because a recession lowers rates and raises defaults. Equal shares don't use this offset well: the fund with the higher volatility sets the result. At equal risk, each fund can offset the other.
- **Why hourly.** The fund that is safer changes. `HYG` is the calmer one in most months, but not in a credit crisis. A month of hourly bars gives about 147 returns, against 21 from daily bars, so the estimate of volatility has less noise, and the shares change within days of a shock.

The mechanism does not need volatility to predict returns. Its gain comes from the balance of the two risks.

## The sources

- **Asness, Frazzini and Pedersen (2012)**, "Leverage Aversion and Risk Parity", *Financial Analysts Journal* 68(1), reviewed in [`docs/literature/leverage-aversion-risk-parity.md`](../../docs/literature/leverage-aversion-risk-parity.md). Its US and broad samples end in June 2010, and it was published in the January/February 2012 issue. The spec sets `sample_end: 2010-06-30` and `published: 2012`. The paper balances stocks and bonds, with three years of monthly returns, a monthly rebalance and leverage. This unit balances two kinds of bond, with one month of hourly returns and no leverage. So it tests the paper's idea, not its portfolio.
- **Related units.** `hyg-vol-target-hourly` and `tlt-vol-target-daily` size one fund against bills. `bond-etf-tsmom-6m-long-invvol` uses inverse volatility for the funds that a trend rule picks. No unit holds the two funds at equal risk with no other signal, so this one starts its own family.

## What the dependency graph says

[`docs/tickers/TLT.md`](../../docs/tickers/TLT.md) (section 4) says that the latest build has no usable edge into `TLT`. `HYG` has no report. The build as of 2020-01-01 suggests edges into `HYG` from British and euro-area interbank rates and from `VWEHX`. This rule reads only the two funds' own prices, so it uses none of those edges and agrees or disagrees with none.

## The exact rule

- **Tickers:** `TLT` and `HYG`, on Alpha Vantage's hourly bars of the regular session. The first bar of a day includes the night's move.
- **Each hour:** weight each fund by 1 over the standard deviation of its last 147 hourly returns (21 sessions of seven bars). The shares sum to 1.
- **Buffer:** keep a held share while its target is within 25% of it.
- **No other signal:** the book is always invested. Before `HYG`'s first bars, in April 2007, it holds `TLT` alone. That part of the record tests nothing about the claim.
- **Benchmark:** the harness's default, which is the two funds bought and held, and 1/N of them.
- **Parameters, fixed before the test:** `window: 147` is one trading month. `buffer: 0.25` is the value that the other hourly volatility units use. Neither was tuned.

**What I knew before the test.** I had read `TLT`'s report, so I knew of its 31% loss in 2022, and that `HYG` is usually calmer than `TLT`. A rule that holds less `TLT` than equal shares gains from that loss. So a win that comes only from 2021 to 2023 is weak evidence.

## The result expected, and what refutes it

**Expected:** a net Sharpe ratio about 0.05 to 0.15 above that of equal shares, a smaller drawdown, and costs well under a third of the gross Sharpe ratio.

**Refuted if** the net Sharpe ratio is not above that of both benchmarks over the full span, or not above them after 2010-06-30, or if the deflated Sharpe ratio fails.

## The result

**Rejected.** `uv run python scripts/backtest.py tlt-hyg-risk-parity-hourly` ran the spec once, from 2002-08-28 to 2026-12-22 (42,736 hourly periods). The numbers are net of spread and fees, and before tax. It is the first trial of its family.

| Metric | Strategy, net | Buy and hold | 1/N |
| --- | --- | --- | --- |
| Total | +162.0% | +123.4% | not recorded |
| A year | +4.0% | +3.4% | +2.6% |
| Volatility | 7.6% | 8.7% | not recorded |
| Sharpe ratio | +0.33 | +0.22 | +0.13 |
| Max drawdown | −22.8% | −31.7% | −31.9% |

Two checks that set the verdict failed:

- **Deflated Sharpe ratio:** 0.947 against the level of 0.95, over one trial. This is a near miss, and it is still a fail.
- **Excess after costs and tax:** after UK tax, the monthly Sharpe ratio over bills beats the benchmark's by only 0.0022, with a one-sided p of 0.46 over 293 months. The mean excess after tax is about zero. So the lead in the table is mostly gone for a UK taxpayer. The rule sells to reset its shares, and buy and hold does not.

Other facts from the record:

- **StepM** rejects zero alpha at the 10% level.
- **Costs** took 1.1% of capital in total, and 1% of the Sharpe ratio before costs. Trading costs did not cause the failure.
- **Exposure:** the mean gross exposure is 97.4%, not 100%. The buffer can keep both shares a little below their targets, and the rest earns the bill rate.
- **After the source:** after 2010-06-30, the Sharpe ratio is +0.59 against buy and hold's +0.37. Before it, the two are +0.56 and +0.52. These two pairs do not subtract the bill rate. The `after the source` check passes.

## Where it won and where it lost

I computed this table from the returns in `backtests/tlt-hyg-risk-parity-hourly.json` after the test. It chose nothing in the rule. The Sharpe ratios are over bills, and the benchmark is buy and hold.

| Span | Strategy Sharpe | Benchmark Sharpe | Strategy total | Benchmark total |
| --- | --- | --- | --- | --- |
| 2002 to April 2007, `TLT` alone | +0.24 | +0.24 | +22.9% | +22.9% |
| April 2007 to 2009 | +0.38 | +0.18 | +15.4% | +8.7% |
| 2010 to 2014 | +1.39 | +1.15 | +47.2% | +49.5% |
| 2015 to 2019 | +0.87 | +0.46 | +27.3% | +21.0% |
| 2020 | +0.56 | +0.93 | +5.9% | +11.6% |
| 2021 to 2023 | −0.73 | −0.82 | −12.3% | −19.3% |
| 2024 to 2026 | −0.40 | −0.47 | +6.1% | +2.7% |

- **The lead is broad.** The Sharpe ratio is higher in five of the six spans with both funds. It is also higher with 2021 to 2023 left out, at +0.61 against +0.47 from April 2007. So the lead does not come only from the loss of `TLT` in 2022, which I knew of before the test.
- **2020 went the wrong way.** The strategy earned about half of the benchmark's return, with nearly the same drawdown.
- **Both risks lost together from 2021 to 2023.** When rates rose, the two funds fell at the same time, and equal risk gave no offset. The largest loss of the record is from this span.

## Did the thesis hold?

No, by the test set before the run: the deflated Sharpe ratio failed. The direction was as expected. Before tax, the Sharpe ratio was above both benchmarks, by 0.11 and 0.20, and the drawdown was smaller. It was also above buy and hold after the source's sample end. The record gives 1/N for the full span only, so I did not test the lead over 1/N after 2010.

The evidence is too weak to act on. The edge is small, it almost disappears after tax, and more than four years of the record hold `TLT` alone. A change of the window or the buffer to pass 0.95 would be a fit to this result, so I tried none.

## What it had to do without

- **Leverage.** The source's gain comes from leverage on the safer assets. This book can't borrow, so it can only trade return for lower risk.
- **Credit without duration.** `HYG` also holds some interest-rate risk, so the two funds are not two separate risks. `wanted` records an index of credit default swaps.
- **Quoted spreads for `HYG` before 2024.** The harness estimates them from price ranges. Costs are so small here that this can't change the verdict.
- **Returns with dividends in the volatility.** The rule reads prices, so each monthly ex-date looks like a small fall.

## Literature issues

None opened. The one source is already reviewed in `docs/literature/`.
