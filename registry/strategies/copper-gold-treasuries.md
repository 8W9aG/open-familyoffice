# Ten-year Treasury futures on the copper-to-gold ratio

Draw `draw-1202135303`: an explore draw for a weekly strategy in the futures market. This thesis was written before any test.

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
- Benchmark: the default, ZN bought and held.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 0 and above ZN held, with returns not tied to the bond market's direction, since it is long and short.

Refuted if the net Sharpe ratio is at or below ZN held's, or the deflated Sharpe ratio is below the harness's level.
