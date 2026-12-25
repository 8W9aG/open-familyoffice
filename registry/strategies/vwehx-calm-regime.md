# High-yield bonds in calm market regimes

Draw `draw-1214214232`: an explore draw for a monthly strategy in the bonds market. Its first suggested ticker is VWEHX. This thesis was written before any test.

## The claim

High-yield corporate bonds earn their spread in calm expansions and suffer sharp left-tail losses during volatile, stressed market regimes. At the start of each month, holding `VWEHX` (Vanguard High-Yield Corporate Fund, Investor Shares) only while the causal four-state hidden Markov model of market conditions (`regime(markov)`) is in one of its two calmest states (conditions 0 or 1), and holding three-month Treasury bills in the two turbulent states (conditions 2 or 3), earns a higher net Sharpe ratio and a smaller maximum drawdown than `VWEHX` bought and held.

## The mechanism

High-yield credit is a crash-risk premium. Ilmanen (2011) notes that credit, like carry and volatility selling, earns a steady premium in normal times by absorbing severe losses in bad times. Gârleanu and Pedersen (2011) explain the amplification mechanism through funding liquidity: in a volatility or credit crisis, margin constraints bind and the shadow cost of capital rises sharply. High-yield corporate bonds carry much higher margin requirements than investment-grade bonds (roughly 50% versus 20% in their sample), so leveraged and liquidity-constrained holders are forced to sell into falling prices. Because corporate bonds trade infrequently and mutual-fund net asset values update gradually (`corporate-bond-transaction-costs.md`), stress episodes persist across weeks and months rather than resolving in a single session.

The regime filter uses `regime(markov)` (`open_familyoffice/conditions.py`, #328, #1532), a causal four-state diagonal Gaussian hidden Markov model fitted on an expanding window of two public macro-volatility state variables: Cboe VIX (`fred/VIXCLS`) and the 10-year minus 2-year Treasury yield spread (`fred/T10Y2Y`). It uses no bond returns as inputs, avoiding the circular sorting warned of in `docs/literature/hmm-market-regimes-borst.md`. States are ordered after each quarterly refit by total emission variance relative to the expanding sample, so states 0 and 1 represent low-to-moderate variance environments and states 2 and 3 represent high-turbulence environments where equity fear or curve dislocations are elevated. Stepping into bills at the start of a month when the forward-filtered state is turbulent should sidestep part of credit's crash tail at low turnover.

The counterparties who lose are passive or yield-constrained credit investors who stay fully invested through volatility spikes and forced deleveraging waves, or mutual-fund holders forced to redeem late in a credit drawdown.

The main risk to the thesis is timing lag and whipsaw: credit spreads often widen *before* or *simultaneously with* a jump into a turbulent VIX/yield-curve state, and high-yield bonds often rebound sharpest while VIX is still elevated (such as the months immediately following a panic trough). Staying in bills during turbulent recoveries could surrender enough return to leave the strategy behind buy-and-hold on net Sharpe ratio.

## The sources

- **Botte and Bao (2021)**, "A Machine Learning Approach to Regime Modeling", Two Sigma *Street View*, published 6 October 2021 (`docs/literature/regime-modeling-gmm.md`). Sample ends July 2021 (`sample_end: 2021-07-31`, `published: 2021-10-06`). They classify US markets into four conditions and explicitly note that their model is descriptive, not predictive, and propose no trading rule. The repo's causal expanding-window Markov version (`open_familyoffice/conditions.py`, #328, #1532) follows the forward-filtering requirements in `docs/literature/hmmlearn.md` and `docs/literature/hmm-market-regimes-borst.md`.
- **Ilmanen (2011)**, *Expected Returns: An Investor's Guide to Harvesting Market Rewards*, Wiley (`docs/literature/expected-returns-ilmanen.md`). Sample mainly to 2009. Establishes that credit is a bad-times premium whose Sharpe ratio overstates calm periods and whose losses concentrate in market stress episodes.
- **Gârleanu and Pedersen (2011)**, "Margin-based asset pricing and deviations from the law of one price", *Review of Financial Studies* 24(6), 1980–2022 (`docs/literature/margin-based-asset-pricing.md`). Sample 2005–2009. Explains why high-margin assets such as high-yield bonds suffer disproportionate sell-offs when funding constraints tighten.
- **Corporate bond transaction costs** (`docs/literature/corporate-bond-transaction-costs.md`): documents corporate-bond illiquidity and slow price adjustment, supporting monthly rather than daily rebalancing.

## What it changes from the units before it

- `vwehx-vol-target` scales `VWEHX` monthly by its own trailing 63-day return volatility (`target_volatility: 0.05`) and is always invested in `VWEHX`. This unit instead uses a discrete macro-volatility regime gate (`VIXCLS` and `T10Y2Y`) that exits completely to bills during turbulent states.
- `vwehx-curve-inversion-exit` and `vwehx-lending-standards` gate `VWEHX` quarterly on single macro indicators (an inverted `T10Y3M` curve or tightening bank lending standards). Neither uses the joint expanding-window Markov model of equity implied volatility and curve slope, and neither rebalances monthly.
- `cad-out-in-turbulent` applies the same `regime(markov) < 2` gate daily to `CADUSD` (FX), motivated by a research report. No strategy in the registry has tested `regime(markov)` on bonds or credit.

## What the dependency graph says

No research report exists for `VWEHX` in `docs/tickers/`. The latest build of the dependency graph (`registry/graphs/all.json`, `as_of` 2026-12-08) reports no usable Granger or PCMCI edges into `VWEHX`. The earlier 2020-01-01 build (`registry/graphs/suggested-edges.json`) listed three edges into `VWEHX` (`yahoo-finance/SPY` daily lag 2, `yahoo-finance/IVV` daily lag 2, and `fred/CPIAUCSL` monthly lag 3), none of which involve `VIXCLS` or `T10Y2Y`. This thesis uses no edge from the dependency graph, and the spec names none.

## The exact rule

- **Ticker:** `VWEHX` (Vanguard High-Yield Corporate Fund, Investor Shares), with distributions reinvested (`price: {dividends: reinvested}`).
- **Horizon:** `monthly`. At the start of each month, the rule reads the forward-filtered Markov state visible at that bar.
- **Gate:** `when: regime(markov) < $turbulent`, with `turbulent: 2`. Hold 100% `VWEHX` when `regime(markov)` is `0` or `1` (the two calmest variance-ordered states of the expanding-window 4-state HMM on `fred/VIXCLS` and `fred/T10Y2Y`, fitted on at least 252 rows and refitted every 63 rows on past data only); hold three-month Treasury bills when `regime(markov)` is `2` or `3`.
- **Sizing:** `weights: equal`, `side: long`, unlevered.
- **Parameters:** `turbulent: 2`, the exact midpoint of the four states, fixed in advance before any test and matching `cad-out-in-turbulent`. No grid search is run.
- **Benchmark:** `VWEHX` bought and held (`benchmark: VWEHX`).
- **Source dates:** `Botte and Bao (2021)`, `sample_end: 2021-07-31`, `published: 2021-10-06`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above that of `VWEHX` bought and held over the full post-1991 sample (once `VIXCLS` and `T10Y2Y` complete their initial 252-day fit), a materially smaller maximum drawdown through major credit crises (1998, 2001–2002, 2008–2009, 2020, 2022), and positive mean excess return both before and after `2021-07-31`.

Refuted if the net Sharpe ratio is at or below `VWEHX`'s, if maximum drawdown is not smaller, or if the harness's statistical checks fail to distinguish the rule from buy-and-hold (for example, if missing turbulent post-crisis recoveries offsets the drawdown avoided).
