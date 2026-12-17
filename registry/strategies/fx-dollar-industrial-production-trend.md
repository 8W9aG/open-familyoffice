# The dollar and US industrial production, once the dollar stops rising

Draw `draw-1217152731`: a revise draw for a quarterly strategy in the fx market, on `fx-dollar-industrial-production`. This thesis was written before any test.

## The claim

`fx-dollar-industrial-production` held EURUSD, GBPUSD, AUDUSD and NZDUSD long when 12-month US industrial production growth was below its ten-year mean, and short when it was above. It was rejected: Sharpe +0.04 against the benchmark's +0.01, deflated Sharpe ratio 0.584. Its write-up found that the losses came where the thesis feared: the rule bought foreign currencies as output fell in 2008 and in early 2020, while the dollar still rose.

This revision takes a side on output growth only when the pair's own trend agrees. At the start of each quarter, a pair is held long when output growth is below its mean and the pair rose over the last three months. It is held short when output growth is above its mean and the pair fell over the last three months. Otherwise the pair is not held. The claim is that this rule's net Sharpe ratio is above 0, above the four pairs bought and held, and above the parent's +0.04.

## The mechanism

The paper's premium is paid for the risk that a US downturn gets worse. At the start of a downturn, investors run to the dollar whatever its price, and the premium is not yet there to earn. It is paid when the rush ends and the dollar turns down while the premium is still high. A pair's three-month rise says that the rush has ended for that currency. So the gate keeps the part of the signal that the paper is about, and leaves out the flight to safety at the start of a crisis. The same holds the other way in a boom: the dollar's premium is earned once the dollar has begun to rise.

Those who lose are the investors who still hold dollars bought in the panic after it ends, and those who buy foreign currencies late in a boom.

## The sources

- Lustig, Roussanov and Verdelhan (2014), "Countercyclical currency risk premia", *Journal of Financial Economics* 111(3), 527–553, as `fx-dollar-industrial-production` read it. **Sample end 2010-06-30. Published 2014.** The backtest is split at the sample end.
- `fx-dollar-industrial-production`, the parent, and its write-up. The gate is an idea from that write-up, which read the parent's quarterly returns after its test. So the idea has hindsight of the 2008 and 2020 quarters. The spec counts it as a trial in the parent's family for that reason, and the test after 2010-06-30 is the part with less of it. The 2020 quarters are still in that part, so even that part is not free of hindsight.
- The three-month trend of each pair is plain time-series momentum. No new paper is cited for it, and no window other than three months will be tried.

## What the dependency graph says

No ticker report exists for EURUSD, GBPUSD, AUDUSD or NZDUSD in `docs/tickers/`. `registry/graphs/suggested-edges.json` has two edges from FRED's INDPRO, to GM and to NOW, and none to a currency pair. So the thesis uses no graph edge, and neither agrees nor disagrees with one.

## The exact rule

- Tickers: EURUSD, GBPUSD, AUDUSD and NZDUSD, each with its quoted spread, its two short rates as carry and IBKR's FX commission. Each quotes the foreign currency in dollars, so a long position is long the foreign currency.
- Horizon: quarterly, on daily bars.
- Output signal, as in the parent: FRED's `INDPRO`, read as known at the bar. Growth is its change over `year` = 12 monthly values. The output score is the mean of growth over the last `cycle` = 120 monthly values less the last growth, above 0 when growth is below its mean.
- Trend: the pair's return over the last `trend` = 63 daily bars, about three months.
- Score: 1 when the output score is above 0 and the trend is above 0; −1 when the output score is below 0 and the trend is below 0; else 0.
- Sizing: `side: sign`, equal weights. A pair with a score of 0 is not held, and its share is in cash.
- Family: `fx-dollar-industrial-production`. This is the family's second trial.
- Benchmark: the default, the four pairs bought and held in equal shares.
- Source split at 2010-06-30.

## The result expected, and what refutes it

Expected: a net Sharpe ratio from 0.1 to 0.3, with a smaller drawdown than the parent's 30.5%, because the rule holds less of the time. It should be flat in the fourth quarter of 2008 and the second quarter of 2020, and long in the quarters after.

Refuted if the net Sharpe ratio is at or below 0, at or below the benchmark's, or at or below the parent's +0.04; if the deflated Sharpe ratio over the family's two trials is below the harness's level; or if the mean excess over the benchmark after 2010-06-30 is not above 0.
