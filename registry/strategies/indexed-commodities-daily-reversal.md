# Fourteen index commodities, against the sign of their basket's last daily return

Draw `draw-1209142620`: an explore draw for a daily strategy in the futures market. It suggested the softs (`CT`, `SB`, `CC`, `KC`), which no daily rule trades yet. This thesis was written before any test.

## In brief

- **Claim:** Index commodities as a group move against their last daily return, so a basket held against that return's sign earns more than bills.
- **Rule:** Each day, hold fourteen index futures short in equal shares after their summed daily return was above 0, and long after it was below 0.
- **Result:** Return −95.3% a year against bills' +1.8% from 2001 to 2026, Sharpe −11.53, with a drawdown of 100%; rejected.

## The claim

The commodities in the big commodity indices (the S&P GSCI and the Bloomberg Commodity Index) move against their last daily return as a group. After a day on which an equal-weighted basket of them rose, the basket falls on average, and after a day on which it fell, it rises. A rule that holds the basket short after an up day and long after a down day earns more than bills, after costs.

## The mechanism

Index funds, index swaps and commodity ETFs buy and sell every commodity in an index at once. Their flows push all the index commodities together, also when no news about any one of them came. So part of a day's move in the index commodities is noise that comes from the flows, not from supply or demand, and prices overshoot. The next days correct the overshoot. Who loses: the index investors who trade on the day of the push and pay the overshoot, and the momentum traders who follow it. Who earns: the liquidity providers who take the other side.

## The sources

- **Main source:** Da, Z., Tang, K., Tao, Y. and Yang, L. (2023). "Financialization and Commodity Markets Serial Dependence." *Management Science* 70(4), pp. 2122–2143, doi:10.1287/mnsc.2023.4797. It was received on 5 January 2022 and published online on 18 May 2023 (`published: 2023-05-18`). Its trading tests use daily data "ranging from January 3, 2006, to November 6, 2018" (`sample_end: 2018-11-06`). The paper finds negative daily return autocorrelations "only among commodities in that index", and that this autocorrelation "goes beyond one day". Its Table 3 sells the GSCI or the BCOM after an up day and buys it after a down day, with a position of the size of the last return. After costs, the annual Sharpe ratio is 0.45 for the GSCI and 0.31 for the BCOM, from 2006 to 2018. The paper's nonindexed commodities show continuation, not reversal.
- The text was read from the authors' copy at the University of Notre Dame.

## The exact rule

- **Tickers:** the fourteen registered futures that the paper's Table 1 calls indexed (in both the GSCI and the BCOM): `CL`, `HO`, `NG` (energy), `ZC`, `ZS`, `ZW` (grains), `LE`, `HE` (livestock), `GC`, `HG`, `SI` (metals), and `CT`, `KC`, `SB` (softs). Gasoline (`RB`), the paper's fifteenth indexed commodity, is not registered. Cocoa (`CC`) is in the GSCI only, so the paper calls it neither indexed nor nonindexed, and the rule doesn't hold it.
- **Signal:** the sum of the fourteen contracts' last one-day returns, `return(ticker(X), day)` with `day: 1`. This is the equal-weighted basket's last daily return, times 14. The score of each contract is the negative of this sum, so every contract has the same score.
- **Sizing:** `side: sign`, equal weights, gross 1. So the rule holds all fourteen short, each at 1/14, after the basket rose, and all fourteen long after it fell.
- **Rebalance:** daily (`horizon: daily`), at the close.
- **The delay:** the paper's position is set at the close that ends the last return, and earns the next day's return. The harness can't fill at the close that the rule reads: a daily rule reads the closes to day d − 1 and fills at day d's close (`registry/README.md`, *When a rule acts*). `fill: open` doesn't apply to futures. So this rule earns the return two days after the signal's day, not one. The paper says the reversal "goes beyond one day", so this is a test of that second day. It is not a test of the paper's own one-day rule.
- **Benchmark:** cash (DTB3), because the rule is long or short the basket by turns.
- **Data:** Yahoo's continuous front-month series, which roll on an unstated day (#464). A roll day's return holds the gap between two contracts, so it adds noise to the signal on that day.

