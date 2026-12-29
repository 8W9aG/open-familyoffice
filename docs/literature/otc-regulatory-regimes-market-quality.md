# The Twilight Zone: OTC Regulatory Regimes and Market Quality

**Citation.** Ulf Brüggemann (Humboldt University of Berlin), Aditya Kaul (University of Alberta), Christian Leuz (University of Chicago Booth School of Business), and Ingrid M. Werner (Ohio State University). "The Twilight Zone: OTC Regulatory Regimes and Market Quality". *The Review of Financial Studies* 31(3), March 2018, pp. 898–942. Originally NBER Working Paper 19358. [doi.org/10.1093/rfs/hhx107](https://doi.org/10.1093/rfs/hhx107).

**Status.** **Used.** Frames `TSSI`'s multi-decade OTC trading history, thin liquidity, crash risk, and November 2024 Nasdaq Capital Market uplisting in `docs/tickers/TSSI.md`.

**Read.** Read on 2026-12-29 from the published abstract, NBER working paper summary, and bibliographic summaries. The publisher gates the full journal PDF, so venue-level regression tables were not inspected verbatim.

## Summary

**Claim.** U.S. over-the-counter (OTC) equity markets operate across distinct disclosure and regulatory tiers. Firms under stricter disclosure regimes achieve higher liquidity, better price efficiency, and lower crash risk, and very few OTC firms ever graduate to major exchanges.

**Method.**

- **Sample.** More than 10,000 U.S. OTC equity securities across the OTC Bulletin Board, OTC Markets (OTCQX, OTCQB, Pink), and Grey Market tiers.
- **Regulatory variation.** Compares market quality across venue disclosure rules, SEC reporting status, and state blue-sky merit laws.
- **Lifecycle tracking.** Measures entry cohorts, fundamental profitability, delistings, and graduations to Nasdaq or NYSE.

**Findings, as the source reports them.**

| Dimension | Reported finding | Context |
| --- | --- | --- |
| Sample breadth | >10,000 U.S. OTC stocks | Spans Bulletin Board, OTC Markets, and Grey tiers |
| Exchange graduation | Rare across cohorts | Most OTC entrants post weak fundamentals and stay OTC |
| Stricter disclosure tiers | Higher liquidity and price efficiency | Lower crash risk and return skewness than opaque tiers |
| Regulatory trade-off | Compliance cost vs market quality | Lighter rules lower issuer cost but hurt investor protection |

## Where the claims go beyond the evidence

- **Selection into tiers:** Healthier firms choose stricter tiers and exchange uplisting, so cross-tier liquidity gaps mix treatment effects with firm quality.
- **Survivorship in graduate samples:** Studying the rare OTC firms that uplist to Nasdaq introduces severe hindsight bias if applied to OTC screens without delisted peers.
- **Microstructure evolution:** Post-2021 SEC Rule 15c2-11 amendments reshaped OTC quote eligibility after the paper's sample window.

## Use in this repo

- **Regime break in `TSSI`:** Pre-November 2024 OTC trading in `TSSI` carried wide spreads, sporadic volume, and severe crash risk. That regime differs sharply from post-2024 Nasdaq trading (`docs/tickers/TSSI.md`).
- **Backtest caution:** Warns that daily backtests spanning `TSSI`'s OTC years understate real slippage and execution friction compared with post-2024 Nasdaq trading.
- **Survivorship lens:** Reminds readers that `TSSI` is a rare OTC graduate, so full-history backtests on `TSSI` condition on a surviving uplisted issuer.
