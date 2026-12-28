# Bitcoin and ether, except when stock-market stress reaches them

Draw `draw-1228080457`: an explore draw (`strategies`, `crypto`, `hourly`). This thesis is committed before any test.

## The claim

Hold bitcoin and ether, each in half of the book. Sell a coin only while two things are true at once: the VIX curve is inverted, and the coin is below its own mean of the last 30 days. This earns a higher Sharpe ratio after costs than holding both coins, and a smaller drawdown.

## The mechanism

- **The curve finds the stress.** The VIX prices one month of S&P 500 protection, and Cboe's three-month index prices three. The VIX is above the longer index only when investors pay more for protection now than for later. That happens in few spells, mostly in fast stock-market falls.
- **Why it matters to coins.** Since 2020, funds and leveraged traders hold both stocks and coins. When stocks fall fast, they cut risk in both, and margin calls force more sales of coins. Forced sales take days, so a fall can go on after the signal is public.
- **The coin's own price confirms it.** Some stock-market stress never reaches the coins. A coin above its 30-day mean has not been sold, so the rule keeps it.
- **Why hourly bars.** Coins trade at night and at weekends, while the curve stays the same. The rule can leave, or come back, in any hour in which the coin crosses its mean. It need not wait for a daily close.
- **Who loses.** Holders with borrowed money, who must sell into the fall, and those who buy from them too early.

**The case against it.** An inverted curve often marks the worst day, and the rebound comes next. FRED posts the curve late, so the rule can sell after the fall and miss the rebound. A coin's cross of its mean can also repeat many times in one spell, and each cross pays Coinbase's fees.

## The sources

- **Iyer, T. (2022).** Cryptic connections: spillovers between crypto and equity markets. IMF Global Financial Stability Note 2022/001, published on 11 January 2022. The date and the finding come from this registry's `crypto-vix-calm`, which rests on the same note: spillovers between bitcoin and stock markets rose after the start of COVID-19. This unattended run did not read the note again. The note tests no trading rule and no volatility curve.
- **Bollerslev, Tauchen and Zhou (2009)** (`docs/literature/expected-stock-returns-variance-risk-premia.md`). The contrary view: dear protection predicts higher stock returns over the next quarter.
- **Moskowitz, Ooi and Pedersen (2012)** (`docs/literature/time-series-momentum.md`). The support for reading the coin's own trend.

**What is already known here.** `crypto-vix-calm` holds the same coins while the VIX is below its yearly median, checked monthly. It is a candidate that did not beat its benchmark's Sharpe ratio. That rule reads the VIX's level and is out about half of the time. This rule reads the curve's shape and should be out rarely, so it starts its own family. `put-write-vix-curve` and its revisions left put-writing on an inverted curve, and missed rebounds. I knew these results, and the crypto falls of March 2020 and 2022, when I wrote this. The trial count does not cover that hindsight.

## What the dependency graph says

`docs/tickers/` has no report on BTC-USD or ETH-USD, and the draw suggested no edge. The rule uses no graph edge.

## The exact rule

- **Tickers:** BTC-USD and ETH-USD, on Coinbase Exchange's hourly bars. The draw's suggested coins are left out: a list of coins chosen today beyond these two favours survivors (#3684).
- **Horizon:** hourly. The rule checks at the start of each hour.
- **The stress:** FRED's `VIXCLS` is at or above FRED's `VXVCLS`. The harness reads each value only from the time that it counts FRED's post as public, at the end of the next business day. So this half of the signal moves at most once a day, and is more than a day old.
- **The confirmation:** the coin's last hourly close is at or below its mean over `month: 720` hourly bars.
- **Position:** a coin is held unless both are true. Each coin has its own half of the book (`half: 0.5`), long only. The rest earns three-month Treasury bills. Before ether lists, bitcoin has only its half.
- **Buffer:** a held share stays when its target differs from it by at most `buffer: 0.10` of its size, so small drifts pay no fee.
- **Benchmark:** the default, the two coins held long.
- **Where the values come from:** none is tuned. The curve's line is where it inverts. 720 hours are 30 days, the VIX's own horizon. I will try no other value in this draw.

## The result expected, and what refutes it

**Expected:** out of each coin in under 10% of hours, a return a year near the benchmark's, and a drawdown that is smaller by at least 10 points.

**Refuted if any of these is true:**

- The net Sharpe ratio is at or below that of buy and hold.
- The maximum drawdown is not smaller than that of buy and hold.
- The coins' mean return over the hours that the rule is out is above the bills' return. Then the exits themselves lose.

**A check on the mechanism, fixed now.** The write-up compares, before costs, the coins' mean hourly return in three sets of hours: both conditions true, only the curve inverted, and only the coin below its mean. If the hours with both true are not the worst of the three, the two conditions add nothing to each other. This comparison makes no new unit.
