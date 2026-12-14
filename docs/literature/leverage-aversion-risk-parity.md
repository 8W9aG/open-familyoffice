# Leverage Aversion and Risk Parity

**Citation.** Clifford S. Asness and Andrea Frazzini (AQR Capital Management) and Lasse H. Pedersen (NYU Stern and AQR). "Leverage Aversion and Risk Parity". *Financial Analysts Journal* 68(1), January/February 2012, pp. 47–59. The article as AQR hosts it shows no DOI. Crossref gives it as [doi.org/10.2469/faj.v68.n1.1](https://doi.org/10.2469/faj.v68.n1.1), checked on 2026-12-13. The issue's citation is correct. "Editor’s Note: The authors are affiliated with AQR Capital Management, LLC, which offers risk parity funds."

**Status.** **Planned.** #614 builds the project's first three portfolios, and this is one of the reviews it rests on. The paper's leverage also bears on the pool score's cap on leverage (#596). No code in the repo uses it yet.

**Read.** Read on 2026-11-29 from the published article, 14 pages, which AQR hosts on its own site. A subagent read the whole text, using a layout copy for the tables. I checked 6 table rows and 5 quotes against the text. The appendix equations came through without their symbols, so I give them in words. The five figures came through as axis labels only.

## Summary

**Claim.** Many investors won't use leverage. To get high returns, they hold risky assets instead, which raises those assets' prices. So safer assets earn higher returns for their risk: "Safer assets must offer higher risk-adjusted returns than riskier assets." An investor who can borrow should hold more safe assets and lever them. Risk parity does this.

**Method.**

- **Samples:**
  - US stocks and Treasuries, January 1926 to June 2010.
  - a broad set of stocks, bonds, credit and commodities, 1973 to 2010.
  - stocks and bonds in 11 countries, 1986 to 2010.
- **Risk parity weights:** each asset class's weight is proportional to 1 over its volatility. The volatility comes from three years of monthly excess returns up to the month before. "Note that this simple construction does not rely on covariance estimates." The portfolio rebalances monthly.
- **Leverage:** the levered portfolio scales those weights by one constant, set so that its volatility matches the value-weighted market's over the whole sample. The authors also report "similar results" for a constant set from the market's volatility at each date.
- **Financing:** at the one-month T-bill rate in the main results. An appendix finances the leverage at repo, OIS, Fed funds and LIBOR.
- **Benchmarks:** the value-weighted market and 60/40, both rebalanced monthly.

**Findings, as the source reports them.** Annual excess returns over T-bills, before costs.

| Setting | Measure | Number |
| --- | --- | --- |
| Table 2, US 1926–2010, value-weighted / 60/40 / levered risk parity | excess return | 3.84% / 4.65% / 7.99% |
| The same | volatility | 15.08% / 11.68% / 15.08% |
| The same | Sharpe ratio | 0.25 / 0.40 / 0.53 |
| The same, risk parity | alpha on the market, t | 5.50%, 4.30 |
| The same, risk parity unlevered | excess return / volatility | 2.20% / 4.25% |
| Table 2, broad sample 1973–2010, risk parity minus the market | excess return, t / alpha, t | 1.84%, 1.43 / 3.03%, 2.52 |
| Table 3, global 1986–2010, risk parity minus 60/40 | excess return, t | 2.35%, 2.42 |
| Table B1, US, risk parity minus the market, financed at LIBOR (+62.3 bps over T-bills) | excess return, t / alpha, t | 1.81%, 1.29 / 2.95%, 2.31 |

The text: "the RP portfolio outperforms the market portfolio even with the most conservative LIBOR". Risk parity held on average 15% stocks and 85% bonds before leverage.

## Where the claims go beyond the evidence

**The leverage is set with hindsight.** The constant that scales the portfolio comes from the market's realised volatility over the whole sample. The authors argue that a constant doesn't change the t-statistics, which is right for inference. But no investor knew in 1926 how much leverage gave 15.08% volatility. The version set at each date is reported only as "similar results", with no numbers.

**No costs, no turnover, no drawdowns.** The levered result "does not reflect any adjustment of the returns for the costs of leverage, such as financing spreads and costs associated with deleveraging." The paper reports no turnover and no drawdown anywhere.

**The financing test stops at LIBOR.** At 62.3 bps over T-bills, the US excess return over the market falls from 4.15% to 1.81% and loses significance. The alpha stays significant. The broad sample's alpha loses significance at LIBOR. The paper tests no spread wider than LIBOR's.

**One draw, with a bond bull market.** The authors state that the record is "only one draw from history". Their sample holds a long fall in bond yields. They argue that the full 1926 to 2010 period had a round trip in yields, which is fair. The broad and global samples, though, fall mostly in the long decline of yields after 1981.

**The parity itself isn't the point.** The authors say "we should not take too seriously the precise prescription to have exactly equal risk in stocks and bonds (parity)". The claim is about holding more safe assets with leverage, not about the exact weights.

**A conflict of interest.** AQR sells risk parity funds, and the authors say so.

## Use in this repo

**How risk parity is built (point 1).** The paper's risk parity is the inverse-volatility weighting that the repo already has, `harness.inverse_volatility` (#332), and `portfolios.weights` for a pool (#612). What it adds is leverage to a volatility target. The repo's rules can say that: a strategy rule's `sizing` has a `target_volatility`, which scales the book down on its trailing volatility (#612). But the shares' absolute values can't sum to more than 1, so the repo's version can't lever up. That cap is the main gap between the paper's portfolio and anything the repo can run now.

**The cost of the leverage (point 2).** The paper finances at T-bills, and at worst at LIBOR, 62.3 bps over. The simulator charges far more. `cash.financing` charges the IBKR venue's margin spread of 1.5% a year on borrowed cash (#554).

- **The leverage the paper needs:** in the US sample, unlevered risk parity has 4.25% volatility, against the target's 15.08%. That is about 3.5 times leverage, so about 2.5 times the capital is borrowed. These are my own figures from the paper's table.
- **The drag at the repo's spread:** 2.5 times 1.5% is about 3.8% a year. That is close to all of risk parity's 4.15% excess return over the market. My rough estimate from Table B1 points the same way. From T-bills to LIBOR, each basis point of spread cost about 3.8 bps of excess return. At 150 bps, that removes the excess return.

So at the repo's own financing cost, levered risk parity through cash bonds wouldn't beat the market. The paper says that futures give leverage "at an implicit cost that is lower than LIBOR". The repo can't test that yet, because it has no futures venue with its costs (#221).

**What the pool score's leverage cap should take from this (#596).** S2 of `docs/soundness.md` scales the pool by the smaller of a risk target over its volatility and a leverage cap over its capital use. This paper shows why the cap matters: levering safe assets pays only if the leverage is cheap. The cap, and the margin spread that `cash.financing` charges, should be set together. With cash leverage at 1.5%, a cap near 1 is sensible. A higher cap needs a cheaper source, such as futures, priced in the cost model first.

**Trials to count (#7).** These choices count as trials in the ledger:

- the volatility window (three years here).
- the target volatility and how it is set: on the whole sample, which is look-ahead, or at each date.
- the asset classes.
- the financing rate.
- cash or futures for the leverage.
