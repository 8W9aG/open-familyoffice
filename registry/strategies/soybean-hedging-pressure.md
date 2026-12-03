# Soybean futures with the hedgers' short pressure

Draw `draw-1203091349`: an explore draw for a daily strategy in the futures market. Its suggestions put the CFTC's Commitments of Traders (`cftc-cot`) first among the signals, and no strategy reads that dataset yet. This thesis was written before any test.

## The claim

When commercial hedgers in soybeans hold more short futures than usual, relative to their long futures, the soybean future earns more over the next days. When they hold fewer than usual, it earns less. So each day, hold soybean futures (ZS) long while the commercials' short-to-long ratio, from the latest Commitments of Traders report known then, is above its mean of the last 52 reports, and short while it is below. The book earns more per unit of risk than holding ZS throughout.

## The mechanism

This is Keynes's normal backwardation, made conditional. Producers and merchants of soybeans hedge by selling futures. When their selling is larger than the speculators' natural demand, the speculators who take the other side must be paid a premium: the futures price is set below the expected spot price, and it drifts up to it. The premium rises with the hedgers' net short pressure. When the hedgers' short pressure is lower than usual, as when processors buy forward, the premium falls or turns negative. The ones who lose are the hedgers, who pay for insurance, and the speculators who take the side of the hedgers' flow when it is small.

## The sources

- de Roon, Nijman and Veld (2000), "Hedging Pressure Effects in Futures Markets", *Journal of Finance* 55(3), pp. 1437–1456, June 2000. RePEc's record gives the issue and its date. They test 20 futures markets in four groups (financial, agricultural, mineral and currency), and report that a market's own hedging pressure, and that of its group, affect its futures returns, after a control for price pressure. The publisher's page refused the fetch and no open copy was read, so its sample end isn't known here, and the spec gives only the publication year, 2000. This thesis rests on the paper's main finding as the abstract states it, not on its exact regressions.
- Kang, Rouwenhorst and Tang (2020), "A Tale of Two Premiums: The Role of Hedgers and Speculators in Commodity Futures Markets", *Journal of Finance*: the open literature issue #1107. It splits the hedgers' premium into a slow part and a short-term part. Not read for this thesis.

## The exact rule

- Ticker: ZS, Yahoo's continuous front-month soybean future.
- Signal series: `cftc-cot` symbol `legacy.ZS`, the legacy report's commercial short (`comm_short`) and long (`comm_long`) positions, in contracts. Each report is read only from its release, from about 1998 for the CBOT grains.
- Hedging pressure: `comm_short / comm_long`, a monotone function of de Roon, Nijman and Veld's share of hedgers' positions that are short.
- Score: the hedging pressure less its mean of the last `year: 52` reports. The trailing mean takes out the soybean hedgers' usual short bias and the season, so the rule needs no level chosen from the whole sample.
- Horizon: daily. The score changes once a week, at each release. The rule reads it each day.
- Sizing: `side: sign`, all in ZS: long while the score is above 0, short while below.
- Benchmark: the default, ZS held long.

## The result expected, and what refutes it

Expected: a small edge, a net Sharpe ratio above that of ZS held long, from being long in the weeks of heavy hedging and out of the long side when processors buy.

Refuted if the net Sharpe ratio is at or below that of ZS held long, or the deflated Sharpe ratio is below the harness's level. Yahoo's soybean series starts in 2000, so almost all of the sample is after the source's publication. Yahoo's continuous futures carry roll jumps (#464).
