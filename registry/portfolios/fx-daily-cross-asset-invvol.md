# The yen carry rule and three cross-asset sleeves, daily, under inverse volatility

Draw `draw-1209051627`: an explore draw for a daily portfolio in the fx market, with the weighting `inverse_volatility`. This thesis was written before any test.

## The claim

The yen carry rule `yen-stress-trend-exit` earns a risk premium that the VIX and the yen's own trend switch off. The draw's three other sleeves earn from other sources: the term spread in equities (`equity-premium-timing`), crypto beta in calm markets (`crypto-vix-calm`), and hedgers' pressure in commodity futures (`commodity-hedging-pressure`). Their daily returns are close to uncorrelated. So inverse-volatility weights on the four sleeves give a net Sharpe ratio above the best sleeve's, with a drawdown smaller than each sleeve's alone.

## The mechanism

- When sleeves' returns have low correlation, a mix keeps most of their mean and cancels much of their spread. With equal correlations, inverse volatility is the equal-risk-contribution portfolio (Maillard, Roncalli and Teïletche 2010), so no one sleeve sets the mix's risk.
- Each sleeve is paid by another group:
  - The yen carry rule is paid by those who fund in, or hedge with, the yen, as long as no stress spell unwinds the carry.
  - The equity sleeve is paid the equity premium in the quarters when the term spread forecasts it.
  - The crypto sleeve is paid by crypto's own buyers in calm markets.
  - The commodity sleeve is paid by hedgers who pay a premium to lay off price risk.
- Three of the four sleeves step out to bills in some regimes, so the active sleeves' weights move among them.

## The sources

- Maillard, Roncalli and Teïletche (2010), "The Properties of Equally Weighted Risk Contribution Portfolios", reviewed in `docs/literature/equal-risk-contribution.md`. With equal correlations, equal risk contribution is inverse volatility.
- The sleeves' own sources, as their write-ups give them: Moskowitz, Ooi and Pedersen (2012) and Ranaldo and Söderlind (2010) for the yen rule, Welch and Goyal (2008) for the equity sleeve, Iyer (2022) for the crypto sleeve, and Kang, Rouwenhorst and Tang (2020) and Basu and Miffre (2013) for the commodity sleeve.

A portfolio spec has no `source` field, so the harness gives no split at a source's date.

## The exact rule

- Sleeves:
  - `yen-stress-trend-exit`: daily. It holds USDJPY long while the 20-day mean of the VIX is less than one standard deviation above its mean of the last 252 days and USDJPY is above its level of 252 trading days before. It holds bills otherwise. Rejected alone.
  - `commodity-hedging-pressure`: daily. Long the two of eight commodity futures with the most hedging pressure and short the two with the least, 25% each. The draw suggested it. Rejected alone.
  - `crypto-vix-calm`: monthly. BTC-USD and ETH-USD in equal shares while the VIX is below its median of the last 252 days, bills otherwise. The draw suggested it. A candidate alone.
  - `equity-premium-timing`: quarterly. SPY when a term-spread regression forecasts the next quarter's return above bills, bills otherwise. The draw suggested it. A candidate alone.
- Left out:
  - `eurusd-us-hours` and `fomc-dollar-expected-move`, the draw's two other suggestions. Both are hourly. A portfolio acts at its finest sleeve's horizon, so they would make the portfolio hourly, not daily as drawn, and cut its sample to the two years of hourly currency bars that Yahoo keeps.
  - In their place is one daily currency rule, so that the portfolio is in the fx market. It is `yen-stress-trend-exit`, the newest revision of the `yen-calm-filter` family. No portfolio holds it yet. I chose it before any test of this mix. I did not compare it with the other daily currency rules.
- Weighting: `inverse_volatility`, the draw's weighting, over a trailing window of 252 daily returns. Orders are netted across sleeves before costs.
- Benchmark: the portfolio harness's default.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the best sleeve's, with a drawdown smaller than each sleeve's alone. The sleeves' pairwise daily correlations are below 0.2.

Refuted if:

- the net Sharpe ratio is at or below the best sleeve's,
- or the pairwise daily correlations are not below 0.2,
- or the deflated Sharpe ratio is below the harness's level.

A known risk: `fx-daily-risk-regime-invvol` lost all its capital to costs, because a daily inverse-volatility portfolio reweights each day and pays a minimum commission on each small order (#1640). This mix trades eight futures and two coins too, so costs may ruin it in the same way. If they do, the thesis is judged on the sleeves' returns before the reweighting costs, and the run is evidence for #1640.
