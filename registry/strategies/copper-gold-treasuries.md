# Ten-year Treasury futures on the copper-to-gold ratio

Draw `draw-1202135303`: an explore draw for a weekly strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** The ratio of copper to gold reads growth expectations, and it forecasts Treasury yields.
- **Rule:** Each week, hold ZN long when gold has beaten copper over 13 weeks, and short when copper has beaten gold.
- **Result:** Sharpe -0.01 against ZN's -0.33 from 2000 to 2026, with a drawdown of 24% against 28%; rejected.

## The claim

Copper's price follows industrial demand, and gold's price follows fear and real interest rates. So the ratio of copper to gold is a market reading of growth expectations, and 10-year Treasury yields move with it. Hold the 10-year Treasury note future (ZN) long when gold has beaten copper over the last 13 weeks, and short when copper has beaten gold. Rebalance weekly. The past 13 weeks of the ratio predict the next week's bond return: falling growth expectations come before falling yields and rising bond prices.

## The mechanism

A falling copper-to-gold ratio says that buyers expect less industrial activity and want more safety. If bond traders take longer than metals traders to price that news, yields fall in the weeks after, and ZN rises. The ones who lose are holders who price bonds on lagging macro data, which comes out monthly or quarterly.

The risk to the claim is that the two markets price the news on the same day. Gold also moves with real yields, so gold-versus-copper and ZN can move together in the same week with no lead. In that case, the 13-week past ratio holds no information about the next week.

## The sources

- The copper-to-gold ratio as a guide to the 10-year yield is a practitioner rule of thumb, widely reported in market commentary, often credited to DoubleLine's Jeffrey Gundlach. I know of no peer-reviewed test of it as a trading signal. This draw is that test.
- `metals-weekly-reversal`, `metals-macro-announcement`: the earlier work on these metal futures.
- `time-series-momentum-futures-long`, `time-series-momentum-futures-slow`: earlier work that holds ZN on its own trend.

## The exact rule

- Ticker traded: ZN, Yahoo's continuous front-month series. It is not back-adjusted, so each quarterly roll adds a jump to its returns (#464).
- Signal tickers: GC and HG, read with `ticker()`. They are also unadjusted front-month series.
- Horizon: weekly, on daily bars.
- Score: `return(ratio(ticker(GC), ticker(HG)), lookback)`, with `lookback: 63` daily bars, about 13 weeks. A positive score means gold beat copper.
- Sizing: `side: sign`, the whole book long ZN when the score is above 0, and short when it is below.
- Benchmark: ZN bought and held, set with `benchmark: ZN`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 0 and above ZN held, with returns not tied to the bond market's direction, since it is long and short.

Refuted if the net Sharpe ratio is at or below ZN held's, or the deflated Sharpe ratio is below the harness's level.

## The result

Rejected, but near the line. Run on 2000-08-31 to 2026-12-01, 6,612 daily periods, rebalanced weekly.

| Metric | Strategy, net | ZN bought and held |
| --- | --- | --- |
| A year | +1.7% | -0.3% |
| Volatility | 6.1% | 6.1% |
| Sharpe ratio | +0.30 | -0.02 |
| Max drawdown | -23.9% | -28.2% |

- The deflated Sharpe ratio is 0.940, just under the level of 0.95, over 1 trial. StepM rejects zero alpha, and its mean excess over ZN held, after costs, is above 0. Only the deflated Sharpe ratio fails.
- Its daily returns have a correlation of 0.09 with ZN's, so it is not a disguised long bond position.
- All of its return comes from the first half. Its net Sharpe ratio is 0.70 from 2000-08-31 to 2013-10-10, and -0.19 from 2013-10-11 to 2026-12-01. It lost money in 2014, 2018, 2021 to 2025. In 2022, when ZN fell 14%, it lost 6%, so it was long for part of the fall. Which weeks it held which side was not measured.
- Its costs are 62% of capital over the 26 years, and 56% of its Sharpe ratio before costs. It flips between long and short, and the harness's spread estimate for Yahoo's futures series is high.
- ZN, GC and HG are Yahoo's unadjusted front-month series, so each roll is a jump in the returns that no one could trade (#464). The jumps are in the signal too. A back-adjusted series could change the result in either direction.

Refuted on the harness's level. The net Sharpe ratio is above ZN's, as expected, but the deflated Sharpe ratio is below 0.95, and the second half shows no edge. That fits a rule that worked in the 2000s and has not worked since 2013. This test cannot say whether the change is decay, as the rule became widely known, or chance in the first half. Any revision should be judged on the years after 2013, not on the whole run.

GC and HG are listed as tickers only so that the rule can read them. A `when` true only on ZN keeps them out of the book. #1411 asks for a field for tickers that a rule reads but never trades.
