# Volatility-managed dollar-neutral G10 currency carry, daily

Draw `draw-1214210914`: an explore draw for a daily strategy in the FX market.

## Claim

A daily, dollar-neutral G10 currency carry portfolio — long the two highest-yielding foreign currencies and short the two lowest-yielding foreign currencies against the US dollar, all seven quoted uniformly in US dollars — whose gross exposure is scaled down inversely with its trailing 22-day realised variance earns a positive Sharpe ratio over three-month US Treasury bills after spreads, commissions, and carry, and reduces left-tail crash risk relative to an unscaled carry book.

## Mechanism

Currency carry earns a risk premium for bearing crash and volatility risk: high-interest currencies tend to depreciate sharply when global foreign-exchange volatility spikes and funding liquidity dries up, while low-interest safe-haven currencies such as the Swiss franc and Japanese yen appreciate (Menkhoff, Sarno, Schmeling and Schrimpf 2012; Koijen, Moskowitz, Pedersen and Vrugt 2018; Mancini, Ranaldo and Wrampelmeyer 2013). Those who pay the premium are borrowers, hedgers, and constrained intermediaries who buy safe-haven funding currencies and offload high-yielding currencies during stress, as well as market participants who pay for crash insurance in calm times.

Realised currency volatility clusters strongly from day to day (as documented for `CADUSD` in `docs/tickers/CADUSD.md`, where daily absolute returns show autocorrelations near 0.20 at lags 1 to 21), whereas expected carry returns do not rise proportionally with short-term volatility spikes. Following Moreira and Muir (2017), scaling the carry book by the inverse of its trailing 22-day realised variance — capped at gross exposure 1 so the rule never levers up — cuts risk rapidly as turbulence builds rather than waiting until month-end or quarter-end. Quoting all seven G10 currencies uniformly in US dollars (`AUDUSD`, `CADUSD`, `CHFUSD`, `EURUSD`, `GBPUSD`, `JPYUSD`, `NZDUSD`) ensures that each ticker's `carry` equals its foreign short rate minus the US short rate, making the equal-weighted long-short book genuinely dollar-neutral rather than carrying an unintended net dollar leg (unlike earlier quarterly tests on mixed-quote universes such as `g10-fx-carry`). A 10% no-trade buffer (Carver 2015) prevents daily variance noise from generating unnecessary turnover and FX spread costs on small weight changes.

## Sources

- **Main source:** Alan Moreira and Tyler Muir (2017), "Volatility-managed portfolios", *Journal of Finance* 72(4), pp. 1611–1644 (working paper NBER w22208, revised June 2016; reviewed in `docs/literature/volatility-managed-portfolios.md`). Sample ends **2015** (`sample_end: 2015`, `published: 2017`). The paper applies inverse-variance scaling (`c / σ²`, using 22 daily returns) to the currency carry factor alongside equity factors.
- **Carry and global FX volatility:** Lukas Menkhoff, Lucio Sarno, Maik Schmeling and Andreas Schrimpf (2012), "Carry trades and global foreign exchange volatility", *Journal of Finance* 67(2), pp. 681–718 (`docs/literature/carry-fx-volatility.md`; sample November 1983 to August 2009, published April 2012). On 15 developed currencies, net H/L carry earned 5.72% a year (Sharpe 0.56) with skewness −0.92 and kurtosis 5.76.
- **Carry across asset classes:** Ralph S. J. Koijen, Tobias J. Moskowitz, Lasse Heje Pedersen and Evert B. Vrugt (2018), "Carry", *Journal of Finance* 127(2), pp. 197–225 (NBER w19325, August 2013; `docs/literature/carry.md`; sample to September 2012). Reports currency carry annual volatility of 7.80%, mean 5.29%, Sharpe 0.68 (before costs), and skewness −0.68.
- **Skeptical counter-evidence on volatility management:**
  - Scott Cederburg, Michael S. O'Doherty, Feifei Wang and Xuemin Yan (2020), "On the performance of volatility-managed portfolios", *Journal of Financial Economics* 138(1), pp. 95–117 (`docs/literature/volatility-managed-portfolios-reply.md`). Shows that Moreira and Muir's full-sample constant `c` and spanning regressions overstate standalone real-time gains, so any honest test must fix its target variance in advance without look-ahead and judge standalone net performance against the benchmark.
  - Campbell R. Harvey, Edward Hoyle, Russell Korgaonkar, Sandy Rattray, Matthew Sargaison and Otto Van Hemert (2018), "The Impact of Volatility Targeting", *Journal of Portfolio Management* 45(1), pp. 14–33 (`docs/literature/impact-of-volatility-targeting.md`). Finds that daily volatility targeting reduces volatility of volatility and left tails across currencies, while cautioning that Sharpe ratio improvements are concentrated in equities and credit rather than currencies.
