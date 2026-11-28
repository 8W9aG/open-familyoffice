# A Man for All Markets

**Citation.** Edward O. Thorp. *A Man for All Markets: From Las Vegas to Wall Street, How I Beat the Dealer and the Market*. Random House, New York, 2017. ISBN 9781400067961, ebook ISBN 9780812998740. Foreword by Nassim Nicholas Taleb. A memoir, with notes, a bibliography and five appendices of tables. Appendices D and E give the returns of Princeton Newport Partners (PNP) and of a statistical-arbitrage account. The book doesn't say whether anyone audited them.

**Status.** **Planned.** Three things here bear on open work. Thorp's Kelly practice supports the sizing rule of soundness check M8. His check of Madoff gives the harness a test of a track record. Appendix E gives a public record for the statistical-arbitrage review (`quantitative-portfolio-management.md`). No code in the repo depends on the book.

**Read.** Read on 2026-11-28 from an ebook PDF that the maintainer supplied, which has a text layer. Three subagents read the extracted text in full, one third each. I read Appendices D and E myself, and checked the main quotes against the text. The photographs and the comparison graphs, Tables 15 and 17, aren't in the text, so this page didn't see them.

## Summary

**Claim.** An edge can be found by mathematics and checked by computation, in casinos and in markets. Surviving it takes bets sized to the edge, with the Kelly criterion as the guide. Most investors do best to index.

**Method.** A memoir of Thorp's own work, in his account:

- **Blackjack.** A computer study of how the cards left in the deck change the player's edge. Then two tests at the tables, in 1960 and 1961, and a published system.
- **Roulette.** A computer worn hidden at the table, built with Claude Shannon, which predicted the ball's octant on the wheel.
- **Warrants and options.** A pricing formula from 1967 that he says is the same as Black–Scholes. Positions were delta-hedged, with a hedge ratio from the slope of the formula.
- **PNP.** A fund of hedged convertibles, warrants and options, from 1969 to 1988. Every hedge was delta-neutral, and the portfolio was also hedged for rates, the market and volatility.
- **Statistical arbitrage.** A reversal rule on two-week returns, later neutral to industries and then to factors, traded from 1985 to 2002.
- **Madoff.** In 1991, a check of a client's Madoff account, trade by trade, against the exchanges' records.
- **Kelly.** "The optimal Kelly bet is the percent of your capital equal to your edge, divided by the odds".

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Blackjack, 1961, Reno and Lake Tahoe, about thirty hours of play | bankroll | $10,000 grew to $21,000 |
| Roulette computer, bets on five numbers | win rate and edge | a fifth of the time, "a 44 percent edge" |
| PNP, November 1969 to December 1988, Appendix D | annual compound return | 19.1% gross, 15.1% net to the limited partners, 10.2% for the S&P 500, 8.1% for T-bills |
| The same | losses | "We had no losing years or losing quarters." |
| Reversal rule, top and bottom tenths by two-week return | historical return | "the annualized return was 20 percent" |
| XYZ statistical arbitrage, August 1992 to September 2002, 122 months, unlevered, before fees | return and standard deviation | 18.2% and 6.68% a year, against 7.77% and 15.07% for the S&P 500 |
| The same, at a T-bill rate of 5% that the text assumes | Sharpe ratio | 1.98, against 0.18 for the S&P 500 |
| Madoff, 1991, a client's two accounts | options trades checked | about 160. For half of them, "no trades occurred on the exchange" |
| Hedge funds, 1996–2014, citing Getmansky, Lo and Lee | average annual return | "an actual 6.3 percent" against a reported 12.6% |
| Kelly in practice | the fraction most users bet | "typically one-half Kelly or less" |
| An endowment's spending, from simulations by Art Quaife | a safe draw | 2% of the original gift, adjusted for inflation, with a 96% chance it never runs out |

## Where the claims go beyond the evidence

**The record is the author's own.** The trip results, the roulette edge, the 1967 formula and the Madoff analysis rest on Thorp's account. The book shows no documents for them. The one outside check it reports is Barra's: the statistical-arbitrage returns were "essentially factor-neutral".

**Appendix D doesn't add up.** Compounding its own twenty periods gives a gross total of 2,612% and 18.8% a year, not the printed 2,734% and 19.1%. The net column matches to rounding: 1,379% and 15.1% a year. The gap is small, but the gross figure is the one the text cites.

**PNP's record would fail Thorp's own test.** He doubted Madoff because returns were too smooth, with no losing months. PNP had no losing years or quarters. So smoothness alone can't tell a true record from a false one. Only the check of trades separated them, and the book reports no such check of PNP.

**The Sharpe ratio of 1.98 depends on its rate.** The book assumes 5% for T-bills over 1992 to 2002. Return over risk without the rate is 2.73, and the text gives both. The record has no leverage and no fees, while investors got a levered and net return.

**Tests at the tables were small.** Thirty hours of blackjack can't establish an edge of 1% to 2% on its own. The edge comes from the computer study, and the trip only failed to refute it. The roulette edge, 44%, comes from bets of dimes, and the book gives no count of spins.

**Few dates for when an edge decayed.** Statistical arbitrage earned 25–30% in 1985, about 15% by 1988, and too little by 2002. The book blames crowding and, for 2002, its own wish to stop. It gives no test of either.

**Credit.** Thorp names the decay of each edge he had, from blackjack to statistical arbitrage. He separates "doing better than the market", which "is often simply luck", from beating it with "a statistically significant edge". He states the Kelly formula correctly, and advises betting half Kelly or less, on "a conservative estimate" when the odds are uncertain.

## Use in this repo

**Size below Kelly, on a conservative edge.** Thorp's practice agrees with soundness check M8 and with the Kelly reviews (`kelly-criterion.md`, `kelly-parameter-uncertainty.md`). Bet a fraction of Kelly, half or less, on an estimate of the edge that allows for its error. M8's shrinkage factor is a formal version of his "conservative estimate".

**Check claimed trades against the market's volume.** Thorp's test of Madoff was the one that worked. Reported trades were larger than the whole market's volume, or didn't happen. The harness has the same risk in a backtest: a fill larger than the market could take. `stress.py` already caps an exit at 10% of the day's volume, but entries have no cap. #383 asks for the same cap on every fill.

**A smooth record is a reason to look, not a verdict.** The serial-correlation check (`docs/soundness.md`, M1) and the drawdown page's warning on smoothed returns (`maximum-drawdown.md`) flag a record like Madoff's. They would flag PNP's too. So the harness should treat a smooth record as a question for the data behind it, not as fraud.

**Self-reported indices overstate hedge funds.** Thorp's 6.3% against 12.6% is the same bias as survivorship in crypto (`crypto-survivorship-bias.md`). A comparison of a strategy against a hedge-fund index needs a source that keeps the funds that stopped reporting.

**Edges decay, and capacity limits them.** Each of Thorp's edges shrank as others learned it, as the decay reviews find (`strategy-decay.md`, `post-publication-decay.md`). "Every stock market system with an edge is necessarily limited in the amount of money it can use". A strategy's record should report its size against volume beside its return.

**Leverage turned LTCM's small edge into ruin.** Thorp says LTCM's unlevered profit was under 1% a year, levered 30 to 100 times. That agrees with the LTCM review (`when-genius-failed.md`). PNP held hedged positions of about 3.7 times its capital, and its statistical arbitrage at 2 to 1 or less.
