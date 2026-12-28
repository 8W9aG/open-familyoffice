# US property shares, half on a wide dividend yield spread and half on their own momentum

Draw `draw-1228064000`: an explore draw for a monthly strategy in the real estate market. This thesis is committed before any test.

## The claim

Put half of the book in `IYR` while its dividend yield is high against the ten-year Treasury yield, compared with the last five years. Put the other half in `IYR` while its own return over 12 months, without the last month, is above zero. Each half that is off holds three-month Treasury bills. After costs, this rule earns a higher Sharpe ratio than `IYR` held, with a much smaller drawdown.

## The mechanism

- **Value.** A US REIT must pay out at least 90% of its taxable income, so its dividend follows its rents closely. For most companies, share buybacks make the dividend yield a poor measure of value. For a REIT the measure stays good. A buyer who wants income compares that yield with a Treasury yield. When the gap is wide against its own past, the price is low for the income that it buys, and the holder is paid more for the risk.
- **Momentum.** A low price can fall further. REITs borrow a lot, so a credit contraction makes a cheap REIT cheaper for a year or more. The price trend is negative in such a fall, so the momentum half is then in bills.
- **Both.** The two signals tend to disagree. Value buys after a fall, and momentum sells after one. So the sum should have a smoother return than either.

The ones who lose are the holders who sell property shares after a fall, when the yield is highest, and those who buy them for income when the yield is close to a Treasury yield.

**The reasons for doubt.**

- The yield uses the dividends of the past year. In a recession REITs cut them, so a high yield can be false. This was so in 2009.
- A Treasury yield is nominal, and rents rise with prices. So part of the gap is expected inflation, and not value.
- The value signal changes slowly. In 20 years it gives few independent bets.
- Each rule on REITs and interest rates in this repository was rejected, such as `vnq-real-yield` and `vnq-rate-cap-trend`. Those rules read the direction or the level of a yield. None compared the yield of the REITs with it.
- `hyg-baa-value-momentum` has the same form on high-yield bonds. It beat its benchmark's Sharpe ratio and was still rejected.

## The sources

- **Main source:** [Asness, Moskowitz and Pedersen (2013)](../../docs/literature/value-momentum-everywhere.md), "Value and Momentum Everywhere". Its data end in July 2011, and it was published in June 2013. It finds that value and momentum each pay in eight markets, that they are negatively correlated, and that the combination is better than either. It ranks assets against each other and doesn't time one asset, so this rule extends it. It has no test on REITs.
- [Boudoukh and others (2007)](../../docs/literature/payout-yield-asset-pricing.md): the dividend yield stopped predicting returns because companies moved to buybacks. That is why the test is on REITs. The page rests on the abstract and on secondary summaries.
- [Banati and others (2015)](../../docs/literature/reit-interest-rate-risk.md) and [Pierzak (2025)](../../docs/literature/reits-rising-falling-rates.md): the direction of yields does not time REITs, and their worst falls come in recessions. So the rule needs the momentum half.

The payout rule for REITs and the mechanism are my own statements, with no source page here.

**What was known before the test.** I knew that US property shares fell very far from 2007 to 2009, and fell again in 2020 and 2022. I also knew roughly that REIT yields were low against Treasury yields in 2007 and from 2022. So the backtest is not out of sample, and the deflated Sharpe ratio doesn't count that knowledge.

## What the dependency graph says

The latest build in `registry/graphs/all.json` names no edge for `IYR`, and `IYR` has no research report. The report on `VNQ`, a similar fund, says that no usable edge exists for it (`data_through: 2026-12-24`). The rule uses no edge, so the graph gives it no support.

## The exact rule

- **Ticker:** `IYR` (iShares U.S. Real Estate ETF), on daily bars from Yahoo Finance. It lists from June 2000, four years before `VNQ`. The draw suggested `SCHH`, `XLRE` and `REET`, but they list in 2011 or later, so a five-year mean would leave them no large property fall before 2020.
- **Series:** FRED's `DGS10`, the ten-year Treasury yield, as known at each bar.
- **Horizon:** monthly, from the draw.
- **Dividend yield:** the sum of the dividends over the last 252 bars, divided by the close. A day's dividend is the day's return with dividends less its price return, times the close of the day before.
- **Value half:** on when the dividend yield less the Treasury yield is above its own mean over 1,260 bars (about five years).
- **Momentum half:** on when the return with dividends reinvested, from 252 to 21 bars back, is above 0.
- **Sizing:** each half that is on puts 50% of the book in `IYR`. The rest is in three-month Treasury bills. There is no volatility target.
- **Benchmark:** `IYR` bought and held.

All windows come unchanged from `hyg-baa-value-momentum`, so nobody fitted them to REITs. No other value is tried.

## The result expected, and what refutes it

Expected: a mean exposure between 50% and 70%, a drawdown of 35% to 45% against 65% to 75% for `IYR`, and less than a fifth of the Sharpe ratio before costs lost to costs.

The thesis is refuted if one of these is true:

- The Sharpe ratio after costs is at or below that of `IYR` held.
- The deflated Sharpe ratio is below 0.95, or StepM does not reject zero alpha.
- After months with a wide yield spread, `IYR` earned no more over bills than after months with a narrow one. The value half then adds nothing.
- The two halves are on together more often than chance gives. Then they do not offset each other.