- **FX liquidity and crisis costs:** Loriano Mancini, Angelo Ranaldo and Jan Wrampelmeyer (2013), "Liquidity in the Foreign Exchange Market: Measurement, Commonality, and Risk Premiums", *Journal of Finance* 68(5), pp. 1805–1841 (`docs/literature/fx-liquidity.md`). Documents that FX spreads widen roughly twentyfold during carry unwinds.
- **Trading buffer:** Robert Carver (2015), *Systematic Trading* (`docs/literature/systematic-trading-carver.md`), for the 10% no-trade buffer against daily weight churn.

## What the dependency graph says

- `docs/tickers/CADUSD.md` (section 4) reports that the latest dependency-graph build has no usable edge into `CADUSD`.
- In the 2020-01-01 build (`all-2020-01-01`), the usable edges into the seven USD-quoted pairs are:
  - `fred/IR3TIB01USM156N -> yahoo-finance/CHFUSD=X` (monthly Granger, lag 2, sign −1): a higher US three-month short rate predicts a weaker Swiss franc, which is qualitatively consistent with the interest-rate carry channel.
  - `fred/IR3TIB01NZM156N -> yahoo-finance/AUDUSD=X` (monthly Granger, lag 4, sign −1) and `fred/CP0000EZ19M086NEST -> yahoo-finance/AUDUSD=X` (monthly Granger, lag 3, sign −1).
  - Own-pair and reciprocal short-lag daily edges (`USDCHF=X` and `DEXSZUS` into `CHFUSD=X` at lag 4, sign −1; `DEXJPUS` into `JPYUSD=X` at lag 5, sign −1; `6E=F`, `DX-Y.NYB`, and `DEXUSEU` into `EURUSD=X` at lag 3), plus `MGC=F` and `MO` into `JPYUSD=X` (lag 2, sign +1) and `ENZL` into `NZDUSD=X` (lag 4, sign +1).
- This thesis **uses none of these pairwise linear edges** in its rule. Carry ranks seven currencies cross-sectionally on contemporaneous point-in-time short-rate differentials, and inverse-variance scaling operates on the portfolio's second moment rather than linear return lags.

## Exact rule and parameters

- **Universe (`tickers`):** `AUDUSD`, `CADUSD`, `CHFUSD`, `EURUSD`, `GBPUSD`, `JPYUSD`, `NZDUSD` (seven major G10 foreign currencies, each quoted in US dollars, each carrying its point-in-time OECD three-month interbank rate against the US three-month rate).
- **Horizon:** `daily`.
- **Benchmark:** `cash` (three-month US Treasury bills, `DTB3`), matching the dollar-neutral nature of the long-short carry book.
- **Score:** `carry` — each currency's base three-month interbank rate minus the US three-month interbank rate, read point-in-time from FRED vintages.
- **Sizing:**
  - `weights: equal`, `side: long_short`, `top: 2`: equal-weighted long the two highest-carry currencies (+0.25 each) and short the two lowest-carry currencies (−0.25 each), gross exposure 1.0 before variance scaling, net US dollar exposure 0.
  - `window: 22`: trailing 22 daily returns of the weighted book, matching Moreira and Muir (2017).
  - `target_variance: 0.0064`: an annualised volatility target of 8% squared ($0.08^2 = 0.0064$), chosen a priori from the literature (Koijen et al. 2018 report 7.80% annual carry volatility; Menkhoff et al. 2012 report 9.81%). Gross exposure is capped at 1.0 (unlevered), so the scale is $\min(1, 0.0064 / \hat{\sigma}_t^2)$, cutting exposure rapidly when 22-day realised volatility exceeds 8% and holding full unit gross otherwise.
  - `buffer: 0.10`: Carver's 10% no-trade buffer — a held leg keeps its drifted weight when its new target differs by at most 10% of its held size.

No parameters are searched or tuned.

## Expected result and refutation

- **Expected result:** Modest positive net excess return over three-month Treasury bills (after realistic decay from Menkhoff et al.'s 0.56 developed-currency Sharpe, roughly a net Sharpe ratio of +0.25 to +0.50), with materially smaller left-tail skewness and drawdown than an unscaled carry trade because daily inverse-variance scaling de-risks quickly during episodes such as 2008 and 2020. Because the 2003–2026 sample contains an extended low-rate and post-publication period (2016–2026, after Moreira and Muir's 2015 sample end) and only seven developed currencies, the honest prior is cautious — consistent with Cederburg et al. (2020) and Harvey et al. (2018), the edge may prove too small after spreads and commissions to pass the verdict.
- **Refutation:** The thesis is refuted if, after spreads, commissions, and carry, the strategy fails to earn a positive excess return over `DTB3` (Sharpe ratio $\le 0$), fails the harness's statistical significance checks (block bootstrap / DSR / minimum track record), or shows negative excess return over bills in the post-2015 out-of-sample span (`after the source` check).
