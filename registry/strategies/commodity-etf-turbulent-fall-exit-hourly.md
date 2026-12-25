# Gold, silver and crude oil ETFs, each sold only while it is turbulent and falling, hourly

## The claim

A book of GLD (gold), SLV (silver) and USO (front-month WTI crude oil futures) earns a higher Sharpe ratio than the three bought and held, and a smaller drawdown, when it does two things. It weights each fund by the inverse of its volatility over a year. And it moves a fund's share to bills only while that fund is both turbulent and falling, never because it is turbulent alone.

## Why this revision

This revises `commodity-etf-vol-target-hourly` (`family: commodity-etf-vol-target-hourly`), for `draw-1225125245`. The parent held the three in equal shares and scaled the whole book to a 12% volatility on a week of hourly bars. It was rejected: a Sharpe ratio of +0.25 against buy and hold's +0.30, and a drawdown of 56% against 59%. Its write-up points to three causes, and each part of this rule answers one:

- **The scale sold in rallies too.** The write-up says that gold's volatility often rises when its price rises, so the scale cut some of its gains. Here, a fund is cut only when its price is also lower than a quarter earlier.
- **The scale acted on the whole book.** A turbulent week in crude oil cut gold as well. Here, each fund's state is its own, and a cut fund's share goes to bills, not to the other two.
- **The equal share kept a third of the book in USO,** and bought more as it fell. Here, the share is proportional to 1/σ over a year, so the most volatile fund holds the least.

The volatility target is gone. So two things change from the parent, the weights and the reason to cut, and one result can't tell which of them made a difference.

## The mechanism

Harvey et al. (2018) explain why scaling by volatility helps stocks: volatility rises after losses, so the scale sells after losses, which works like momentum. Commodities have no such steady link, so a scale sells about as often after gains, and they find no gain in the Sharpe ratio. This rule puts the missing link in by hand. It acts on volatility only when the price has fallen.

A commodity can fall for months in a glut, because supply takes long to close. Producers must keep selling, and holders with borrowed money are forced out as the volatility raises their margin. While that lasts, a fund that holds futures falls and also pays to roll them. A turbulent rise is different: it is often a shortage, or a flight to gold, and the rule keeps it. The ones who lose are the holders who keep buying a falling fund back to a fixed share.

## The sources

- **Main source:** Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The impact of volatility targeting", in `docs/literature/impact-of-volatility-targeting.md`. Its data end in 2017 and it was published in 2018. It gives the mechanism, not this rule.
- **Moskowitz, Ooi and Pedersen (2012)**, `docs/literature/time-series-momentum.md`, for trends in a market's own past return.
- **Gorton and Rouwenhorst (2006)**, `docs/literature/commodity-futures-facts.md`, on the roll yield, which turned negative in later years.

## What I knew before the test

This rule comes from hindsight, so its test is weaker than a new idea's:

- The parent's write-up reads the full span to December 2026.
- `commodity-gold-rotation-spy-volatility-hourly` split the same three funds by the volatility of **SPY** after its test. In turbulent bars, USO lost 31% a year and gold rose. I read that split. This rule reads each fund's own volatility and not SPY's, but the two overlap in 2008 and 2020.
- `time-series-momentum-long-commodities` and `commodity-etf-trend-filter` hold commodity funds by trend alone. Both are rejected, with Sharpe ratios of +0.24 and +0.21. So a trend by itself is not enough.

## What the dependency graph says

`docs/tickers/GLD.md` (section 4, `data_through` 2026-12-10) says that the latest build has no usable edge into GLD. SLV and USO have no report. This rule uses no edge. The same section says that gold's mean return was not negative in its most turbulent market condition, which agrees with keeping gold in a turbulent rise.

## The exact rule

- **Tickers:** GLD, SLV and USO, on hourly bars from `alpha-vantage-intraday`.
- **Shares:** each hour, weights of 1/σ, from each fund's last 1,764 hourly returns (252 sessions of 7 bars), that sum to 1. A held share stays while its target is within 25% of it.
- **Turbulent:** the volatility of a fund's last 35 hourly returns (a week), over that of its last 1,764, less 1. The state starts when this is above 0.25. It ends when it is at or below 0, or when the last bar above 0.25 is 147 bars (21 sessions) old.
- **Falling:** the fund's close is below its close 441 bars (63 sessions) before.
- **The cut:** while a fund is turbulent and falling, its share is 0 and that money is in three-month Treasury bills. The other two keep their shares.
- **Parameters:** `short: 35` and `buffer: 0.25` are the parent's. `long: 1764`, `open: 0.25`, `close: 0` and `hold: 147` are those of `commodity-gold-rotation-spy-volatility-hourly`. `quarter: 441` is a round number. None is fitted, and no other value was tried.
- **Benchmark:** GLD, SLV and USO bought and held.

## The result expected, and what refutes it

Expected: a drawdown well below 59%, because the book holds less USO, and a Sharpe ratio a little above buy and hold's. Much of any gain may come from the weights, which hold more gold in a span when gold rose the most.

Any one of these refutes the thesis:

- The Sharpe ratio after costs is at or below buy and hold's.
- The largest drawdown is not smaller than buy and hold's.
- The exposure null does not support the timing (p above 0.10). Then the weights did the work, and the cut did not.
