# The Volatility Smile

**Citation.** Emanuel Derman (Columbia University, director of its financial engineering program) and Michael B. Miller (Northstar Risk Corp.), with contributions by David Park. *The Volatility Smile*. Wiley Finance, 2016, first edition. ISBN 978-1-118-95916-9 (hardback). A textbook from Derman's Columbia course. Chapter 5 follows Ahmad and Wilmott (2005), and Chapter 6 credits unpublished work by Michael Kamal. Derman co-developed the local volatility model that the book covers. The book states no other conflict.

**Status.** **Planned.** The repo stores option chains from optionsDX (`optionsdx.py`, #240), with each strike's implied volatility and Greeks, but it has no option strategy yet. #482 backtests option positions as this book advises: marked with the smile, hedged by a stated rule, with the hedging error reported.

**Read.** Read on 2026-11-28 from a PDF that the maintainer supplied, 528 pages with a text layer. Three subagents read the whole text, one third each. The equations come through the extraction partly garbled, and the subagents rebuilt the ones below. I checked two results by simulation. The figures weren't read.

## Summary

**Claim.** Black–Scholes–Merton is a quoting convention, not a description of the market. The smile, implied volatility varying with strike, is how the market prices what the model leaves out. Since 1987 it has been a steep skew in equity indices. Local volatility, stochastic volatility and jumps each explain part of it, and none explains all of it.

**Method.** Replication and its costs first, then the models:

- **The P&L of a hedged option** (Ch. 5). Hedged at the realised volatility, an option bought at implied Σ makes V(σ_R) − V(Σ), known at the start. Hedged at the implied volatility, its P&L is ½ ∫ Γ_I S² (σ_R² − Σ²) dt. That depends on the path, because Γ depends on where S is.
- **Discrete hedging** (Ch. 6). The hedging error has a standard deviation of about √(π/4) · σ · vega / √n over n rebalances, or 0.89/√n of an at-the-money option's value.
- **Costs** (Ch. 7). Leland's adjustment moves volatility by about k√(2/(π dt)), down for a long option and up for a short one. Total cost grows as hedging gets more frequent.
- **The models** (Ch. 10–24). Local volatility, with Dupire's formula. Stochastic volatility, with the Hull–White mixing result. Merton's jump diffusion.
- **How the smile moves** (Ch. 18). Sticky strike, sticky moneyness (or delta), and sticky local volatility. Each gives a different delta.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Discrete hedging, at-the-money, n rebalances | error as a share of the option's value | about 0.89/√n, "approximately 9%" at n = 100 |
| One-year ATM call, 20% volatility, cost 0.1%, 1,000 rebalances | expected loss and sd | $1.05 and $0.44 |
| The same, 10 rebalances | expected loss and sd | $0.16 and $2.10 |
| The same, rebalanced when delta moves 0.02 | expected loss and sd | $0.63 and $0.38 |
| S&P 500 at 2,000, one year, skew 0.0001 a point | delta under local volatility | 0.46, against 0.54 under Black–Scholes |
| S&P 500, ∂Σ_ATM/∂S over ∂Σ/∂K, from Kamal and Gatheral (2010) | measured ratio | about 1.5, between sticky strike (1) and sticky local volatility (2) |
| Andersen and Andreasen (2000), S&P 500 skew fitted with jumps | jump rate and mean size | 0.089 a year, 45% |
| Slope of the smile, near the money, one year | bound with no arbitrage | a 1% move in strike moves implied volatility by at most 1.25 points |

## Where the claims go beyond the evidence

**A course's examples, not a test.** Most numbers come from worked examples and simulations on chosen parameters. The book's data are Bloomberg surfaces on a few dates, and it tests no model against later prices except through the studies it cites.

**The risk premium is stated, not measured.** "Implied volatility tends to be greater than realized volatility" is a stylized fact with no time series behind it in the book. The crash premium is an inference. The fitted jumps, 45% at 0.089 a year, are larger than history shows: the worst day was about −20%. That is a reasonable reading, but it isn't a measured premium.

**A slip in the cost example.** The text gives the daily-rebalancing volatility as "15.87% for weekly". The book's own formula gives 15.94% weekly and 15.87% daily, which I checked.

**Credit.** The book is plain about what no model does. Local volatility makes the future short-term skew "too flat". Stochastic volatility can't produce the steep short-dated index skew. Jumps can't be hedged with the stock. It says that calibrating a model "doesn't mean that model is 'correct'".

## Use in this repo

**My check of Chapters 5 and 6.** I simulated a one-year at-the-money call, bought at 20% implied with 25% realised, hedged daily, over 20,000 paths. Its mean P&L was 1.98 per 100 of stock, matching V(25%) − V(20%) = 1.98. Hedged at 25%, the standard deviation was 0.55, which is the discrete-hedging error alone. Hedged at the implied 20%, it was 1.00, because the P&L then depends on the path. With realised equal to implied, the hedging error fell as 1/√n, at 0.440 against the formula's 0.443 for daily hedging.

**A hedged option's backtest has a known noise floor.** A single option hedged daily has an error of about 6% of its value from the rebalancing alone, before any edge. A strategy that sells volatility needs many independent positions before its Sharpe ratio means anything. The harness should report the P&L of hedged option positions with this error, as `metrics.py` does for the Sharpe ratio.

**Mark with the smile, not one volatility.** optionsDX gives each strike's quoted implied volatility at each quote time. A position should be marked at its own strike's volatility, interpolated across strikes where needed. On a day with no quote, the sticky rules give the choice. Sticky strike keeps the strike's volatility, and sticky local volatility moves it by twice the skew. The book's evidence puts the S&P 500 between the two, so a backtest should report how much the result changes under each.

**Charge the hedging, not only the option.** `costs.py` charges each trade. A hedged option strategy also trades the underlying at each rebalance. In the book's figures, the rebalancing rule changes both the cost and the noise: a delta trigger beat daily hedging on both. The rebalancing rule is a choice, and so a trial (`trials.py`).

**A strategy that sells the skew earns a crash premium.** Its backtest may hold no crash. The stress windows of `stress.py` (1998, 2008 and 2020) must be in any such backtest. Expected shortfall (`expected-shortfall.md`) and the tail reports of #8 should be read beside its Sharpe ratio.

**Which models the repo needs.** For vanilla options that are quoted every day, none: the quoted smile marks them. A model is needed only to fill gaps, to hedge, or for options with no quote. The book's advice then is the simplest model that fits and is stable, so local volatility before stochastic volatility or jumps.
