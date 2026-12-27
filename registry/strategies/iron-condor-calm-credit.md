# Sell the S&P 500 iron condor only while high-yield credit spreads are calm

## Pre-test thesis

### Claim

Holding the S&P 500 iron condor (`CBOE-CNDR`) only during calm high-yield credit spreads raises risk-adjusted return and cuts maximum drawdown over passive `CBOE-CNDR`. The rule holds `CBOE-CNDR` when the 21-trading-day mean of `FRED BAMLH0A0HYM2` is at or below its 126-trading-day mean, and holds three-month Treasury bills otherwise.

### Mechanism

An iron condor sells a one-month 20-delta put and a one-month 20-delta call on the S&P 500. It buys a 5-delta put and a 5-delta call as wings, and holds three-month Treasury bills as collateral. Sellers collect the index variance risk premium because option buyers pay above realised variance for protection against large moves (Carr and Wu, 2009).

That premium turns into sharp losses when equity volatility jumps and the S&P 500 breaks past the short 20-delta strikes. Corporate credit spreads track that risk directly. Merton (1974) models corporate default risk as a short put on firm assets, so widening spreads price higher equity tail risk. Gilchrist and Zakrajšek (2012) show that widening corporate credit spreads reflect weaker risk-bearing capacity among financial intermediaries and precede economic downturns and market stress.

Existing `CBOE-CNDR` rules in this registry rebalance monthly or quarterly on equity implied volatility. A daily check on the smoothed high-yield option-adjusted spread lets the rule step into Treasury bills during credit-stress regimes. Smoothing avoids chasing daily noise and keeps switch turnover low. Option buyers who pay for crash insurance in calm regimes lose the variance risk premium to the condor seller. During widening credit regimes, the rule steps aside and avoids large downside payouts.

### Sources

- **Primary timing source:** Simon Gilchrist and Egon Zakrajšek (2012), "Credit Spreads and Business Cycle Fluctuations", *American Economic Review* 102(4), 1692–1720 (`doi:10.1257/aer.102.4.1692`, tracked in open literature issue `#1896`). Their baseline monthly sample runs from January 1973 to September 2010. **Sample end:** `2010-09-30`. **Published:** `2012-06-01`. Their paper tests credit spreads against macroeconomic activity and does not test S&P 500 options.
- **Variance risk premium source:** Peter Carr and Liuren Wu (2009), "Variance Risk Premiums", *Review of Financial Studies* 22(3), 1311–1341 (`doi:10.1093/rfs/hhn038`, reviewed in `docs/literature/variance-risk-premiums.md`). Their OptionMetrics sample runs from January 1996 to February 2003, with Advance Access publication on 10 April 2008.
- **Structural credit-equity link:** Robert C. Merton (1974), "On the Pricing of Corporate Debt: The Risk Structure of Interest Rates", *Journal of Finance* 29(2), 449–470 (tracked in open literature issue `#3898`).

### Dependency graph

`CBOE-CNDR` has no edges in `registry/graphs/all.json` and no ticker report in `docs/tickers/CBOE-CNDR.md`. This thesis does not use any dependency-graph edge.

### Rule and parameters

- **Universe:** `CBOE-CNDR` (the copied rule of the Cboe S&P 500 Iron Condor Index, with harness roll cost `4.9` bps a month and entry spread `9.8` bps).
- **Benchmark:** `CBOE-CNDR` bought and held.
- **Signal:** `FRED BAMLH0A0HYM2` (ICE BofA US High Yield Index Option-Adjusted Spread, daily, as known at each trading date).
- **Parameters:** `month = 21` trading days (one trading month, matching the monthly option cycle) and `half = 126` trading days (six trading months, the medium-term credit baseline).
- **Daily decision:** On each trading day, compute the 21-trading-day mean and the 126-trading-day mean of `fred.BAMLH0A0HYM2`. Hold 100% `CBOE-CNDR` when the 21-day mean is at or below the 126-day mean. Hold three-month Treasury bills otherwise.

### Expected result and refutation

- **Expected:** Stepping into Treasury bills during widening credit regimes cuts the worst crisis drawdowns, such as 1998, 2008, and 2020. The rule raises the Sharpe ratio and net return over passive `CBOE-CNDR` after switch spreads, roll costs, and tax. That gain holds over the full sample from 1997 and after `2010-09-30`.
- **Refutation:** The thesis fails if the credit-spread filter reacts too slowly to sudden equity crashes or misses post-crash rebounds where option premiums are richest. It also fails if switch spreads erase the gain so that net Sharpe, excess return, or the post-2010 check fails to beat passive `CBOE-CNDR`.
