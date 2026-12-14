# Intermediate Treasuries while dealers in 10-year note futures hedge shorter than usual

Draw `draw-1214202506`: a revise draw for a weekly strategy in the bonds market, revising `ief-treasury-hedging-pressure` as trial 2 of the `ief-treasury-hedging-pressure` family. This thesis is committed before any test.

## Thesis

**Claim.** `IEF` (iShares 7–10 Year Treasury Bond ETF) earns a higher net Sharpe ratio and positive mean excess return over buy-and-hold `IEF` when it is held only in the weeks after dealers' net position in 10-year Treasury note futures, as a share of open interest in the CFTC's Traders in Financial Futures (TFF) report, is below its mean of the last 52 reports (that is, when dealer net short hedging pressure is above its trailing one-year mean). In the other weeks, three-month Treasury bills are held.

**What failed in `ief-treasury-hedging-pressure`.** The first trial held `IEF` weekly while `legacy.ZN`'s `noncomm_net / open_interest` sat above its 52-report mean, and bills otherwise. It was rejected over 2002–2026 with a net Sharpe ratio of +0.15 against `IEF`'s +0.20 (return +2.3% a year against +2.9%, max drawdown -11.7% against -24.5%, DSR 0.78, negative mean excess over `IEF`). Its write-up diagnosed two measurement flaws in the legacy Commitments of Traders report for Treasury futures:

- **Mixed trader types in `legacy.ZN`.** The legacy report's non-commercial bucket lumps together asset managers (pension funds, insurers and mutual funds that use Treasury futures as a structural long-only duration substitute) and leveraged funds (hedge funds that hold large short futures positions against long cash Treasuries in the cash-futures basis trade, plus directional macro positions). Mixing those two groups contaminates the hedging-pressure signal, especially since 2018.
- **Indirect measure of hedger pressure.** De Roon, Nijman and Veld (2000) measure hedging pressure from hedgers' own net short positions rather than speculators' net long share of open interest, which differs because of small non-reportable traders and spreads.

The CFTC's Traders in Financial Futures report (`tff.ZN`) separates **Dealer/Intermediary**, **Asset Manager/Institutional** and **Leveraged Funds** cleanly. This revision replaces `legacy.ZN` `noncomm_net / open_interest > mean` with `tff.ZN` `dealer_net / open_interest < mean` (equivalently, dealer net short pressure `-dealer_net / open_interest` above its 52-report mean), keeping the ticker, horizon, window, threshold and benchmark unchanged so the change isolates dealer hedging pressure cleanly.

**Mechanism.** Primary dealers and sell-side banks make markets in cash Treasuries, absorb Treasury auctions and corporate bond underwriting, and hedge their bond inventory and client swap books by selling 10-year Treasury note futures (`ZN`). Under the theory of normal backwardation and hedging pressure (Keynes 1930; Hicks 1939; de Roon, Nijman and Veld 2000), when hedgers and intermediaries must sell more futures than usual to shed duration risk, the futures price — and by cash-futures arbitrage the underlying intermediate Treasury notes — must trade cheap relative to expected future value to attract counterparties onto the long side. Dealers pay a risk premium to transfer duration risk off their balance sheets. Holding `IEF` only in the weeks after dealers are shorter (or less long) than their 52-report average captures that dealer hedging-pressure premium while sitting in three-month bills when dealers face light hedging pressure or are leaning long.

The competing view is that dealer positioning merely mirrors client demand mechanically without carrying a tradable risk premium in cash Treasury ETFs, or that post-2010 basis-trade flows and dealer balance-sheet constraints sever the link between dealer net futures positioning and subsequent weekly Treasury returns. If so, gating `IEF` on dealer hedging pressure will fail to beat buy-and-hold `IEF` after costs and tax.

**Sources.**

- de Roon, F. A., Nijman, T. E. and Veld, C. (2000), "Hedging Pressure Effects in Futures Markets", *Journal of Finance* 55(3), pp. 1437–1456. Published 2000. Its full text is not in `docs/literature/` (open literature issue #1630), so this thesis states no sample end and sets `published: 2000` in the spec, matching `ief-treasury-hedging-pressure`. Because TFF history became public in December 2010, the entire backtest is after publication.
- Keynes, J. M. (1930), *A Treatise on Money*, and Hicks, J. R. (1939), *Value and Capital* (classic normal-backwardation mechanism, cited in `ief-treasury-hedging-pressure`).
- CFTC Traders in Financial Futures report (`cftc-cot`, `tff.ZN`, CFTC contract code `043602`), documented in `registry/datasets/cftc-cot.yaml` and `open_familyoffice/cot.py`. Historical TFF reports back to June 2006 became public on 3 December 2010 (CFTC Release 5943-10), so no report is read before then; weekly reports thereafter are read only from their Friday 15:30 ET release (or holiday/shutdown release time).

**What the dependency graph says.** `IEF`'s ticker page reports no usable incoming or outgoing edge in the latest dependency graph build (`all`, as of 2026-12-08), and `registry/graphs/suggested-edges.json` (as of 2020-01-01) lists no edge involving `IEF`. No ticker research report (`docs/tickers/IEF.md`) exists yet. So this thesis rests on no dependency-graph edge and sets no `edges` field.

**Rule.** At the start of each week:

1. Read `dealer_net` (`dealer_long - dealer_short`) and `open_interest` from the latest released CFTC Traders in Financial Futures report for 10-year Treasury note futures (`cftc-cot`, `tff.ZN`).
2. Compute the dealers' net share of open interest, `dealer_net / open_interest`, and its z-score over the last `year: 52` weekly reports (on the report's own weekly clock).
3. Hold 100% `IEF` (with dividends reinvested) when that z-score is below `zero: 0` (meaning dealers' net short hedging pressure is above its 52-report mean). Hold three-month Treasury bills (`DTB3`) otherwise.

- Family: `ief-treasury-hedging-pressure` (trial 2 of 2).
- Ticker: `IEF`, daily bars from Yahoo Finance.
- Horizon: `weekly`.
- Parameters: `year: 52`, `zero: 0` (unchanged from `ief-treasury-hedging-pressure`; no parameter was tuned).
- Sizing: `weights: equal`, `side: long`.
- Benchmark: `IEF` bought and held.

**Result expected.** A net Sharpe ratio above buy-and-hold `IEF` over the 2010–2026 span, positive mean excess return over `IEF` after costs and UK tax, a smaller maximum drawdown than `IEF`, and a clearer separation than the confounded legacy-report signal in `ief-treasury-hedging-pressure`.

**Result that refutes it.** A net Sharpe ratio at or below `IEF`'s buy-and-hold Sharpe ratio over the same span, a mean excess return over `IEF` at or below 0 after costs and tax, a deflated Sharpe ratio below 0.95 over the two-trial family, or failure of StepM to reject a zero alpha.
