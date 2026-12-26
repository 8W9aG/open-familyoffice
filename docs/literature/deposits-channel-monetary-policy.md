# The Deposits Channel of Monetary Policy

**Citation.** Itamar Drechsler (Wharton School, University of Pennsylvania), Alexi Savov (Stern School of Business, NYU), and Philipp Schnabl (Stern School of Business, NYU). "The Deposits Channel of Monetary Policy," *The Quarterly Journal of Economics*, vol. 132, no. 4 (2017), pp. 1819–1876, DOI `10.1093/qje/qjx019` ([DOI](https://doi.org/10.1093/qje/qjx019)).

**Status.** **used** — informs `docs/tickers/IBKR.md` and rate-sensitive brokerage strategies (`IBKR` and `SCHW`) by explaining how deposit and client-cash spreads widen when policy rates rise.

**Read.** Read on 2026-12-26 from the published *Quarterly Journal of Economics* abstract, NBER/NYU working-paper summaries, and cited empirical results. Branch-level regression appendices were not read verbatim.

## Summary

**Claim.** Monetary policy transmits through bank and brokerage deposit liabilities. When the Federal Reserve raises the federal funds rate, intermediaries widen the spread on liquid client balances. That widens net interest margins while causing cash outflows into higher-yielding assets.

**Method.** The authors analyze branch-level U.S. bank deposit rates and quantities across local markets with different competition levels. They compare branches of the same bank across counties to hold loan demand constant. From this, they estimate each bank's deposit spread beta to federal funds rate changes.

**Findings, as the source reports them.**

| Metric | Setting | Reported value |
|---|---|---|
| Deposit spread response | Policy rate hike (+100 bps) | Deposit spreads widen. Pass-through is incomplete |
| Market-power effect | Concentrated vs. competitive branches | Higher concentration yields larger spread betas |
| Loan-growth contraction | 90th vs. 10th percentile spread-beta bank per +100 bps hike | −237 bps relative loan growth |
| Aggregate transmission | U.S. banking system | Accounts for the full traditional bank lending channel |

## Where the claims go beyond the evidence

- **Commercial bank branches rather than electronic brokerages.** The empirical tests use FDIC branch deposit data. Electronic brokerages like `IBKR` pay benchmark-linked interest on large idle cash balances above a threshold, which creates a different spread beta than retail checking accounts.
- **Rate-hike focus.** Identification relies heavily on tightening cycles where nominal rates rise above the zero lower bound. Zero-rate regimes compress brokerage net interest spreads to near zero regardless of market power.
- **Client-sorting dynamics.** Brokerage clients can sweep idle cash into Treasury bills or money-market funds with one click. That faster cash sorting limits spread extraction relative to sticky local bank deposits.

## Use in this repo

- **Explains brokerage net interest income.** Net interest income accounts for over half of net revenue at both `IBKR` and `SCHW`. When short-term U.S. Treasury yields (`IRX`, `SHY`) rise, brokerage net interest margins expand. When policy rates fall toward zero, spreads compress sharply.
- **Motivates rate-regime and peer-pair strategies.** This mechanism motivates testing `IBKR` paired against short-duration and long-duration Treasury proxies (`TLT`, `IEF`, `IRX`) and against traditional retail broker `SCHW`, where cash-sweep betas differ from `IBKR`'s transparent benchmark-minus-spread model.
- **Informs `IBKR` research.** `docs/tickers/IBKR.md` cites this review in section 5 as the structural macro driver linking Federal Reserve policy to brokerage earnings.
