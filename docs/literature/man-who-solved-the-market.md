# The Man Who Solved the Market

**Citation.** Gregory Zuckerman. *The Man Who Solved the Market: How Jim Simons Launched the Quant Revolution*. Portfolio / Penguin, New York, 2019. ISBN 9780735217980 (hardcover), 9780735217997 (ebook). A journalist's history of Jim Simons and Renaissance Technologies. It draws on "more than four hundred interviews with more than thirty current and former Renaissance employees". Simons spoke to the author "while refusing to discuss Renaissance's trading". So the book's account of the methods is second-hand. Appendix 1 cites "Medallion annual reports" and investors for its returns, and its gross returns and profits "are estimates".

**Status.** **Not applicable** as a source of methods, because Renaissance publishes none. The book's lessons on capacity, horizon and survivorship bear on the harness. They agree with what the volume cap (#383), the trial ledger (`trials.py`) and the decay reviews already do.

**Read.** Read on 2026-11-28 from an ebook PDF that the maintainer supplied, 353 pages with a text layer. Three subagents read the text in full, one third each. They marked each claim by whether the book names a source. I checked the main quotes against the text, and recomputed Appendix 1. The photographs weren't read.

## Summary

**Claim.** Simons built the most profitable fund on record by hiring mathematicians and scientists, not traders. They found many small, short-lived statistical effects and traded them in one model, at a short horizon.

**Method.** A narrative from interviews and press reports. The book's account of the methods, mostly without a named source:

- **Early models.** Hidden Markov models (Leonard Baum), trend and reversion rules in futures, and kernel regression (René Carmona).
- **Medallion.** One model for all signals, on five-minute bars, with holding periods of "one or two days to one or two weeks". Signals were kept if their p-values were "under 0.01", and it traded 150,000–300,000 times a day.
- **Equities.** The hires from IBM's speech group, Robert Mercer and Peter Brown, built one optimiser. It took costs, leverage and risk limits as inputs, and ran "several times an hour".
- **Leverage.** Basket options from Deutsche Bank and Barclays gave about 12.5 to 1, and close to 20 to 1 in 2002.
- **Outside funds.** RIEF, from 2005, used longer-horizon signals with a holding period of a month or more. The book reports backtests "as much as $100 billion" in capacity.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Medallion, 1988–2018, Appendix 1 | average annual return | 39.1% net, 66.1% gross |
| The same | losing years | one, 1989, −4.0% net |
| The same | fees | 5% of assets, and 20% of gains to 2000, then 36% in 2001 and 44% from 2002 |
| The same | fund size | $20M in 1988, about $5.2B in 2004–09, about $10B from 2010 |
| The same | total trading profits | $104.5 billion, before the fund's expenses |
| August 2007 | Medallion's loss in one week | "more than $1 billion", "a stunning 20 percent" |
| RIEF, the outside equity fund | 2008, 2009 | "dropped about 17 percent", then "lost over 6 percent" while the S&P 500 rose 26.5% |
| Mercer to a friend, second-hand | win rate | "We're right 50.75 percent of the time" |
| Basket options, by the IRS | tax saved | "$6.8 billion less in taxes". The dispute was "still ongoing as of the summer of 2019" |

## Where the claims go beyond the evidence

**Most of the methods rest on unnamed sources.** The win rate of 50.75% is Mercer's remark to "a friend", and the author warns that he "likely wasn't sharing his firm's exact trading edge". The rule on p-values, the five-minute bars and the details of 2007 have no named source. They may be right, but a reader can't check them.

**The headline is an arithmetic mean.** The 39.1% and 66.1% are averages of yearly returns. Compounded, Appendix 1 gives 37.7% net and 63.3% gross a year. The difference is small for a fund with one losing year.

**The gross column is the author's estimate.** It follows the fees, gross = net / (1 − fee) + 5%, in every year but 1989 and 1990. For 1990 that rule gives 73.8%, against a printed 77.8%. The book doesn't say how it estimated those two years.

**The text and the table disagree.** Chapter 13 gives 2007 as "gains of 86 percent". The table gives 73.7% net and 136.6% gross. Chapter 16 gives 2018 as "about 45 percent", against 40.0% in the table. Chapter 14 gives about 45% a year after fees from 1988 to 2010. The table's own years to 2009 average 39.7%.

**A sample of one survivor.** The book compares Medallion with Soros, Buffett, Lynch and Dalio, all survivors too. It notes that quant-fund averages "don't include results from secretive funds". It doesn't count the firms that tried the same approach and failed. The one it names, Berlekamp's own fund, "closed in 2012 after recording middling returns".

**Credit.** The book shows the outside funds' losses beside Medallion's gains, and dates every return. It reports the losses of 2007 and March 2000, not only the gains. It quotes Simons on "the system is always leaking", and the firm's view that strong, sensible signals "would have long-ago been traded out".

## Use in this repo

**Capacity is part of the result.** Medallion was capped at about $5 billion and then $10 billion, and it pays out its gains each year. RIEF, with longer signals and far more money, lost in 2008 and 2009 while Medallion made 82% and 39%. A strategy's return is a return at a size. #383 caps each fill at a share of the bar's volume, and the harness should report the capital that a result assumes.

**Many weak signals need a ledger.** A win rate a little above half pays only over many trades, and only if the signals are not chance. The trial ledger (`trials.py`) counts every signal tried, and the DSR (`deflated-sharpe-ratio.md`) deflates the best of them. The book's p < 0.01 rule, applied to thousands of candidates, would still admit many false ones.

**Short horizons give more data.** The book quotes a staffer: "a one-year signal depends on just one annual data point". That is why the repo's short-horizon tests have narrower errors than its long ones. The book's horizon of days is one reason Medallion's record can be judged at all.

**Leverage hid in the options.** Basket options gave Medallion leverage of 12.5 to 1 or more, beyond the brokers' limits, and changed its tax. `stress.py` reports gross and net exposure against capital. A strategy that uses derivatives for leverage should report its exposure through them.

**Tax can be most of the gap.** The IRS put the saving at $6.8 billion over the years of the dispute. `tax.py` taxes short-term gains at each regime's rates, and RQ7 (#34) compares one strategy after tax in five regimes. A structure that turns short-term gains into long-term ones is a tax decision, not an edge, and the repo should not model it.

**Hidden Markov models are already reviewed.** Baum's model is the regime model of `hmmlearn.md`. The book adds no method to it.
