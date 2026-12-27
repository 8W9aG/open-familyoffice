# S&P 100 GDELT fear-spike reversal with cooled attention

Built for the `SNDK` deep dive to test whether combining GDELT fear spikes with cooled Wikipedia attention and 10-day momentum stabilization captures capitulation reversals across S&P 100 equities including `SNDK`.

## In brief

- **Claim:** Buying S&P 100 stocks after a 2-sigma GDELT fear spike once attention cools and 10-day momentum stabilizes captures reversals.
- **Rule:** Weekly, hold up to ten S&P 100 GDELT stocks with a 2-sigma fear jump in 21 bars, positive 10-day return, and 5-day Wikipedia views under 1.5x the 252-day mean, inverse-vol weighted (20% cap).
- **Result:** Net Sharpe +0.22 vs. +0.93 for `SPY` (2023–2026), +7.0%/yr, DD −21.9%, DSR 0.66; rejected.

## The claim and mechanism

Barber and Odean (2008) and Da, Engelberg, and Gao (2011) link extreme retail attention to overheating and subsequent reversal. On `SNDK`, GDELT article share peaked in 2026Q3 as the stock topped, while fear jumped to 3.67 words per 1,000 during the November 2026 selloff.

## The sources

- Barber, B. M., and Odean, T. (2008). All that glitters: The effect of attention and news on the buying behavior of individual and institutional investors. *Review of Financial Studies* 21(2), 785–818 (`docs/literature/in-search-of-attention.md`).

## The result

**Note, 2026-12-26 (#4316): rerun with better news counts for five companies, still rejected.** The `gdelt` series of BAC, TMUS, CTSH, BKNG and SLB now have the names that GDELT gives these companies, from 2023 on. Before, they missed almost all of the articles (`docs/analyses/gdelt-company-names.md`). On the 934 days that both records share, the net return a year is +6.57%, against +6.31% before. The test now ends on 2026-12-24. Over the whole test, the return a year is +7.0% and the Sharpe ratio is +0.22, against +18.4% and +0.93 for buy-and-hold. The DSR is 0.663 over 1 trial. The numbers below are from the earlier runs.

**Note, 2026-12-23 (#3811): rerun with page titles counted for six brands, still rejected.** The `gdelt` series of AMZN, AAPL, TSLA, UBER, NKE and CSCO now count an article when its page title names the brand, from 2023 on. Before, they missed most of those articles (`docs/analyses/gdelt-title-match.md`). On the 933 days that both records share, the net return a year is +6.66%, against +7.76% before. The test now ends on 2026-12-22. Over the whole test, the return a year is +6.6% and the Sharpe ratio is +0.19, against +17.9% and +0.90 for buy-and-hold. The DSR is 0.645 over 1 trial. The numbers below are from the earlier runs.

`scripts/backtest.py sp100-gdelt-attention-exhaustion` ran from 2023-04-04 to 2026-12-21 (933 periods) against `SPY` with one trial.

**Verdict label: rejected.** Net annualized return was +7.7% (total +31.9%, Sharpe +0.26, Sortino +0.37, volatility 13.7%, max drawdown −22.1%, turnover 33.7%, DSR 0.69) against +18.0% a year (Sharpe +0.91, max drawdown −18.8%) for `SPY`.

**What the result means.** Weekly turnover of 33.7% eroded gross returns and the short 3.7-year GDELT sample trailed `SPY` materially. Simpler weekly attention ranking (`sp100-attention`, Sharpe 0.79, `candidate`) outperforms combining fear jumps with short-horizon momentum filters.
