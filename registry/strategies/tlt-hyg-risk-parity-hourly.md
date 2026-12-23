# Long Treasuries and high-yield bonds at equal risk, measured on a month of hourly bars

Draw `draw-1223030007`: an explore draw for an hourly strategy in the bonds market. `TLT` and `HYG` are two of the draw's suggested tickers. This thesis was written before any test.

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
