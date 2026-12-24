# This project's subjects

The `literature-review` skill reads this file. It names the subjects that a review looks for.

Ask the reading subagent what the work says about each of these, where it bears on them:

- **Evaluation of strategies and portfolios:** backtest overfitting, multiple testing, cross-validation for time series, walk-forward tests, parameter sensitivity, out-of-sample decay, and paper or forward trading.
- **Risk-return metrics and their statistics:** Sortino, Sharpe, drawdown, CVaR, capital efficiency, and the error of each estimate.
- **Costs, capacity and tax:** transaction costs, slippage, fees, capacity, and returns after tax under named tax regimes.
- **Strategy construction:** quantitative methods, and qualitative ones, such as forecasts, judgement and narratives.
- **Portfolio construction:** how to combine a pool of strategies, and how to judge the combination.
- **The markets:** equities, bonds, FX, commodities, crypto, sports betting, prediction markets, futures, options and futures options. They also include event-driven and catalyst strategies, such as earnings, mergers and scheduled news. Note what is particular to each market's data, costs, efficiency and evaluation.
- **Soundness:** how a backtest and a paper trade show that a strategy is sound in each market, which feeds the evaluation harness (#87).
- **Data:** free and paid datasets, point-in-time data, survivorship, and data quality.

## Making a qualitative method testable

A work with no formula still bears on strategy construction when its judgement can become something the harness tests (#751). For each qualitative method, the review asks which of these forms fits:

- **A checklist scored on point-in-time data.** Each criterion becomes a test on data as it was known then. An example is Graham's criteria on the SEC's XBRL fundamentals (`registry/datasets/sec-xbrl.yaml`, #473), each value read as of its filing date.
- **A language model's reading of dated text.** Filings, letters or news, each read as of its date. Test it only after the model's release, and keep `verdict.py`'s leakage note. Masked inputs (#419, #420) don't stand in for that test. A model can still date masked text, and its skill falls to chance on the texts it misdates (`undated-but-datable.md`). A masked run can only measure the leak, with accuracy split by whether the model dates each text to the right year. `real-time-versus-replay.md` measures how far a replay overstates.
- **A stated forecast with a probability.** Score it with a proper scoring rule (`open_familyoffice/evaluation/stats/scoring.py`, #109).
- **Expert cues with unit weights.** A few cues, each signed in advance, added with equal weights (Dawes, `improper-linear-models.md`, #421).

For each form that fits, the review names the data it needs and whether a registered dataset has it. It also says which parts of the judgement can't be made testable, and why. Some judgements are about the investor, not the asset, such as knowing the edge of one's competence.

An off-topic work is one with no bearing on how this project builds, evaluates or paper trades a strategy or a portfolio.
