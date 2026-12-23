# Bitcoin and ether while their recent buyers hold a gain, hourly

Draw `draw-1223123155`: an explore draw (`strategies`, `crypto`, `hourly`). This thesis is committed before any test.

## The claim

When a coin trades above the average price that its buyers of the last 90 days paid, it goes on rising for weeks. So a rule that holds bitcoin or ether only while those buyers have a gain beats holding both coins, after costs.

## The mechanism

- **The buyers' average price.** The volume-weighted average price (VWAP) of the last 2,160 hours is what the average coin traded on Coinbase in that time cost. The close over that price, less 1, is the average gain of those buyers on paper. Hourly bars place each hour's volume at that hour's price, so a day with a crash and a rebound counts at the prices where the coins changed hands.
- **Why a gain predicts a rise.** Many investors sell winners early and keep losers: the disposition effect. While the average holder has a gain, those sales hold the price below its value. The price then drifts up as the sellers run out. While the average holder has a loss, holders who refuse to sell keep the price too high, and it drifts down.
- **Why volume matters.** A simple mean of the price counts a quiet hour as much as a busy one. If the mechanism is true, the price at which many coins changed hands says more than the price at which few did.
- **Who loses.** Holders who sell their winners early, and holders who wait to break even on their losers.

## The sources

- **Grinblatt, M. and Han, B. (2005).** Prospect theory, mental accounting, and momentum. *Journal of Financial Economics* 78(2), 311–339. The main source. It links the disposition effect to momentum through the gain of the average holder of a US stock, measured against a reference price weighted by turnover. This run is unattended and reads no web page, so the citation and this account of it come from memory and were not checked. The spec gives the year of publication, and no sample end.
- **Moskowitz, T., Ooi, Y. H. and Pedersen, L. H. (2012).** Time series momentum (`docs/literature/time-series-momentum.md`). An asset's own past return predicts its next months, in futures.
- **Gârleanu, N. and Pedersen, L. H. (2013).** Dynamic trading with predictable returns and transaction costs (`docs/literature/dynamic-trading-transaction-costs.md`). A trader who pays costs must trade more slowly than the signal moves. So the rule opens at one line and closes at another.
- **Crypto wash trading** (`docs/literature/crypto-wash-trading.md`). Most volume on unregulated exchanges in 2019 was fake. So the rule reads only Coinbase's own volume.

**What is already known here.** `crypto-efficiency-band-hourly` and `crypto-new-york-open-votes-hourly` are slow, long-only trend rules on the same two coins. Both cut the drawdown of buy and hold, and neither beat it. This rule is also a slow trend rule in its shape, and I knew those results when I wrote it. What is new is the volume. No crypto strategy in the registry reads the price that buyers paid.

## What the dependency graph says

`docs/tickers/` has no report on BTC-USD or ETH-USD, and the draw suggested no edge. The graph reads daily closes, so it says nothing on hourly volume. The rule uses no graph edge.

## The exact rule

- **Tickers:** BTC-USD and ETH-USD, Coinbase Exchange's hourly bars. Horizon: hourly. The draw's suggested coins are left out: a list of coins chosen today beyond these two favours survivors (#3684).
- **The buyers' price:** the sum of dollar volume over the last `window: 2160` hours, over the sum of coins traded in the same hours.
- **The signal:** the close over the buyers' price, less 1.
- **Band:** a coin opens long when the signal is above `open: 0.05`, and closes when it is at or below `close: 0`. It also closes when no hour of the last `hold: 2160` was above the opening line.
- **Sizing:** each coin has its own half of the book, long only. The rest earns three-month Treasury bills.
- **Benchmark:** the default, the two coins held long.
- **Where the values come from:** none is tuned. The window is one quarter. The opening line is about twice the cost of a round trip, whose fees alone are 1.8%. The closing line is the point where the average buyer breaks even.

## The result expected, and what refutes it

**Expected:** fewer than 15 round trips a year for each coin, costs under one third of the Sharpe ratio before costs, and a net Sharpe ratio above the benchmark's.

**Refuted if any of these is true:**

- The mean excess over the benchmark after costs is at or below zero.
- The deflated Sharpe ratio is below the harness's level.

**A check on the mechanism, fixed now.** The write-up runs the same band before costs with a simple mean of the close in place of the VWAP, on the same bars. If the VWAP's Sharpe ratio is not above the simple mean's, volume adds nothing, and the rule is only a moving-average trend rule. The mean is a comparison and does not become a unit from this check.
