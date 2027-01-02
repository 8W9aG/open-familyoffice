# The Swiss franc and the yen in turbulent markets, daily

Draw `draw-1215040209`: an explore draw for a daily strategy in the fx market. The draw suggested `CHFUSD`, `CADUSD`, `JPYUSD`, `USDCHF` and `USDCAD` on `yahoo-finance`. This thesis was written before any test.

## The claim

Holding the Swiss franc (`CHFUSD`) and the Japanese yen (`JPYUSD`) equally against the US dollar only during turbulent market conditions, and holding three-month US Treasury bills during calm conditions, earns a positive excess return and Sharpe ratio over bills after spreads, commissions and carry.

## The mechanism

High-interest carry currencies earn a risk premium in normal times because they lose heavily when global volatility rises unexpectedly and FX liquidity dries up; low-interest funding currencies—above all the Japanese yen and the Swiss franc—gain during those same episodes as leveraged carry positions unwind and investors seek liquid safe havens (Menkhoff, Sarno, Schmeling and Schrimpf 2012; Mancini, Ranaldo and Wrampelmeyer 2013).

Holding `CHFUSD` and `JPYUSD` permanently bleeds negative carry because Swiss and Japanese short rates have usually sat below US short rates, and both currencies can drift down against the dollar for years during calm expansions. Restricting ownership to turbulent market conditions—identified daily from an expanding-window forward-filtered hidden Markov model of the VIX and the US 10-year minus 2-year Treasury spread (`regime(markov)`)—aims to capture the safe-haven appreciation during stress episodes while earning the US bill rate during calm spells. Acting daily matters because carry unwinds and liquidity shocks arrive over days rather than months, whereas the Markov transition structure keeps regime switches persistent so turnover remains modest.

Who loses to this strategy: leveraged carry traders and unhedged foreign investors who are forced to buy back yen and franc funding liabilities or hedge risk into illiquid stress sessions, transferring an insurance payoff to holders of the two safe-haven currencies. The risk to the thesis is that market conditions derived from US equity volatility and the US yield curve lag the sharpest one-day safe-haven spikes—entering after the initial jump and holding into the post-crisis mean reversion—or that periods of US monetary tightening raise both VIX and the US dollar simultaneously (as in 2022), making the dollar itself outperform the yen and franc during stress.

## Sources

- **Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2012).** "Carry trades and global foreign exchange volatility", *Journal of Finance* 67(2), pp. 681–718 (`docs/literature/carry-fx-volatility.md`). Sample: November 1983 to August 2009 (`sample_end: 2009-08-31`; `published: 2012-04-01`). They find that innovations in global FX volatility price the cross-section of currency carry returns: high-rate currencies lose when volatility spikes and low-rate funding currencies gain.
- **Mancini, L., Ranaldo, A. and Wrampelmeyer, J. (2013).** "Liquidity in the Foreign Exchange Market: Measurement, Commonality, and Risk Premiums", *Journal of Finance* 68(5), pp. 1805–1841 (`docs/literature/fx-liquidity.md`). Sample: January 2007 to December 2009 (published October 2013). They report that latent FX liquidity correlates −0.87 daily with the VIX, and that `JPY` (−0.382) and `CHF` (−0.200) have the largest negative loadings on the illiquid-minus-liquid FX factor, offering crisis insurance.
- **Botte, A. and Bao, D. (2021).** "A Machine Learning Approach to Regime Modeling", Two Sigma *Street View*, 6 October 2021 (`docs/literature/regime-modeling-gmm.md`). The four-state market condition framework adapted in `open_familyoffice/conditions.py` to an expanding-window forward-filtered hidden Markov model on `VIXCLS` and `T10Y2Y` with no look-ahead.
- **Related registry units.** `yen-calm-filter` and `aud-calm-filter` tested holding risk-on pairs (`USDJPY`, `AUDUSD`) long in calm VIX spells; `cad-out-in-turbulent` held `CADUSD` long while `regime(markov) < 2`. All were rejected. None tested holding the two safe-haven currencies (`CHFUSD`, `JPYUSD`) long in the turbulent half of the Markov regime (`regime(markov) >= 2`) against bills.

## What the dependency graph says

Neither `CHFUSD` nor `JPYUSD` has a ticker research report in `docs/tickers/` yet. In the dependency graph's build as of 2020-01-01 (`all-2020-01-01`, `registry/graphs/suggested-edges.json`), the usable edges into `CHFUSD=X` are from `USDCHF=X` (daily, lag 4, sign −1), `fred/DEXSZUS` (daily, lag 4, sign −1) and `fred/IR3TIB01USM156N` (monthly, lag 2, sign −1); the usable edges into `JPYUSD=X` are from `yahoo-finance/MGC=F` (daily, lag 2, sign +1), `yahoo-finance/MO` (daily, lag 2, sign +1) and `fred/DEXJPUS` (daily, lag 5, sign −1). None of those edges comes from `VIXCLS` or `T10Y2Y`, and earlier strategies (`haven-fx-weekly-continuation`, `jpy-follows-gold-weekly`, `chf-us-rate-easing`) already tested them. This thesis uses none of those edges.

## The rule

- **Universe:** `CHFUSD` and `JPYUSD` (Yahoo Finance daily closes, each with its OECD three-month short-rate carry, quoted spread from 2024 and IBKR FX commission).
- **Horizon:** `daily`.
- **Signal and gate:** `regime(markov) >= $turbulent`, where `turbulent: 2`. `regime(markov)` classifies each day into one of four conditions from 0 (calmest) to 3 using an expanding-window hidden Markov model of FRED's `VIXCLS` and `T10Y2Y`, refitted every 63 days on past data only and read through the forward filter. Condition 2 or 3 enters `CHFUSD` and `JPYUSD` equally (`weights: equal`, `side: long`); condition 0 or 1 holds three-month Treasury bills.
- **Parameters:** `turbulent: 2` (the midpoint split of the four-state model, fixed before the test and not tuned).
- **Benchmark:** `cash` (three-month Treasury bills, `DTB3`). Because the strategy holds bills in calm regimes, any excess return over `cash` comes strictly from whether `CHFUSD` and `JPYUSD` beat bills during turbulent regimes after carry and trading costs.
- **Out-of-sample split:** Menkhoff et al. (2012)'s `sample_end: 2009-08-31` and `published: 2012-04-01`, leaving more than 16 years after the sample end.

## The result expected, and what refutes it

Expected: a net Sharpe ratio over bills above 0 across the full sample (about 2003 to 2026) and after August 2009, positive mean excess return over bills during turbulent regimes after spreads and carry, and lower drawdown than holding the two pairs passively.

Refuted if the net Sharpe ratio over bills is at or below 0 over the full sample or after Menkhoff et al. (2012)'s sample end (`2009-08-31`), if the in-market periods fail to beat bills after carry and spreads, or if the harness rejects the unit on its statistical and cost gates.
