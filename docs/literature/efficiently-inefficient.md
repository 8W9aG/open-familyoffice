# Efficiently Inefficient

**Citation.** Lasse Heje Pedersen (Copenhagen Business School, NYU Stern and AQR Capital Management). *Efficiently Inefficient: How Smart Money Invests and Market Prices Are Determined*. Princeton University Press, 2015. ISBN 978-0-691-16619-3. A textbook in four parts: active investing, equity strategies, macro strategies and arbitrage. Each strategy chapter ends with an interview: Ainslie, Chanos, Asness, Soros, Harding, Scholes, Griffin and Paulson. **A disclosure that bears on it:** Pedersen is a principal at AQR, and many of the book's numbers come from his own AQR papers.

**Status.** **Planned.** Its trend-following rule and its quant-equity factors are candidates for the ten strategies of #425. The book's own Chapter 5 shows a gap in the simulator: it charges no borrow fee and no financing spread, which #554 adds.

**Read.** Read on 2026-11-28 from a PDF that the maintainer supplied, 368 pages with a text layer. Three subagents read the whole text, one third each. I checked the main quotes and every number in the findings against the text. Every set-off equation came through garbled, and the subagents rebuilt them from the prose. The figures came through only as axis labels, so their values weren't read. The Harding interview is the one part that the thirds split. The reports cite pages inconsistently, so the page cites chapters.

## Summary

**Claim.** Markets are "inefficient to an efficient extent" (introduction). They are just inefficient enough that money managers "can be compensated for their costs and risks". They are just efficient enough that more capital isn't drawn in. Managers are paid mainly for providing liquidity, and for producing information.

**Method.** A textbook, with worked models and the evidence of Pedersen's own papers.

- **Part I.** Performance measures (Sharpe, information ratio, alpha-to-margin, Sortino, drawdown), how to backtest and its biases, portfolio construction, and trading costs. Chapter 5 covers funding: margins, leverage and liquidity spirals.
- **Part II, equities.** Valuation, discretionary investing, dedicated short selling, and quantitative equity. The quant chapter covers value, momentum, quality and betting against beta.
- **Part III, macro.** Asset allocation, global macro with carry and value and momentum across markets, and managed futures.
- **Part IV, arbitrage.** Fixed-income relative value, convertible bonds, and event-driven trades such as merger arbitrage, spin-offs and stubs.
- **Six styles.** Value, trend, liquidity provision, carry, low risk and quality, "applied broadly across asset classes and markets".

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Time series momentum, 58 futures and forwards, January 1985 to June 2012, gross | excess return, volatility, Sharpe ratio | 19.4%, 10.8%, 1.79 |
| The same, after a 2-and-20 fee of about 6% and costs "of 1 to 4%" | Sharpe ratio | "near 1" |
| HML value, US, 1926–2012 | excess return, volatility, Sharpe ratio | 4.6%, 12.3%, 0.4 |
| Betting against beta, US stocks | Sharpe ratio | 0.78 |
| Carry, 1980s to 2011, before costs: currency, bond, commodity, equity, diversified | Sharpe ratio | 0.6, 0.8, 0.5, 0.9, 1.4 |
| Berkshire Hathaway, 1976–2011 | Sharpe ratio | 0.76 |
| Merger arbitrage (RAIM), 1963–1998, simulated after trading costs | return, volatility, Sharpe ratio | 11.1%, 7.74%, 0.63 |
| Value and momentum, US large caps scaled to 6% volatility, 6–9 August 2007 | loss | "about 25%" in four days |
| Trades of about 10% of a stock's typical volume | cost | "about 40 bps" |
| Median cost, US stocks in 2011 (Frazzini, Israel and Moskowitz) | cost | 4.9 bps, value-weighted 9.5 bps |
| Stock loan fees, about 90% of US stocks | a year | 0.10–0.20% |
| Merger deals | share that fail | "about 10%" |

## Where the claims go beyond the evidence

**The thesis has no number.** "Efficiently inefficient" says net returns are close to efficient, but the book never says how close. Any alpha can be read as pay for "costs and risks", and any lack of alpha as competition. As stated, it can't fail a test.

**The headline returns are simulations, gross, from the author's firm.** Time series momentum's 1.79 is a backtest before fees and costs. The book's own net estimate is "near 1", and it says that "historical transaction costs are not known". The carry Sharpe ratios are "before transaction costs". RAIM is a simulation that excludes complex deals and ends in 1998.

