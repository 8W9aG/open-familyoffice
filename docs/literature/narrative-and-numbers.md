# Narrative and Numbers

**Citation.** Aswath Damodaran (Stern School of Business, New York University). *Narrative and Numbers: The Value of Stories in Business*. Columbia Business School Publishing, an imprint of Columbia University Press, 23 February 2017. [doi:10.7312/damo18048](https://doi.org/10.7312/damo18048). Crossref lists the e-book's ISBN as 9780231542746. The issue gave the publisher as Columbia Business School Publishing, and Crossref gives Columbia University Press. Both names hold, because the first is an imprint of the second. **The book itself was not read.** This page reviews two of the author's own slide decks on the same method, which he hosts at NYU Stern:

- "Numbers and Narrative: Modeling, Story Telling and Investing", 57 slides, created 2 June 2016: [narrative&numberslong2016.pdf](https://pages.stern.nyu.edu/~adamodar/pdfiles/country/narrative&numberslong2016.pdf).
- The short deck of March 2025, 42 slides: [narrative&numbersrealshort2025.pdf](https://pages.stern.nyu.edu/~adamodar/pdfiles/country/narrative&numbersrealshort2025.pdf).

**Status.** **Planned.** #425 builds the first strategies, and some are qualitative. #751 asks reviews to say how a qualitative method could be tested. This page does that for the step from a story to the inputs of a valuation. #800 holds the follow-up.

**Read.** Read on 2026-11-29, from the two PDFs, through their text layers. I read every slide's text in both decks. Slides that are only images, such as "The Steps" and the Uber and Alibaba valuation pictures, have no text, and I didn't see them. Slides hold the method and the worked examples, but less of the argument than a book. So this page can't say what the book adds to the decks, such as its chapters on managers and the corporate life cycle.

## Summary

**Claim.** A good valuation joins a story about a business to the numbers that value it. A story that no valuation input reflects can't change the value. A set of numbers with no story behind it is hard to check and easy to forget.

**Method.** The decks give five steps. They work them through for Amazon (October 2014), Uber (June 2014, updated September 2015), Ferrari and Alibaba (September 2014), and Nvidia (2025).

1. **Survey the landscape:** the company, its markets, its competition and the macro setting.
2. **Create a narrative** for the company's future. "Keep it simple" and "Keep it focused".
3. **Check the narrative** against history, economic first principles and common sense. A story can be impossible, implausible or improbable.
4. **Connect the narrative to the drivers of value.** The total market and the market share give revenues. The other drivers are the operating margin, the reinvestment as a sales-to-capital ratio, the cost of capital and a probability of failure. A discounted cash flow (DCF) model then gives the value.
5. **Keep the feedback loop open:** show the valuation to people who disagree, and let their criticisms be specific.

The decks add three kinds of change to a story. A **break** ends it, for example a default or a legal event. A **shift** changes its size or profitability. A **change** brings an entry into a new market or an exit from an old one. Earnings reports, corporate actions, management changes, macro changes and political changes are the occasions to check the story again.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Amazon, the base story | October 2014, price $287.06 | Value $175.25 a share, price at 163.84% of value |
| Amazon, an optimistic story | The same, 20% growth, margin 12.84% in year 10 | $468.51 a share |
| Amazon, a pessimistic story | The same, margin 2.85% in year 10 | $32.72 a share |
| Alibaba, the China story | September 2014, before the IPO | $65.98 a share |
| Alibaba, the global story | The same, 40% growth for 5 years | $92.52 a share |
| Uber, the urban car service story | June 2014, a 10% market share, 40% margin | Inputs only, the value is in an image |
| Ferrari, the exclusive-club story | Margin 18.2%, sales to capital 1.42, cost of capital 6.96% | Inputs only, the value is in an image |

The decks report no test of the method. Each number is the author's own valuation of one company on one date.

## Where the claims go beyond the evidence

**No test.** The decks show how to value a company, not whether values made this way predict returns. They give no record of stories valued at one date and the prices that followed.

**Each story sets the value.** The three Amazon stories give $32.72, $175.25 and $468.51 a share, from the same company on the same date. The method makes the choice of story visible, but the decks give no rule for choosing between stories. The feedback loop asks for other views, not for a probability on each one.

**Worked examples, chosen by the author.** Amazon, Uber, Ferrari, Alibaba and Nvidia are famous companies, and the decks show the author's own valuations of them. The decks don't say how the stories that turned out wrong compare with the ones that turned out right.

**Credit.** The decks state the method's main limit themselves: "Nothing can destroy an investor more than hubris". They show the same company under several stories, which makes the range of values plain. They also tie every qualitative claim to a number that a reader can dispute.

## Use in this repo

**A direct way to make a story testable (#751).** The method is the "language model's dated reading" form in `.claude/skills/literature-review/project.md`, with a valuation at the end. Step 4 turns the story into a fixed set of inputs. So a model could read a dated 10-K, write the story, and give the inputs. A DCF then gives a value, and the strategy buys the stocks whose price is furthest below it. Each part of that is a rule the harness can run, and only the story is judgement.

**What the harness would need (point 2).**

- **The filing text, as of its date.** #568 would add the text of 10-K, 10-Q and S-1 filings by section. Without it, the model has nothing dated to read.
- **The base year's numbers.** `registry/datasets/sec-xbrl.yaml` gives revenue, current assets and liabilities, long-term debt, equity, diluted EPS and dividends per share. A DCF also needs operating income, the tax rate, invested capital, cash and the share count. #589 would add operating income, pretax income, cash, capital expenditure, depreciation, total assets and liabilities, and shares outstanding. Those give each input, with invested capital taken from the balance sheet.
- **Prices, for the gap.** Yahoo Finance has no delisted stocks. A screen for prices far below value picks the stocks that the market thinks may fail, and the failed ones are missing. So a test on survivors overstates the screen.
- **The model's release date.** `docs/soundness.md` O10 counts only evidence after the model's release. A model knows how Amazon's story turned out, so a backtest on its training years would leak. `real-time-versus-replay.md` finds a replay overstated alpha several times over. A paper trade is the clean test.
- **A fixed set of inputs.** The decks' inputs are revenue growth, the operating margin, the sales-to-capital ratio, the cost of capital and a probability of failure. The strategy must fix the list, the terminal growth rate and the DCF's form before the test. Each choice, and each version of the prompt, is a trial in the ledger (#7).

**Several stories, not one.** The Amazon range shows that one story gives one value out of many. A stronger test asks the model for several stories with a probability on each, as the "stated forecast with a probability" form says. A proper scoring rule (`scoring.py`, #109) can then score each story's events, such as a margin above a threshold in year 5.

**The occasions to check a story.** The decks name earnings reports and corporate actions as the times to revise a story. The 8-K dates of `sec-edgar` (#567) give those dates, so a strategy would revise its inputs only on them, not every day.

**Against the other reviews.** `narrative-economics.md` (Shiller) is about stories that spread through a whole economy. This method is about the story of one company, tied to its numbers. `intelligent-investor.md` gives Graham's fixed criteria, and `buffett-letters.md` gives Buffett's judgements. This method sits between them: a judgement, with each part written as a number.

**For the maintainer.** None. The method suggests no change to the decision rule.
