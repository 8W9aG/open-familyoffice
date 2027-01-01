# Do Bitcoin ETFs Lead Price Discovery Following Their Introduction?

**Citation.** Azhar Mohamad (Department of Finance, Kulliyyah of Economics and Management Sciences, International Islamic University Malaysia). "Do Bitcoin ETFs Lead Price Discovery Following their Introduction in the Bitcoin Market?". *Computational Economics* 66(1), July 2025. [doi.org/10.1007/s10614-025-10998-x](https://doi.org/10.1007/s10614-025-10998-x). No public code or dataset link appears in the indexed metadata.

**Status.** **used**. The study measures intraday price discovery between US spot Bitcoin ETFs (`IBIT`, `FBTC`, `GBTC`) and spot Bitcoin. Its findings inform how we interpret `IBIT` return dynamics and equity-hours information flow in `docs/tickers/IBIT.md`.

**Read.** Read on 31 December 2026 via web search of the Springer Nature abstract, RePEc listing, and ResearchGate index metadata. The full paywalled PDF and intraday tables were not read verbatim. Numbers below come only from the published abstract and verified summaries.

**Summary.**

- **Claim.** Heavily traded US spot Bitcoin ETFs—chiefly `IBIT`, `FBTC`, and `GBTC`—dominated intraday Bitcoin price discovery roughly 85% of the time during US market hours in 2024.
- **Method.** High-frequency 5-minute return series from 11 January 2024 to 11 October 2024 covering major US spot Bitcoin ETFs (`IBIT`, `FBTC`, `GBTC`) and the underlying spot Bitcoin market. The author estimates time-varying Hasbrouck Information Share (IS), Component Share (CS), and Information Leadership Share (ILS).
- **Findings, as the source reports them.**

| Measure | Setting | Reported value |
| :--- | :--- | ---: |
| Sampling frequency | Intraday US trading hours | 5-minute bars |
| Sample period | Post-ETF launch | 11 Jan 2024 – 11 Oct 2024 |
| ETF price-discovery share (ILS) | Major ETFs (`IBIT`, `FBTC`, `GBTC`) vs spot | ~85% of sample |
| Time variation | Rolling IS, CS, and ILS | Time-varying leadership |

**Where the claims go beyond the evidence.**

- **US equity-hours window only.** Comparing 5-minute ETF bars against spot bars restricts the test to US stock-exchange hours. Overnight and weekend price discovery still occurs exclusively on 24/7 spot and perpetual futures venues.
- **Nine-month sample.** The window runs from January to October 2024, before `IBIT` options launched in November 2024 and before the 2026 drawdown. Leadership shares can shift when ETF flows reverse.
- **Single-country ETF subset.** The study focuses on US spot ETFs without controlling for offshore perpetual futures volume, which often leads global crypto moves during Asian and European hours.
- **Full tables unread.** Exact per-ticker IS, CS, and ILS values for `IBIT` alone were not verified from the paywalled article.

**Use in this repo.**

- **Supports equity-hours signal alignment.** Because `IBIT` reflects marginal institutional order flow during Nasdaq hours, daily macro and volatility filters (`VIX`, `DXY`, Treasury yields) align cleanly with `IBIT` close prices.
- **Explains higher equity-session comovement.** When regulated US ETFs lead price discovery during stock-market hours, `IBIT` inherits stronger intraday sensitivity to equity risk-off shocks than 2015–2019 spot Bitcoin did.
- **No intraday execution claim.** Our backtester evaluates daily bars on `yahoo-finance/IBIT` and does not attempt 5-minute ETF-versus-spot lead-lag arbitrage.
