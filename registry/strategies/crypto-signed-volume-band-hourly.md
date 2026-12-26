# Bitcoin and ether while a month's volume trades in rising hours

Draw `draw-1226113647`: an explore draw (`strategies`, `crypto`, `hourly`). This thesis is committed before any test.

## The claim

When clearly more of a month's volume trades in rising hours than in falling hours, large buyers are still at work, and the coin goes on rising. So a rule that holds bitcoin or ether only from then until the balance turns beats holding both coins, after costs.

## The mechanism

- **The balance.** Each hour's volume counts as bought when the hour's return is above zero, and as sold when it is below zero. The balance is the bought volume less the sold volume of the last 720 hours, over all their volume. It lies between −1 and +1.
- **Why it should predict a rise.** A large buyer splits an order over days or weeks to hide it and to limit its price impact. So buying pressure persists, and a balance above zero forecasts more buying. Market makers who take the other side don't fully price what is still to come.
- **Why hourly bars.** A daily bar gives one sign to a whole day's volume. The hours of one day can hold both a sale and a larger purchase.
- **Who loses.** Holders who sell to the large buyer early, and market makers who quote before they see the whole order.

## The sources

- **Chordia, T. and Subrahmanyam, A. (2004).** Order imbalance and individual stock returns: theory and evidence. *Journal of Financial Economics* 72(3), 485–518. The main source. It links autocorrelated order imbalances, from traders who split orders, to later returns of US stocks over a day. This run is unattended and reads no web page, so the citation and this account of it come from memory and were not checked. The spec gives the year of publication, and no sample end.
- **Moskowitz, T., Ooi, Y. H. and Pedersen, L. H. (2012).** Time series momentum (`docs/literature/time-series-momentum.md`). The rival explanation: the balance may only repeat the coin's past return.
- **Gârleanu, N. and Pedersen, L. H. (2013).** Dynamic trading with predictable returns and transaction costs (`docs/literature/dynamic-trading-transaction-costs.md`). A trader who pays costs must trade more slowly than the signal moves. So the rule opens at one line and closes at another.
- **Crypto wash trading** (`docs/literature/crypto-wash-trading.md`). Most volume on unregulated exchanges in 2019 was fake. So the rule reads only Coinbase's own volume.

**What is already known here.** `crypto-efficiency-band-hourly`, `crypto-holders-gain-hourly` and `crypto-new-york-session-votes-hourly` are slow, long-only rules on the same two coins. Each cut the drawdown of buy and hold, and none beat its Sharpe ratio. I knew those results when I wrote this. No crypto strategy in the registry reads the direction of volume.

## What the dependency graph says

`docs/tickers/` has no report on BTC-USD or ETH-USD, and the draw suggested no edge. The graph has no series of signed hourly volume. The rule uses no graph edge.

## The exact rule

- **Tickers:** BTC-USD and ETH-USD, Coinbase Exchange's hourly bars. Horizon: hourly. The draw's suggested coins are left out: a list of coins chosen today beyond these two favours survivors (#3684).
- **The signal:** over the last `month: 720` hours, the volume of the hours with a return above zero, less the volume of the hours with a return below zero, over the volume of all the hours.
- **How the spec writes it:** the grammar has no product, so the spec divides each hour's volume by 1 or −1. The sum of volume with falling hours made negative, less the sum with rising hours made negative, is twice the balance above. An hour with no trades or no change counts as neither bought nor sold.
- **Band:** a coin opens long when the signal is above `open: 0.05`, and closes when it is at or below `close: 0`. It also closes when no hour of the last `hold: 720` was above the opening line.
- **Sizing:** each coin has its own half of the book, long only. The rest earns three-month Treasury bills.
- **Benchmark:** the default, the two coins held long.
- **Where the values come from:** none is tuned. The window is 30 days. If each hour's sign were a coin toss and all volumes were equal, the balance would have a standard deviation of 1/√720, or 0.037. Unequal volumes make it larger. So 0.05 is about one standard deviation. The closing line is an even balance.

## The result expected, and what refutes it

**Expected:** fewer than 12 round trips a year for each coin, costs under one third of the Sharpe ratio before costs, and a net Sharpe ratio above the benchmark's.

**Refuted if any of these is true:**

- The mean excess over the benchmark after costs is at or below zero.
- The deflated Sharpe ratio is below the harness's level.

**A check on the mechanism, fixed now.** The write-up runs the same band before costs with each hour counted once in place of its volume, on the same bars. If the volume-weighted Sharpe ratio is not above the unweighted one, volume adds nothing to the count of rising hours. The unweighted rule is a comparison and does not become a unit from this check.
