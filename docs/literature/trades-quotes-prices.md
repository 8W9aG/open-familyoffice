# Trades, Quotes and Prices

**Citation.** Jean-Philippe Bouchaud (Capital Fund Management, Paris), Julius Bonart (University College London), Jonathan Donier and Martin Gould. *Trades, Quotes and Prices: Financial Markets Under the Microscope*. Cambridge University Press, 2018, [cambridge.org](https://www.cambridge.org/core/books/trades-quotes-and-prices/4FA6972DB956E4E677F6B6C1409C0637). The issue's citation matches the preview's title page. Cambridge sells the book behind a paywall. So this page also reads three open papers by the authors and their colleagues. They hold the results that the book's impact chapters cover:

- B. Tóth, Y. Lempérière, C. Deremble, J. de Lataillade, J. Kockelkoren and J.-P. Bouchaud (Capital Fund Management). "Anomalous price impact and the critical nature of liquidity in financial markets". *Physical Review X* 1, 021006 (2011), [arXiv:1105.1694](https://arxiv.org/abs/1105.1694).
- E. Bacry (École Polytechnique), A. Iuga (CREST), M. Lasnier (Kepler Cheuvreux) and C.-A. Lehalle (Capital Fund Management and Imperial College). "Market impacts and the life cycle of investors orders". Preprint, December 2014, [arXiv:1412.0217](https://arxiv.org/abs/1412.0217). The text gives no venue.
- J.-P. Bouchaud (CEA and CFM), Y. Gefen (Weizmann Institute), M. Potters (CFM) and M. Wyart (CEA). "Fluctuations and response in financial markets: the subtle nature of 'random' price changes". *Quantitative Finance* 4, 176–190 (2004), [arXiv:cond-mat/0307332](https://arxiv.org/abs/cond-mat/0307332).

Three of the four papers' author lists include CFM staff, and CFM trades on the results. Bacry et al. use metaorders from an unnamed "large European Investment Bank".

**Status.** **Planned.** #699 would charge square-root impact on each fill in the simulator, and asks this review for the law's form and its constant. #1382 reports each strategy's capacity under that impact, in `fees/capacity.py`.

**Read.** Read on 2026-12-02.

- **The book:** the maintainer attached Cambridge's 47-page preview to the Linear issue. It holds the contents, the preface, Chapter 1 and Chapter 2 up to page 27. I read these in the book's own text. The impact chapters are not in it: 11 (market orders) and 12 (metaorders and the square-root law). Nor are 13 and 14 (propagator models), or 19 (impact in a continuous double auction). So no number on this page comes from the book's chapters on impact.
- **The papers:** web-fetch subagents read each paper's arXiv HTML, verbatim to about 40,000 characters, and summarised the rest. I then extracted the text of each PDF. I checked each quoted number and formula against it, including the decay passages that the subagents had only summarised. I did not see the figures, only their captions.

## Summary

**Claim.** In the book's preview, price impact is what a trade costs a liquidity provider. In the authors' words, "on average, the arrival of a buy trade causes prices to rise", and a sell trade makes them fall. "This is precisely what the spread s compensates for" (Section 1.3.2). The papers then measure impact for large orders. The impact of a metaorder grows with the square root of its size against the day's volume. It partly decays after the order ends.

**Method.**

- **The book's framing** (Chapter 1): a market-maker earns half the spread on each leg of a round trip. The price moves against it by the trade's long-term impact R∞. So "Market-making is thus only profitable if s/2 > R∞".
- **Tóth et al. (2011):** CFM's own metaorders on futures, June 2007 to December 2010, "nearly 500,000 trades". The impact is the average relative price change from the first to the last trade of a metaorder. The paper fits it against the order's size over the day's volume. The paper also gives an agent-based model of a "latent" order book.
- **Bacry et al. (2014):** 398,812 metaorders, from "a single large broker during year 2010 on European markets". The paper fits the impact during execution, its decay after execution, and the price over the 20 days on each side.
- **Bouchaud et al. (2004):** every trade on liquid Paris stocks in 2001 and 2002, intraday only. The price is a sum of past trade signs, each multiplied by a kernel $G_0$ that decays with the time since the trade. This is the propagator model of the book's Chapter 13.

**Findings, as the sources report them.**

| Result | Setting | Source |
| --- | --- | --- |
| $\Delta(Q) = Y\sigma\sqrt{Q/V}$, where σ is "the daily volatility" and V "the daily traded volume" | Metaorder of size Q | Tóth et al., Eq. 1 |
| "The numerical constant Y is of order unity" | The same | Tóth et al. |
| δ ≈ 0.5 for small-tick and δ ≈ 0.6 for large-tick contracts, in $\Delta \propto (Q/V)^\delta$ | CFM futures, 2007–2010, "for Q/V ranging from a few $10^{-4}$ to a few %" | Tóth et al. |
| δ ≈ 0.6 (Almgren et al.), 0.5 (Madrid) and 0.7 (London) | Other studies that the paper cites | Tóth et al. |
| A plateau after the order ends, $\Delta_\infty/\Delta_T$ "∼ 0.75 for γ = 0.5" | The paper's model, not data | Tóth et al., Section 4 |
| "∆∞/∆T = 2/3" under the "fair price" condition | Farmer et al.'s theory, which the paper cites | Tóth et al. |
| Exponent of participation rate: 0.45 (L2 fit) and 0.40 (L1 fit) | 2010 broker metaorders | Bacry et al., Table 2 |
| A duration effect "via a 1/T^γ factor with γ≃0.25" | The same | Bacry et al., Section 3 |
| "we found no permanent impact on the idiosyncratic component of the prices" | Daily prices from 20 days before to 20 days after, net of the market | Bacry et al., Section 7 |
| Sign autocorrelation $C_0(\ell) \simeq C_0/\ell^\gamma$, "For FT, γ ≈ 1/5" | France Telecom trades, 2001–2002 | Bouchaud et al., Eq. 7 |
| Diffusive prices need "2β + γ = 1", so "βc ≈ 2/5" for FT | The kernel $G_0(\ell) \propto \ell^{-\beta}$ | Bouchaud et al., Eq. 23 |

## Where the claims go beyond the evidence

**The book's impact chapters were not read.** This page tests the papers behind them, not the book's own synthesis. The book may refine Y, δ or the decay with data that the papers lack.

**Y has no measured value in the text.** Tóth et al. give Y only as "of order unity". A cost model needs a number, so any choice of Y is a calibration, not a finding.

**The data are a hedge fund's and a broker's own orders.** Algorithms that split orders with care executed both sets. A naive order executed at once would pay more than these fits say.

**Impact is a relative price move.** Neither paper converts it to a cost in basis points of the order. The cost of execution is the average price paid, which is below the peak impact. Tóth et al. give that average as "close to 0.6 ∆T" in their model.

**The decay numbers come from a model and a theory.** Tóth et al.'s 0.75 plateau is from their simulation. The 2/3 is Farmer et al.'s "fair price" condition. Bacry et al. find no permanent impact once they remove the market's move and the impact of later orders. The authors state the open question themselves: the "mechanical" and "informational" views of permanent impact disagree.

**Intervals are rare.** Tóth et al. give no error bars for δ. Bacry et al. say that their exponents "vary with the metric used for the fit", and give bootstrap quantiles only for the decay. Bouchaud et al. fit the kernel by eye, on one stock's intraday data.

**Credit to the authors.** Tóth et al. state that the studies "differ quite significantly" in how they define and fit impact. Bacry et al. say that log-log fits are "biased".

## Use in this repo

**The repo charges no impact yet.** `CostModel.charge` (`open_familyoffice/costs/costs.py`) accepts an `impact`, but no caller passes one. So each fill pays its fee and half its spread, both linear in the trade's size. The book's own framing shows what that leaves out: the spread pays for the impact of small trades only. A trade that is a real share of the day's volume moves the price further.

**The formula for #699.** Charge each fill $Y\sigma\sqrt{Q/V}$ of its price, as a share of the price:

- Q is the units that the fill trades.
- V is the ticker's average daily volume over the last 20 bars (`stress.VOLUME_DAYS`).
- σ is the daily volatility from trailing returns only, so the charge uses no future data.
- Y is one stated constant. Use 1 as the base, since the papers give "order unity". Run 0.5 and 2 as a sensitivity, and count each value as a trial (#7).

With σ at 2% a day, a fill of 0.1% of the day's volume pays 6.3 bp. A fill of 1% pays 20 bp, and a fill of 10% pays 63 bp. The last is `stress.PARTICIPATION`, the most that the harness lets a fill take. The law holds "for Q/V ranging from a few $10^{-4}$ to a few %". Above that range, the formula is an extrapolation, and the run must say so.

**One fill a day is one metaorder.** The harness fills each daily decision at the bar's close. So a day's whole trade in a ticker is one metaorder, and Q/V uses that day's volume. An hourly strategy trades several times a day in the same direction. Its fills in one day should add up to one metaorder: charge the impact of the day's total so far, less what is already charged. Charging each hourly fill alone would undercharge it, because √ is concave.

**Decay matters little at daily horizons.** Bacry et al. find no permanent impact in the days after an order, and the models give a plateau of 2/3 to 3/4 of the peak. Both mean that a strategy's later trades do not pay for its earlier ones. So #699 can charge each day's impact alone, with no memory across days. The propagator model matters only for a strategy that trades in the same direction for many hours in a row. No strategy here does that now.

**Capacity follows from the √ law.** A strategy's impact cost grows with the square root of its capital, while its gross return stays the same in proportion. So there is a capital at which costs take the whole edge. `quantitative-portfolio-management.md` gives Isichenko's form of that capacity, under linear and square-root impact. #1382 reports it for each strategy, from #699's impact, beside `stress.liquidity`'s largest share of volume (`fees/capacity.py`).

**Webster's handbook (#498) agrees on the form.** `price-impact-handbook.md` reads the same √ law, scaled by daily σ and volume, and also gives no value for Y. It differs on decay: it quotes a power-law decay over days to about half the first day's impact.

**A question for the maintainer.** Should a strategy's verdict use costs with impact, at Y = 1, once #699 lands? That would change the decision rule, so it needs a `PROTOCOL_VERSION` bump (`docs/PROTOCOL.md` §6).
