# Growth-Trend Timing on SPY

## In brief

- **Claim:** Gating a 10-month moving average with real retail sales and industrial production avoids whipsaws while preserving bear-market protection.
- **Rule:** Hold `SPY` unless real retail sales (`RRSFS`) or industrial production (`INDPRO`) falls year-on-year while `SPY` sits below its 210-day average, else hold Treasury bills.
- **Result:** Sharpe +0.74 and +12.8% a year, against SPY's +0.53 and +10.3% a year, from 1993 to 2026, with a drawdown of 28.1% against 55.4%, but UK tax removes its Sharpe lead; candidate.

## Thesis

Price trend filters such as a 10-month moving average avoid protracted bear markets but suffer costly whipsaws during economic expansions. Philosophical Economics (2016) and Allocate Smartly (2019) propose gating the trend filter with two monthly real-activity series: Advance Real Retail and Food Services Sales (`RRSFS`) and the Industrial Production Index (`INDPRO`). When both expand year-on-year, the rule ignores equity drawdowns and stays fully invested in `SPY`. Only when at least one contracts does the 10-month trend filter activate and move the portfolio to three-month Treasury bills (`DTB3`) if `SPY` trades below its moving average.

## Specification

- **Universe:** `SPY` (total return, dividends reinvested) or `DTB3` three-month Treasury bills.
- **Horizon:** Monthly rebalance.
- **Macro gate:** Expansion if `RRSFS >= lag(RRSFS, 12)` and `INDPRO >= lag(INDPRO, 12)`, read strictly point-in-time from ALFRED vintages (`open_familyoffice.store.vintages`).
- **Trend filter:** `price(dividends: reinvested) > mean(price(dividends: reinvested), 210)`.
- **Benchmark:** `SPY` bought and held (monthly reset).
- **Source split:** 2018-12-31 (Allocate Smartly restatement published 2019-01-01).

## Results

Under `PROTOCOL_VERSION = 13` (1993-12-02 to 2026-12-21, 8,319 trading days, IBKR costs, UK tax):

- **Verdict:** `candidate` (caught look-ahead oracle, DSR 1.000 over 1 trial, StepM on alpha passes at 10% FWER, max drawdown −28.0% under 50% cap, mean gross exposure 88.2%, but failed `excess after costs and tax` with a monthly after-tax Sharpe gap of −0.0074 against `SPY`, one-sided $p = 0.5532$).
- **Pre-tax net of IBKR costs:** +12.8% a year (volatility 15.1%, Sharpe +0.74, Sortino +1.06, max drawdown −28.0%) against +10.3% (volatility 18.7%, Sharpe +0.53, max drawdown −55.4%) for `SPY`.
- **Full multiple-testing and vintage audit:** See [`papers/growth-trend-timing/README.md`](../../papers/growth-trend-timing/README.md).
