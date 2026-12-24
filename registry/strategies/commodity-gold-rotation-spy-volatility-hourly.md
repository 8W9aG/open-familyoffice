## The claim

Silver and crude oil earn their return while US stocks are calm, and gold holds its value while they are turbulent. So a book that holds SLV and USO in calm hours and GLD in turbulent hours earns a higher Sharpe ratio than GLD, SLV and USO bought and held. Hourly bars of SPY show the change from calm to turbulent within a week.

## Why this test

The draw (`draw-1223235857`) is an explore draw for commodities at the hourly horizon. Its suggested tickers include USO and SLV. The hourly commodity units so far trade a move, an hour of the day, an event or the book's own volatility. None of them rotates between commodities on the stock market's volatility.

Three daily units tested parts of this idea, and all three are rejected:

- `cyclical-commodities-vix-calm` holds agriculture, base metals and energy in calm markets, else bills. Its Sharpe ratio was +0.12 against +0.08.
- `gold-vix-safe-haven` holds gold after a rise in the VIX, else bills. Its Sharpe ratio was −0.03 against GLD's +0.49.
- `gold-vix-safe-haven-spy-rotation` rotates between SPY and gold. Its Sharpe ratio was +0.48 against SPY's +0.51.

I knew these results before I wrote this thesis. They make success unlikely. This unit differs in three ways. It is always in a commodity, so it doesn't give up gold's long rise for bills. It reads realised volatility from hourly bars, not the VIX. And it uses silver and crude oil. It revises none of those units, so it names no `family`.

## The mechanism

Demand for silver and crude oil depends on industry. Financial traders also hold them beside stocks. When stocks turn volatile, these traders reach their risk limits and sell every risky holding. A turbulent week tends to be followed by another, because volatility clusters. So the selling can last longer than the week that starts it.

Gold has little industrial demand, and some stock holders buy it in stress. In the switch, the book sells silver and oil to the traders who still hold them, and buys gold before the later buyers. The ones who lose are the traders who cut their risk late, at worse prices.

## The sources

No source states this rule, so the spec sets no `source`. These pages in `docs/literature/` bear on it:

- **Harvey et al. (2018)**, `impact-of-volatility-targeting.md`: scaling an asset by its own volatility raises the Sharpe ratio of stocks and credit, but not of commodities. This rule reads the stock market's volatility instead.
- **Gorton and Rouwenhorst (2006)**, `commodity-futures-facts.md`: a broad commodity index had a correlation of only 0.05 with stocks a month, and rose in the worst 5% of months for stocks. This is evidence against the thesis. Their data end in 2004, before the funds that this unit holds were listed.

## What the dependency graph says

`docs/tickers/GLD.md` (section 4, `data_through` 2026-12-10) says that the latest build has no usable edge into GLD, and that GLD's correlation with SPY is 0.075. SLV and USO have no report. The draw suggests edges from QQQ to SLV and from euro-area inflation to USO, in the build as of 2020-01-01. This rule uses neither. It uses no edge, and no idea from the GLD report.

## The exact rule

- **Tickers:** GLD, SLV and USO, on hourly bars from `alpha-vantage-intraday`. The rule reads SPY and never holds it.
- **The signal:** the standard deviation of SPY's last 35 hourly returns (five sessions of 7 bars), over that of its last 1,764 (252 sessions), less 1.
- **Turbulent:** the state starts when the signal is above 0.25. It ends when the signal is at or below 0, or when the last bar above 0.25 is 147 bars (21 sessions) old.
- **The book:** GLD at 100% while the state is turbulent. Otherwise SLV and USO at 50% each.
- **Parameters:** `short: 35`, `long: 1764`, `open: 0.25`, `close: 0`, `hold: 147`. The first is the week of `spy-vol-target-hourly`, and the others are a year, a month and round numbers. None is fitted, and no other value was tried.
- **Benchmark:** GLD, SLV and USO bought and held.

## The result expected, and what refutes it

Expected: a Sharpe ratio about equal to the benchmark's. USO lost most of its value over its life, partly from the cost of rolling its futures. A book that is often half in USO carries that loss in calm markets too.

The thesis is refuted if the net Sharpe ratio is at or below the benchmark's, or if the largest drawdown is not smaller.
