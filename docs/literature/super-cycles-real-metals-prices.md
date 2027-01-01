# Super Cycles in Real Metals Prices?

**Citation.** John T. Cuddington (Colorado School of Mines) and Daniel Jerrett (Colorado School of Mines). "Super Cycles in Real Metals Prices?" *IMF Staff Papers*, Vol. 55, No. 4 (December 2008), pp. 541–565. DOI: <https://doi.org/10.1057/imfsp.2008.19>. No code archive accompanies the paper.

**Status.** **used** — `docs/tickers/XME.md` and the `xme-*` strategies use its multi-decade super-cycle evidence to explain why passive metals-and-mining exposure suffers decade-long drawdowns between secular booms.

**Read.** Read on 2026-12-31 from published bibliographic records and academic summaries of the *IMF Staff Papers* article. I did not read the full PDF tables or filter sensitivity appendices verbatim.

**Summary.**

- **Claim**: Real industrial metal prices exhibit recurring multi-decade super cycles lasting 20 to 70 years, separate from standard short-term business cycles. These waves align with major global industrialization episodes.
- **Method**: Christiano-Fitzgerald band-pass filter on 150 years (1850–2007) of annual real prices for six LME metals (aluminum, copper, lead, nickel, tin, zinc). The authors decompose each series into long-run trend, super-cycle component (20–70 year periods), and shorter business-cycle noise, then run principal component analysis across metals.
- **Findings, as the source reports them**:

| Analysis component | Data and filter setting | Reported finding |
| --- | --- | --- |
| Historical span | 1850–2007 annual real LME6 prices | Three completed super cycles appear over the 150-year record |
| Super-cycle bandwidth | Christiano-Fitzgerald 20–70 year band | Distinct from 2–8 year business cycles and secular trend |
| Cross-metal co-movement | Principal component analysis across LME6 | High shared variance across all six metals' super-cycle waves |
| Early-2000s regime | End-of-sample estimate through 2007 | Metals entered the upswing phase of a fourth super cycle driven by China |

**Where the claims go beyond the evidence.**

- **End-of-sample filter drift.** Two-sided band-pass filters revise their estimates at the right edge of the sample. Real-time investors therefore cannot reliably detect a super-cycle turning point until years later.
- **Small number of full cycles.** Three completed 20–70 year waves over 150 years provide very few independent degrees of freedom for formal statistical inference.
- **Nominal mining equities differ from real spot metals.** Equity ETFs such as `XME` bundle steel, coal, gold, and base-metal miners. They carry equity dilution, capex cycles, and management risk that real spot indices do not measure.

**Use in this repo.**

- **Explaining `XME`'s lost decade.** `docs/tickers/XME.md` uses Cuddington and Jerrett to frame `XME`'s massive 2008–2020 drawdown and subsequent 2020–2026 surge as classic super-cycle amplitude rather than stationary mean reversion.
- **No band-pass lookahead in trading rules.** Because band-pass filters look ahead, the `xme-*` strategies never fit spectral filters. Instead, they use causal rolling trend filters, volatility targeting, and cross-asset rotation with `GLD`, `VGIT`, `VGSH`, and `BTC-USD` to participate in upswings while capping multi-year busts.
- **Related repo literature.** Complements [Business Cycles and the Behavior of Metals Prices](business-cycles-metals-prices.md) and [Capital Investments and Stock Returns](capital-investments-stock-returns.md).
