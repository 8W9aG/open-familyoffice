# Returns and option activity over the option-expiration week for S&P 100 stocks

**Citation.** Chris Stivers (University of Louisville) and Licheng Sun (Old Dominion University). "Returns and option activity over the option-expiration week for S&P 100 stocks". *Journal of Banking & Finance* 37(11), 2013, pp. 4226–4240. [doi.org/10.1016/j.jbankfin.2013.07.030](https://doi.org/10.1016/j.jbankfin.2013.07.030). Received 2 August 2011, accepted 15 July 2013, online 1 August 2013. A research grant from the University of Louisville paid for the Market Data Express data. The paper links no code or data.

**Status.** **Used.** The thesis of `covered-call-expiry-week` (PR #4645, a draft on 2026-12-28) rests on this paper. That unit is rejected.

**Read.** Read on 2026-12-28 from the published PDF, 15 pages, which the maintainer supplied. Claude read all of it in the source's own words, with the three appendices. The PDF's text layer drops minus signs. So the signs below come from the page images, and I checked them against the tables' own sums. I take no number from Figure 1's curves.

## Summary

**Claim.** S&P 100 stocks earn more in the week that ends on a month's third Friday, when monthly options expire. They earn modestly less in the week after. The authors suggest two partial causes: dealers who buy back short-stock hedges, and a fall in implied volatility.

**Method.**

- **Sample:** weekly total returns of the S&P 100 index, January 1988 to December 2010. An added test covers 2011 and 2012. A placebo covers 1948 to 1972, before listed options.
- **Comparison portfolios:** four from CRSP, with less option trading: value-weighted, equal-weighted, size decile 8 and size decile 3.
- **Stocks:** 24 older members of the S&P 100 and seven younger ones, all members late in the sample.
- **Tests:** a regression of the weekly return, or of its gap to another portfolio, on a dummy for the third-Friday week. The t-statistics allow for heteroskedasticity and autocorrelation. Others add the CAPM or the Fama–French three factors.
- **Option data:** OptionMetrics for open interest and volume, 1996 to 2010. For nine stocks, Market Data Express splits call trades into opening and closing ones, 1996 to 2008. The authors infer the dealers' hedge from these with Black–Scholes deltas.
- **Implied volatility:** Cboe's VXO, from S&P 100 index options.

**Findings, as the source reports them.** Returns are in basis points a week, before costs. "Gap" means the third-Friday week less all other weeks.

| Setting | Measure | Number |
| --- | --- | --- |
| Table 2, S&P 100, 1988–2010 | third-Friday week / other weeks | 52.80 / 10.06 |
| The same | gap (t) | +42.74 (2.48) |
| The same | Sharpe ratio, annualised by √52, third-Friday week / other weeks | 1.29 / 0.06 |
| Table 2, CRSP value-weighted | gap (t) | +16.56 (1.01) |
| Table 2, CRSP equal-weighted / decile 8 / decile 3 | gap | −7.70 / −4.97 / −16.05, none significant |
| Table 1, S&P 100 less CRSP equal-weighted | gap, third Friday (t) | +50.44 (4.45) |
| The same | gap, fourth Friday (t) | −31.39 (−2.93) |
| Table 3, S&P 100 | gap in CAPM alpha / three-factor alpha (t) | +26.67 (5.49) / +20.77 (5.91) |
| Table 4, 24 stocks less CRSP equal-weighted | mean gap, and stocks significant at 10% | +38.11, and 10 of 24 |
| Table A.2, S&P 500 futures less CRSP equal-weighted, 1988–2010 | gap (t) | +34.48 (3.21) |
| Table A.2, the S&P 100 fund `OEF` less the same, 2002–2010 | gap (t) | +26.87 (1.70) |
| Footnote 8, `OEF`, 2001–2010 | third-Friday week / other weeks | 8.0 / −1.3 |
| Footnote 8, `IWM`, 2001–2010 | third-Friday week / other weeks | 16.8 / 18.3 |
| Section 3.7.1, S&P 100 less CRSP equal-weighted, 2011–2012 | gap, third Friday (t) / fourth Friday (t) | +33.0 (1.83) / −28.2 (−1.40) |
| Table 5, largest decile of NYSE stocks, 1948–1972 | gap (t) | −6.57 (−0.67) |
| Table 6, 24 stocks, 1996–2010 | change in open interest, third-Friday week / other weeks | −16.14% / +4.75% |
| Section 5, VXO | mean change, third-Friday week / other weeks | −0.73% / +0.19% |
| Section 5, S&P 100 gap with the week's change in VXO in the regression | gap | −9.7, not significant |

**The four points of #4646.**

1. **The sample** runs from January 1988 to December 2010, and to 2012 for one added test.
2. **The indices.** The S&P 100's gap is +42.74 bp a week. For the S&P 500, the paper gives only futures against the equal-weighted index, +34.48 bp. It gives no test of the S&P 500 against its own other weeks.
3. **The days of the week.** The paper gives none. It chose weekly returns because the effect may spread over several days, and to remove noise.
4. **Costs and the time before options.** No result is after costs. The placebo of 1948 to 1972 shows no gain in the third-Friday week.

## Where the claims go beyond the evidence

**The strong statistics are for a relative return.** The gap against small stocks has a t-statistic of 4.45. The gap in the S&P 100's own return has 2.48, and the value-weighted market's has 1.01. A rule that is only long earns the weaker one.

**The Sharpe ratio of 1.29 isn't one that an investor earns.** It multiplies by √52, as if every week were a third-Friday week. A rule that holds the index for 12 weeks a year and bills otherwise has √12 in its place. That gives about 0.62. My estimate for the index held all the time, from the same tables, is about 0.36. Both are before costs.

**The tradable version is weak, and the authors say so.** From 2001 to 2010, `OEF` earned 8.0 bp in the average third-Friday week, or about 1% a year. `IWM` beat it even in those weeks. The authors conclude that the patterns "did not necessarily indicate an implementable trading opportunity".

**The fall in VXO explains the gap only after the fact.** The regression uses the VXO's change in the same week as the return. The two move against each other in any week. So the result can't tell whether lower fear raised prices or higher prices lowered VXO. It gives nothing to trade on.

**The hedging story covers about a quarter of the effect.** The authors' own estimate from the inferred hedges is about 10 bp, against a gap of about 40. The hedges are inferred from calls alone, for nine stocks, and assume that dealers hedge in full.

**The stocks are survivors.** The 24 stocks had to have a full history and to be in the S&P 100 at the end of the sample. That raises their returns in all weeks. It needn't create a gap between weeks. The index result doesn't have this fault.

**One label and one sentence disagree with the numbers.**

- Table A.2 marks a t-statistic of 1.70 as significant at 5%. A two-sided test puts it at 10%.
- The text says that all four gaps between large stocks and the others are insignificant in 1948 to 1972. Table 5 gives decile 8 a gap of −9.63 with a t-statistic of −2.10. The sign is against the effect, so the placebo still stands.

**No correction for the search.** The paper tests all four Fridays and reports them, which is to its credit. It doesn't adjust for them, or for the calendar effects that others had already searched. The third-Friday t-statistics of 4 and 5 would survive a correction for four tests. The 2.48 would be close to the line.

## Use in this repo

**`covered-call-expiry-week` tested a far weaker claim than the paper's (#4645).** The unit holds `CBOE-BXMD`, a covered call on the S&P 500, only in expiry weeks. It is rejected, with a net Sharpe ratio of +0.15 against +0.56 for the index held. The full paper shows three reasons to have expected little:

- **The S&P 500 has less of the effect.** The tables give the S&P 500 futures' own gap by subtraction: about +27 bp a week, against +43 for the S&P 100. The paper gives no t-statistic for it.
- **The unit's own data agree in sign.** To 2013, its expiry weeks beat other weeks by 2.8 bp a day (standard error 3.1), or about 14 bp a week.
- **The paper tests no option position.** Its fall in implied volatility is a reason to expect a gain from a sold call. The unit found no such gain.

**The unit's source dates can be sharper.** Its spec gives only `published: 2013`, because its author had read only the abstract. The sample ends in 2010, so the spec can say `sample_end: 2010`. `Source.split` in `open_familyoffice/evaluation/source_dates.py` then splits the backtest there and not at publication. A comment on #4645 says so. It can't rescue the unit, whose deflated Sharpe ratio of 0.828 doesn't depend on the split.

**The unit's week is the paper's week.** The rule buys at the close of the Friday before and sells at the close of the expiry's day. The paper's weeks also end on the Friday. So a wrong window doesn't explain the failure. `market.expiry` uses the last session on or before the third Friday, which also fits.

**The effect after the paper.** The paper's added test ends in 2012. The unit's figures from 2014 to 2026 turn the sign round, at −7.2 bp a day (standard error 3.9). `SPY` alone was 5.3 bp a day lower in expiry weeks (standard error 4.4). Neither is firm evidence of a bad week. Both agree that a long position has no gain left to collect.

**The paper lends `btc-expiry-week` no support.** That unit leaves bitcoin before Deribit's monthly expiry, and expects a fall. The mechanism is the same, but the sign depends on who holds the calls. In US stocks, customers sell calls and dealers are long them, so dealers buy stock back into the expiry. The unit assumes the reverse. The open interest under its `wanted` key would not show the dealers' side, which needs trades marked as opening or closing.

**No new strategy follows.** Two rules suggest themselves, and the paper's own numbers argue against both:

- **Long `OEF` in expiry weeks:** about 1% a year before costs in 2001 to 2010.
- **Long `OEF` and short `IWM` in expiry weeks:** a loss of 8.8 bp a week in the same years, before costs.

So this review opens no follow-up issue. A placebo from before the mechanism existed is the paper's best idea to copy. A thesis about a dated market structure can test the years before that structure, where the data reach.
