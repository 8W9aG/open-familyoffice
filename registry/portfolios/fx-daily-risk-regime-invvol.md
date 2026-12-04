# Two calm-market currency filters and currency momentum, daily, under inverse volatility

Draw `draw-1204130043`: an explore draw for a daily portfolio in the fx market. This thesis was written before any test.

## The claim

The registry's daily currency rules are risk-regime filters. Each one holds a risk-on currency position while the VIX is calm and steps out to bills in stress. They step out only after the VIX has risen, so they take the first loss of each carry unwind. Currency momentum gains in those unwinds, because it turns short a currency after it starts to fall. So a portfolio of two filters and one momentum rule, weighted by inverse volatility, has a higher net Sharpe ratio than its best sleeve, with a smaller drawdown.

## The mechanism

The Australian dollar and the dollar against the yen rise with risk appetite and fall when global volatility jumps and carry trades unwind. The filters earn that risk premium in calm spells. Their loss comes in the days between the start of a stress spell and the filter's exit. Momentum holds the other side in those spells: by the time a currency has fallen for some weeks, it is short. The filters' risk premium is paid by those who hedge or fund in the risk-on currency. Momentum's return is paid by those who are slow to move after a change in fundamentals. Each sleeve alone carries a risk that much of the other cancels. The ones who lose are the investors who hold the filters, or carry, alone through a crash.

## The sources

- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Carry trades and global foreign exchange volatility", Journal of Finance, reviewed in `docs/literature/carry-fx-volatility.md`. Its data end in August 2009. High-rate currencies lose when global FX volatility jumps.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Currency momentum strategies", Journal of Financial Economics, reviewed in `docs/literature/currency-momentum.md`. Its data end in January 2010. From July 2007 to June 2009, momentum gained while carry lost, and the two long-short portfolios have a correlation of 0.04. Among developed currencies alone, momentum's excess return is not significant.
- Ranaldo and Söderlind (2010), the safe-haven yen, as `yen-calm-filter` cites it.

A portfolio spec has no `source` field, so the harness gives no split at a source's date.

## The exact rule

- Sleeves:
  - `aud-calm-filter`: daily, AUDUSD long while the 20-day mean of the VIX is below its median of the last 252 days, bills otherwise. Rejected alone.
  - `yen-stress-exit`: daily, USDJPY long unless the 20-day mean of the VIX is more than one standard deviation above its mean of the last 252 days, bills then. It is the member of the `yen-calm-filter` family with the highest deflated Sharpe ratio, and the only member of that family here, so the portfolio doesn't hold one bet twice. Rejected alone.
  - `g10-fx-momentum-3m`: monthly, the sign of each of seven dollar pairs' three-month returns. The draw suggested it. Rejected alone.
- Left out: `fx-month-end-equity-hedge`, the other daily currency rule. It is in the market about 5% of days, so its volatility is low and inverse volatility would give it a large share of capital that it does not use.
- Weighting: `inverse_volatility`, the draw's weighting, over a trailing window of 252 daily returns, with orders netted across sleeves before costs.
- Benchmark: the portfolio harness's default.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the best sleeve's, with a drawdown smaller than each filter's, and a negative daily correlation between momentum and each filter in the stress spells.

Refuted if the net Sharpe ratio is at or below the best sleeve's, or momentum's daily correlation with the filters is not below 0, or the deflated Sharpe ratio is below the harness's level.
