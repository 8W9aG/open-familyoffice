# Fourteen index commodities, against the sign of their basket's last daily return

Draw `draw-1209142620`: an explore draw for a daily strategy in the futures market. It suggested the softs (`CT`, `SB`, `CC`, `KC`), which no daily rule trades yet. This thesis was written before any test.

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
