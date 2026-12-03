# Nasdaq-100 futures in the weeks after crude oil fell

## In brief

- **Claim:** Stocks earn more in the weeks after a fall in the price of crude oil.
- **Rule:** Hold NQ futures when CL fell over a month that ended a week ago, else bills.
- **Result:** Sharpe -0.03 against NQ's +0.27 from 2000 to 2026, with a drawdown of 57% against 79%; rejected.

## The claim

US stocks earn more in the weeks after a fall in the price of crude oil than after a rise. A rule that holds E-mini Nasdaq-100 futures (NQ) long when WTI crude oil futures (CL) fell over a month that ended a week ago, and bills otherwise, earns more than NQ bought and held, for each unit of risk.

## The mechanism

Driesprong, Jacobsen and Maat (2008) find that changes in oil prices predict stock market returns, with a negative sign: "A rise in oil prices drastically lowers future stock returns." They read it as an underreaction: "Investors seem to underreact to information in the price of oil." An oil shock changes the costs and the demand of most firms, but investors take time to put that into stock prices. So the stock market moves in the direction of the oil news over the weeks after it, not on the day. The people who lose to the rule are the investors who hold stocks through the slow fall after a rise in oil, and who sell before the slow recovery after a fall.

The paper also finds that "the relation between monthly stock returns and lagged monthly oil price changes strengthens once we introduce lags of several trading days." So the rule reads the oil change over a month that ended a week ago, not the newest month.

It is an `explore` draw on weekly `futures`. No strategy reads crude oil to time an equity future yet. NQ and CL are two of the draw's suggested tickers.

## The sources

- Driesprong, G., Jacobsen, B. and Maat, B. (2008). Striking oil: Another puzzle? *Journal of Financial Economics* 89(2), 307–327, August 2008. Only the abstract was read, on IDEAS and EconPapers, through `web-fetch`. SSRN and ScienceDirect returned 403. The abstract doesn't state the sample end, so the spec gives only the year of publication, 2008, and the harness splits the backtest there. Yahoo's NQ and CL series start in 2000, so most of the sample is after the source.

## The exact rule

- Tickers: `NQ` (traded) and `CL` (read only), Yahoo Finance's `NQ=F` and `CL=F`, daily bars. CL is listed only so that the rule can read it. A when-clause that is true only on NQ (its price over NQ's is exactly 1) keeps CL out of the book, as in `copper-gold-treasuries` (#1411).
- Horizon: weekly.
- Signal: `lag(return(ticker(CL), lookback), delay)`, the return of CL over `lookback: 21` daily bars (about a month), ending `delay: 5` bars (about a week) before the newest bar.
- Gate: hold NQ when that signal is below `zero: 0`, else bills.
- Sizing: all of the book in NQ when the gate is open.
- Benchmark: NQ bought and held.
- The month and the week of lag come from the abstract's "monthly" changes and "several trading days". They were chosen before the test and are not tuned.

## The result expected, and what refutes it

Expected: NQ is held in about half the weeks. The rule has a Sharpe ratio above NQ's and a smaller drawdown, because the large equity falls of 2008 and 2022 came after rises in oil. Its total return can be below NQ's, because it is in bills half the time.

Refuted: a Sharpe ratio not above NQ bought and held, or a mean return of NQ in the weeks held that is not above its mean in the weeks out. A result that holds before 2008 and not after it says the market learned the pattern after the paper.

## The result

The test: `scripts/backtest.py nasdaq-futures-after-oil-falls`, on Yahoo's daily `NQ=F` and `CL=F` bars from 2000-10-03 to 2026-12-02 (6,608 periods), rebalanced weekly. Idle cash earned the three-month bill rate.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.633 against the level 0.95, over one trial. StepM doesn't reject a zero alpha, and the mean excess over NQ bought and held is −0.000303 a period after costs.

| Metric | Strategy, net | NQ bought and held |
| --- | --- | --- |
| Total | −13.3% | +335.8% |
| A year | −0.5% | +5.8% |
| Volatility | 19.1% | 25.7% |
| Sharpe ratio | −0.03 | 0.27 |
| Max drawdown | −57.0% | −79.1% |

The rule held NQ 44.9% of the time, with a beta of 0.55 to NQ. Costs came to 75% of capital over the 26 years, and the trading-speed check reports that they take 69% of the Sharpe ratio before costs.

**The thesis is refuted.** It said the rule would have a Sharpe ratio above NQ's, and it has −0.03 against 0.27. Its drawdown is smaller than NQ's, as expected, but only because it is out of the market half the time. It still lost 57%. Before costs the return is about +62% of capital (the net total plus the costs), still far below NQ's. So the weeks after a fall in oil were not better weeks to hold NQ than the others, by enough to matter.

**After the source.** The spec gives only the publication year, 2008, so the harness splits at 2008-12-31. Before the split, from 2000 to 2008, the rule's Sharpe ratio was −0.19 against NQ's −0.30, and its mean excess over NQ was +0.021% a period: it beat NQ in the period that the paper's sample could have covered, mostly by being out of part of the 2000–2002 and 2008 falls. After the split, over 4,508 periods, its Sharpe ratio was +0.26 against NQ's +0.84, and its mean excess was −0.054% a period. The edge didn't hold after the source. From 2009 to 2026, oil and US stocks often moved together, as in 2009, 2014–2016 and 2020, when falls in oil came with falls in demand. That is the opposite of the supply shocks that the paper's mechanism needs.

## What it did without

- **The paper's own text.** Only the abstract was read. It gives the sign and says that a lag of several trading days strengthens the relation, but not the lag, the sample end, or a trading rule. The month and the week here are this thesis's reading of the abstract.
- **A broad stock index.** The paper tests stock markets in general. NQ is a technology-heavy index, whose large rise from 2009 left the rule behind whenever oil rose. ES would be a closer test, and a revision on ES would be a new trial in this family.
- **Clean futures returns.** Yahoo's `=F` series are front months with unadjusted rolls (#464), so each roll is a jump that no one could trade. CL's rolls are monthly, so the signal reads some roll jumps as oil changes. The CL bars of April 2020, when the front month went below zero, are one example. Norgate's back-adjusted continuous series would remove them (`wanted`).
- **A cause for each oil move.** The mechanism is about supply shocks. A fall in oil from a fall in demand is bad news for stocks, not good news. A rule that reads only the price can't tell the two apart.

## Literature issues opened

- Issue #1557: Driesprong, Jacobsen and Maat (2008).