**"No free parameters" is too strong.** The book says the trend rule "does not use any free parameters or optimization". But the 40% and 10% volatility targets, the lookbacks, the weighting and the weekly rebalance are all choices. Later in the same chapter, the book concedes "some hindsight in choosing its 1-, 3-, and 12-month trend horizons".

**A high Sharpe ratio that is short a crash.** RAIM's 0.63 is set against the market's 0.40 before the book shows that merger arbitrage loads on short index puts. Its correlation with the market rises in months when stocks fall more than 5%. In Paulson's interview he says that deals are "uncorrelated to the market", which the chapter's own evidence contradicts.

**Interviews and anecdotes are not evidence.** The book reports Paulson's subprime gain ("reportedly" over $15 billion) and Soros's $1 billion on sterling. Asness says that an early test "just worked perfectly". None comes with a record. Dedicated short selling gets a chapter of argument and no performance record for the style.

**Small errors.**

- Table 12.1 labels its 3-month column "2-Month".
- The quant-event text points to Figure 9.7, which is the Unilever spread.
- The betting-against-beta text says "leveraging the safe shorts", meaning longs.

**Credit.**

- The book names data mining, universe bias, look-ahead in signals and costs as the faults of a backtest.
- It says to trade a close-based signal "with a time lag".
- It gives each style's costs and capacity, and treats funding liquidity as a risk in its own right.

## Use in this repo

**My checks.** The numbers I checked agree with the text and with one another:

- Time series momentum: 19.4% less a 6% fee and 1% to 4% of costs, over 10.8% volatility, gives a Sharpe ratio of 1.15 to 0.87. The book says "near 1".
- The quant event: four days at 6% volatility have a standard deviation of 0.74%, so the 25% loss is 34 of them. The book says "more than thirty".
- HML's 4.6/12.3 is 0.37, and Berkshire's 19% over 25% volatility is 0.76.
- Table 2.1's loss probabilities agree with a normal distribution, from 2.3% at four years to 47.5% a day.

**Expect a small edge, net of costs.** The thesis and the numbers agree on scale. A well-known style earns a gross Sharpe ratio of 0.4 to 0.8 alone, and about 1 to 1.4 when diversified. Fees and costs then take a large share. A single-style backtest here showing well above 1 after costs is more likely an error than an edge. That is consistent with the verdict's deflation (`verdict.py`) and the post-publication decay of `post-publication-decay.md`.

**Which styles the repo can build now.**

- **Trend following, on ETFs:** the rule is fully stated. Take the sign of the 1-, 3- and 12-month excess return, with a 40% volatility target per asset and 10% for the whole. Rebalance weekly, on data known the day before. Yahoo has liquid ETFs for equities, bonds, gold and commodities. True futures need Norgate or Databento, which are paid (`registry/README.md`). #408 and #409 review its papers.
- **Momentum and betting against beta, on stocks:** price only, so Yahoo can build them. Yahoo drops delisted stocks, so both would carry a survivorship bias.
- **FX carry:** FRED's short rates and Yahoo's spot rates give the interest gap and the spot move. Forwards would be better.
- **Not yet:**
  - value and quality, which need point-in-time fundamentals (#473).
  - merger arbitrage, which needs deal terms and announcement dates.
  - dedicated short selling, which needs short interest and loan fees.
  - fixed-income and convertible arbitrage, which need repo rates, on-the-run quotes and bond terms.

**Costs match the cost model's scale.** The book's 4.9 bps median and about 40 bps at 10% of typical volume fit `costs.py`'s per-share fees plus a spread. Its rule that costs "really rise" above 10% of volume matches `stress.PARTICIPATION` (0.10) for exits. #383 applies the same cap to every fill.

**Financing is missing.** Chapter 5's P&L includes financing: interest on the prime-broker loan above the bill rate, and a rebate on short proceeds below it. Chapter 8 gives the borrow fees. `CostModel.carry` can price both, but `simulate` never calls it. #554 charges it, so that short and leveraged strategies, such as betting against beta, aren't overstated.

**Funding risk belongs in the stress report.** The book's liquidity spiral, the August 2007 quant event and the 2008 convertible collapse are crowded positions that fail together. `stress.py` reports exposure, size against volume, and the crisis windows of 1998, 2008 and 2020. That matches the book's points, but August 2007 isn't one of the windows. It is the one crisis that hit quant equity alone. Adding it to `stress.CRISES` is a question for the maintainer, since the windows are fixed in advance.

**Each style and parameter is a trial.** The book's styles, their variants (lookbacks, volatility targets, value measures) and the interviews' rules make a large search. The ledger (`trials.py`) counts every one, and the DSR deflates the chosen strategy by that count.
