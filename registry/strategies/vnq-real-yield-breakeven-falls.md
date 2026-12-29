# REITs out only when the real yield rises and priced inflation falls

Draw `draw-1229094115`: a revise draw for a daily strategy in the real estate market. It revises `vnq-real-yield`, in that unit's family. This thesis was written before any test.

## What failed in `vnq-real-yield`

`vnq-real-yield` held `VNQ` each day when the 10-year TIPS yield (`DFII10`) was below its level 20 daily bars before, and bills otherwise. Its verdict is `rejected`, for two reasons:

- **It treated every rise in the yield as bad for REITs.** It left `VNQ` on about half of the days, and those days were no worse than the others.
- **It switched too often.** Costs took 125% of its Sharpe ratio before costs.

Two later trials fixed the costs, but not the first fault. Both are `rejected`:

- **`vnq-real-yield-shock-band`** left only after a rise of more than 0.5 points in 126 days. `VNQ` still beat bills in 8 of its 14 spells in bills.
- **`vnq-real-yield-unpaid-rise`** left when the yield rose and `VNQ` was in a downtrend. `VNQ` beat bills in 17 of its 20 spells. The price told the rule only that `VNQ` had already fallen. Its write-up asks for a measure of growth that does not read the price of `VNQ`.

An open draft, `vnq-real-yield-shock-claims` (PR #4840), tries jobless claims as that measure. It has no result yet. This trial tries another measure, from the bond market.

## The claim

A rise in the real yield hurts REITs when the bond market lowers its price of inflation at the same time. So hold `VNQ` by default, and move to bills only while both of these are true:

1. The real yield is higher than six months ago.
2. The 10-year breakeven inflation rate (`T10YIE`) is lower than six months ago.

This rule has a higher Sharpe ratio after costs and tax than `VNQ`, and a smaller drawdown.

## The mechanism

A nominal yield is the real yield plus the breakeven rate. So a rise in the real yield comes in one of two forms:

- **With a rising breakeven,** the market expects more demand and higher prices. Rents, occupancy and the cost to build a rival property rise too. They can pay for the higher discount rate.
- **With a falling breakeven,** money is tighter and nothing pays for it. The real cost of a REIT's debt rises, and the market expects its rents to grow more slowly. Both parts of the value, the rent and the capitalisation rate, move against the holder.

The effect can last. Appraisals follow past sales, leases reset over years, and a REIT refinances its debt over years. So the squeeze reaches earnings and dividends late. The traders who lose to the rule are those who hold REITs for the dividend while real money gets tighter.

**The main weakness.** The breakeven also holds a premium for the poor trading of TIPS. In a rush for cash, the TIPS yield rises and the breakeven falls, with no change in expected inflation. So in a crisis both conditions can come true for a reason that is not the thesis's. That can still be a good time to leave REITs, but it is not evidence for the mechanism.

## The sources

- **Main source:** Reid, B. (2018-04-25). *For Real Estate, All Rate Rises Are Not Created Equal.* MSCI (issue #4747), as `vnq-real-yield-unpaid-rise` read and quotes it. It says that the cause of a rise in rates matters more than the rise. Rises with strong growth help listed REITs, and rises into weak growth hurt them. These are model scenarios, not a backtest. The page gives no last day for its data, so the spec gives only the day of publication. It proposes no rule: the use of the breakeven is this thesis's own.
- **Pierzak (2025),** Nareit ([review](../../docs/literature/reits-rising-falling-rates.md)): REITs gained about as often while yields rose as while they fell. The review says that a test of growth must use a measure that markets price, or a series as first released. The breakeven is a market price.
- **D'Amico, Kim and Wei (2018)** ([review](../../docs/literature/tips-from-tips.md)): the evidence against a simple reading of the breakeven. In their model, the trading premium of TIPS carries 80% of the variance of 63-day changes in the breakeven, by the review's own count, and expected inflation 18%.
- **Banati, van Hofwegen, Wander and Tremblay (2015)** ([review](../../docs/literature/reit-interest-rate-risk.md)): the interest rate risk of REITs, as `vnq-real-yield` describes it.

This run was unattended and read no new outside source.

**What was known before the test.** The author had read the spells in bills of both later trials, and the reports on `VNQ`, `DFII10` and `T10YIE`. So the author knew that `VNQ` fell in 2008 and 2022, that the breakeven collapsed in late 2008, and that it peaked in April 2022. This idea carries that hindsight, and the deflated Sharpe ratio doesn't count it. The report on `T10YIE` also says that its direction failed as a gate on commodities, Treasuries and crypto in five units. No unit has read it together with the real yield, or on REITs.

## What the dependency graph says

The reports on `VNQ`, `DFII10` and `T10YIE` (`docs/tickers/`) each say that the latest graph records no usable edge for the series. So the thesis uses no edge, and the graph gives it no support.

## The exact rule

- **Ticker:** `VNQ`, from Yahoo Finance's daily bars.
- **Series:** FRED's `DFII10` and `T10YIE`, as known at each time (ALFRED's vintages).
- **Horizon:** daily, from the draw.
- **The real yield rises:** the mean of the last `smooth: 21` values of `DFII10` is above the same mean `lookback: 126` values before.
- **Priced inflation falls:** the mean of the last `smooth: 21` values of `T10YIE` is below the same mean `lookback: 126` values before.
- **Out:** hold bills while both are true. **In:** hold `VNQ` with the whole book on every other day.
- **Benchmark:** `VNQ` bought and held.

No number was tuned. Both windows, and the first condition, are those of `vnq-real-yield-unpaid-rise`. The only change from that trial is the second condition. There is one trial, with these values.

## The result expected, and what refutes it

Expected: `VNQ` is held on 70% to 85% of the days, with fewer than 40 spells in bills. The rule is out for most of the autumn of 2008 and the second half of 2022. It is slow, so it will miss the start of each fall.

Refuted if any of these is true:

- The Sharpe ratio after costs and tax is at or below that of `VNQ`.
- `VNQ` beats bills in half or more of the spells in bills. Then the breakeven does not tell a bad rise from a good one, which is the claim.
- The gain disappears without 2008 and 2009. Then it rests on the one episode in which the breakeven is known to mislead.