## The result expected, and what refutes it

Expected: a small positive Sharpe ratio after costs, below the paper's 0.31 to 0.45, because the rule trades a day late and on all fourteen contracts.

Refuted if the net Sharpe ratio over bills is not above 0 for the whole sample, or if it is not above 0 after the source's sample end (6 November 2018), or if the strategy fails the deflated Sharpe ratio.

## The test

`uv run python scripts/backtest.py indexed-commodities-daily-reversal`, one trial, on Yahoo's daily front-month series from 6 March 2001 to 9 December 2026 (6,496 days). The record is `backtests/indexed-commodities-daily-reversal.json`.

| | The rule, net | Three-month bills (`DTB3`) |
| --- | --- | --- |
| Return a year | −95.2% | +1.8% |
| Sharpe ratio | −11.82 | |
| Max drawdown | 100% | |
| Turnover a day | 0.96 of the book | |

The verdict is **rejected**: its mean excess over bills is −1.19% a day, and the DSR is 0.00. The `trading speed` check says that costs take 10,396% of its Sharpe ratio before costs. So the rule earned a Sharpe ratio of about +0.1 before costs, and the costs took all of that and the capital with it.

**After the source.** The split is at the paper's sample end, 6 November 2018. The Sharpe ratio is −11.44 before it (4,459 days) and −12.45 after it (2,037 days). Net of costs, the edge didn't hold on either side.

**Did the thesis hold?** No. Three results refute it, and only the first one depends on the costs:

1. **The costs.** The harness has no quoted spread for a futures ticker, so it estimates each month's spread from the daily ranges (`spreads.py`). For these fourteen contracts, the medians of the estimates are from 28 bp (`LE`) to 113 bp (`NG`), about 60 bp across the fourteen. A front-month contract's quoted spread is about one tick, and the paper charges 1.04 bp (GSCI) and 1.26 bp (BCOM). This overstatement is #1659, with a comment from this run. With these costs, no daily rule on these futures can pass.
2. **The return before costs is too small to pay even one tick.** A check outside the harness, on the same closes, takes the equal-weighted basket's daily return and holds it against the sign of the return two days back, as the rule does. Before costs it earned −4.2% a year (Sharpe −0.32) from 2001 to 2005, +1.8% a year (Sharpe +0.11) from 2006 to the sample end, and +2.2% a year (Sharpe +0.15) after it. The rule turns the book over about once a day, so at one tick a trade it pays about 3% to 4% a year. That is more than it earns.
3. **The basket has no reversal at the paper's own lag.** In the same check, the basket's first-order daily autocorrelation over 2001 to 2026 is +0.018, not negative, and the second-order is +0.011. Held against the sign of the last day's return, with no delay, the basket lost 5.2% a year before costs from 2006 to 2018 (Sharpe −0.33). So the equal-weighted basket of front-month contracts doesn't show the paper's result. The paper trades the GSCI and the BCOM, which weight energy far more than 1/14, and which roll on a stated schedule. These checks are not harness trials, and they don't change the verdict.

## What the unit had to do without

- **The paper's own timing.** The harness fills one close after the newest close that a rule reads, and `fill: open` doesn't apply to futures. Yahoo's daily open of a future is the evening reopen of the electronic session, not 09:30 in New York, so a fill at the open wouldn't be right for futures either. The rule tests the second day after the signal, not the first.
- **The index weights.** The rule holds 1/14 of each contract. The GSCI and the BCOM weight by production and by trading volume.
- **A stated roll.** Yahoo's continuous series roll on an unstated day (#464). Each roll puts a jump into the day's return, and the signal reads it. The paper's gasoline contract (`RB`) isn't registered.
- **A quoted spread** for each futures ticker (#1659).

## Datasets that would make it better

Recorded under `wanted` in the YAML: back-adjusted continuous futures with a stated roll, and the gasoline contract, from Norgate Data (paid).

## Literature issues opened

- Da, Tang, Tao and Yang (2023), the main source: #2394.
