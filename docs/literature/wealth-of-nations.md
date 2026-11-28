# The Wealth of Nations

**Citation.** Adam Smith. *An Inquiry into the Nature and Causes of the Wealth of Nations*. London: W. Strahan and T. Cadell, 1776. In the public domain. Read in [Standard Ebooks' edition](https://standardebooks.org/ebooks/adam-smith/the-wealth-of-nations) (first released 5 October 2021), which is "based on a transcription produced by the Online Library of Liberty". That transcription follows Edwin Cannan's edition of 1904. A founding text, with no data in the modern sense, no funding statement and no disclosure.

**Status.** **Not applicable** as evidence. It is a founding text whose claims later work tested. Its ideas frame pages the repo already has: strategy decay (`strategy-decay.md`, `post-publication-decay.md`), market power (`chokepoint-capitalism.md`), the favourite–longshot bias (`favourite-longshot-bias.md`) and the tax regimes (#9, #34). No code depends on it.

**Read.** Read on 2026-11-28, from the chapter files of Standard Ebooks' edition, because Project Gutenberg was down for maintenance. Two subagents read the chapters that the issue names:

- In full: I.vii, I.ix, II.iv and I.x Part I.
- Also in full: V.i Part III Article I, and from V.ii Part II the four maxims and Article II.
- Closely, with the rest skimmed: I.x Part II, II.ii (paper money, over-issue and the new bank of 1769), and IV.vii Part III.
- Searched for monopoly, with the conclusion read in full: I.xi.

The text has no Glasgow paragraph numbers, so passages are cited by book, chapter, part and article. I checked the quotes below against the text.

## Summary

**Claim.** A nation's wealth grows from the division of labour and the accumulation of stock. Competition, where there is "perfect liberty", pulls prices to their natural level and returns across trades toward equality. Monopolies, corporations and exclusive companies hold prices above that level, at the public's expense.

**Method.** Argument from principles, illustrated by history, prices and cases. The cases include the East India and South Sea companies, the Scottish banks, state lotteries and the taxes of Europe. Smith offers evidence, such as the premium on lottery tickets, but no test in the modern sense.

**The ideas, as the source states them.**

- **Natural price and market price (I.vii).** "The natural price, therefore, is, as it were, the central price, to which the prices of all commodities are continually gravitating." A shortage raises the market price, and the higher price draws in land, labour and stock until it falls back. A surplus does the reverse.
- **What holds a price above the natural price (I.vii).** Secrets in trade, which "can seldom be long kept". Secrets in manufactures, which a dyer may keep "as long as he lives". Natural scarcity, which may "operate forever". And monopolies and exclusive privileges, which "may last as long as the regulations of police which give occasion to them".
- **The price of monopoly (I.vii).** It "is upon every occasion the highest which can be got". The natural price "is the lowest which can be taken … for any considerable time together".
- **The tendency to equal returns (I.x).** Returns across employments "must, in the same neighbourhood, be either perfectly equal or continually tending to equality". This needs three conditions. The trade is "well known and long established", and in its "natural state". It is also the "sole or principal" employment of those in it. A new trade "is always a speculation". "When the trade or practice becomes thoroughly established and well known, the competition reduces them to the level of other trades."
- **Risk and return (I.x, Part I).** "The ordinary rate of profit always rises more or less with the risk. It does not, however, seem to rise in proportion to it." The cause is "absurd presumption in their own good fortune". Lottery tickets sell at "twenty, thirty, and sometimes forty percent advance". And "Bankruptcies are most frequent in the most hazardous trades."
- **Profits fall as stock grows (I.ix, II.iv).** "When the stocks of many rich merchants are turned into the same trade, their mutual competition naturally tends to lower its profit." Interest falls with profit. What "can commonly be given for the use of money" depends on "what can commonly be made by the use of it".
- **The interest of dealers (I.x, I.xi).** "People of the same trade seldom meet together … but the conversation ends in a conspiracy against the public". The interest of the dealers "is always in some respects different from, and even opposite to, that of the public". A law they propose "ought never to be adopted till after having been long and carefully examined".
- **Joint-stock companies (V.i, Part III, Art. I).** The directors are "the managers rather of other people's money than of their own". "Negligence and profusion, therefore, must always prevail, more or less, in the management of the affairs of such a company." Without an exclusive privilege, such a company succeeds only in trades "capable of being reduced to what is called a routine". These are banking, insurance, canals and water supply.
- **Banking (II.ii).** Paper beyond what circulation can absorb "must immediately return upon the banks", and the alarm of a run means "necessarily increasing the run". Commerce "suspended upon the Dædalian wings of paper money" is less secure than on gold and silver.
- **The four maxims of taxation (V.ii, Part II).** Equality: taxes "in proportion to their respective abilities". Certainty: "certain, and not arbitrary". Convenience: levied "at the time, or in the manner, in which it is most likely to be convenient". Economy: take out "as little as possible, over and above what it brings into the public treasury".
- **Capital is mobile (V.ii, Part II, Art. II).** "The proprietor of stock is properly a citizen of the world". He would "remove his stock to some other country" to escape "a vexatious inquisition". And "a very considerable degree of inequality" in a tax "is not near so great an evil as a very small degree of uncertainty".

## Where the claims go beyond the evidence

**The equality of returns is asserted, not measured.** Smith concedes that profit "is so very fluctuating" that a trader "cannot always tell you himself what is the average of his annual profit". He uses the rate of interest as a proxy for profit, because profit can't be measured. So the tendency to equality is an argument about entry and exit, not an observed fact.

**"Gravitating" has no speed.** The mechanism has no rate. The one figure for the time it takes comes from the history of silver (I.xi). "Ninety years is time sufficient" to bring a commodity with no monopoly to its natural price.

**The evidence is anecdote and history.** The fifty-five failed joint-stock companies come from the Abbé Morellet's list. Smith says it was "misinformed with regard to the history of two or three of them". The lottery premium and the share of houses insured are single observations. They support the argument, but are not a test.

**The joint-stock argument predates the modern company.** Smith judged chartered trading companies with monopolies and political power. Many of the trades he thought joint-stock companies couldn't run are now run by listed companies. The agency problem he names has outlasted his conclusion.

**Credit.** Smith states the limits of his own claims: equality needs "perfect liberty", secrets "can seldom be long kept", and profit can't be measured directly. He blames the East India Company's system, "not the character of those who have acted in it".

## Use in this repo

**An edge is a market price above its natural price, and it decays.** Smith's causes of a lasting excess return map onto the reasons an edge lasts:

- Secrets in trade "can seldom be long kept": an edge that others can copy decays.
- Secrets in manufactures last longer: a costly or hard-to-copy method decays more slowly.
- Monopoly and privilege last "as long as the regulations". An edge that rests on access, such as a licence or a data source, lasts while the access does.

His new trade begins with "extraordinary profits", then falls "to the level of other trades". McLean and Pontiff measured that pattern: returns 58% lower after publication (`post-publication-decay.md`). `strategy-decay.md` measured it again. The harness should treat any edge as temporary, and the paper-trading period (#32) tests whether it persists.

**Mean reversion to value.** The pull of market price to natural price is an early form of value investing and of mean reversion. Later work tested it. Poterba and Summers (1988) studied mean reversion in stock prices. Shleifer and Vishny (1997) studied the limits that stop arbitrage from closing a gap. This page didn't review either. Smith's mechanism needs entry and exit, and the time it takes is the open question. A mean-reversion strategy must state its horizon and test it out of sample.

**Risk isn't fully paid, because people overvalue the long shot.** Smith's "absurd presumption", with lottery tickets sold at a premium, is the favourite–longshot bias (`favourite-longshot-bias.md`) and the overweighting of small chances (`thinking-fast-and-slow.md`). His claim that profit doesn't rise "in proportion" to risk anticipates the finding that high-risk assets earn less than their risk implies. A strategy that sells long shots, in betting markets or in options, earns this premium, but also carries the losses of the hazardous trades.

**Count the dealers' interest.** Smith's warning about proposals from "an order of men" whose interest differs from the public's applies to a source's own claims. `chokepoint-capitalism.md` makes the same case for platforms. A literature page names each source's affiliations and disclosures for this reason.

**Other people's money (#150).** The directors' "negligence and profusion" is the agency problem that Jensen and Meckling (1976) formalised. Taleb's *Skin in the Game* (#150) returns to it. So the project judges a fund or a strategy by its results after fees. It also asks whether its managers hold it themselves.

**Banks and runs.** The run that feeds itself, "the alarm … necessarily increasing the run", is the mechanism that Diamond and Dybvig (1983) modelled. It bears on a strategy that depends on funding or on a venue's solvency, such as a crypto exchange.

**The maxims of taxation, for #34.** The four maxims make a checklist for each regime in `tax.py`:

- **Equality:** what the rate depends on, and whether a loss offsets other income.
- **Certainty:** whether the rule is settled. Here `tax.py` already flags each guess, such as prediction-market contracts, which no government has addressed.
- **Convenience:** when the tax falls due, by the first day of the tax year.
- **Economy:** the cost of compliance, such as New Zealand's FIF calculation (`nz_fif.py`).

Smith's point that uncertainty is worse than inequality fits RQ7 (#34). A regime with an unclear rule should report the range of possible taxes, not one guess.

**Capital goes where it is taxed least.** Smith's "citizen of the world" is the reason the project compares five regimes. The result after tax depends on where the investor is resident, and that is a choice.
