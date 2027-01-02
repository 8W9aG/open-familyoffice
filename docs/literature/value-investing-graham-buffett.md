# Value Investing: From Graham to Buffett and Beyond

**Citation.** Bruce C. N. Greenwald, Judd Kahn, Paul D. Sonkin and Michael van Biema (Columbia Business School). *Value Investing: From Graham to Buffett and Beyond*. John Wiley & Sons, 2001, first edition. The second edition (2020) has other co-authors, and this page doesn't review it. The e-book PDF has no copyright page, so the publisher and year come from the issue, and this page gives no ISBN.

**Status.** **Used.** #806 built the point-in-time Greenwald screen (`open_familyoffice/rules/greenwald.py`, `open-familyoffice greenwald`, and the `greenwald` rule input) and backtested `greenwald-epv-sp100` on `sec-xbrl`. It is rejected since #5132 restored General Motors' debt, whose absence made the stock look cheap. The screen covers book value, net current assets, EPV, the three cases, and the five-year franchise ROC check. Reproduction cost beyond the balance sheet remains omitted.

**Read.** Read on 2026-11-29 from the e-book PDF that the maintainer attached to the issue, 331 pages, with a text layer. I read the three elements of value in Chapter 3 in full. I also read the WD-40 valuation in Chapter 6, from its earnings power value to its franchise value. I searched Chapters 1, 2, 5, 7 and 8 for their rules, sentence by sentence. I didn't read Part III's eight profiles of investors, the appendices or the references. Each quote below is from the book's text.

## Summary

**Claim.** A company's value has three layers, in order of reliability:

1. The value of its assets, at what a competitor would pay to reproduce them.
2. The value of its current earnings, if they stay level.
3. The value of its growth.

Growth adds value only for a firm behind barriers to entry, which the book calls a franchise.

**Method.** The book is a textbook, with worked valuations of Ford, WD-40 and Intel and with profiles of practitioners. It has no statistical test of its own.

- **Asset value (Chapter 3).** Work down the balance sheet, from cash, whose value is plain, to goodwill, whose value is "often highly problematic". In a declining industry, value the assets at liquidation. In a viable one, value them at reproduction cost, "the amount Ford or a competitor would have to pay to replace them today". For a firm with no competitive advantage, "the intrinsic value is the asset value".
- **Earnings power value (Chapter 3).** $\mathrm{EPV} = E / R$, where $E$ is "Adjusted Earnings" and $R$ is "the current cost of capital". The adjustments remove frequent "onetime" charges, put true reinvestment in place of reported depreciation, and move earnings to the middle of the business cycle. The growth rate is zero.
- **The three cases (Chapter 3).** EPV below asset value means that management is not earning what the assets should. In the book's words, it "is not using the assets to produce the level of earnings that it should". EPV equal to asset value means no competitive advantage, and growth "has no value". EPV above asset value means "strong barriers to entry". "The difference between the EPV and the asset value is the value of the franchise".
- **The sources of a franchise (Chapter 5).** Customer captivity, from habit, switching costs or search costs. Proprietary technology that an entrant can't get "on the same terms". Economies of scale, but only "combined with customer (demand) advantages that provide the company with a predominant share of the market". "By themselves, economies of scale aren't sufficient".
- **The value of growth (Chapter 7).** Growth is worth what its new capital earns above that capital's cost. The book calls this relationship "the principal determinant of the value of growth". The valuation factor is $(\mathrm{ROC} - G)/(R - G)$, for return on capital $\mathrm{ROC}$ and growth rate $G$. "As long as ROC is larger than R, any increase in the growth rate raises the valuation factor".

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Low market-to-book portfolios | Studies the book cites, since the 1920s | "outperformed the market by 3 to 5 percent a year or more" |
| Active managers | After "effort and expense" | "approximately 70 percent" did worse than a passive, low-cost portfolio |
| WD-40, EPV | Net income $21.9 million, cost of capital 6% or 12% | $365 million or $183 million |
| WD-40, a share | Cost of capital 8%, with cash added | $18.50 |
| WD-40, reproduction cost | Book value $55 million, plus three years of advertising and SG&A | About $180 million |
| WD-40, franchise value | EPV $274 million at 8%, less $180 million | About $96 million |

## Where the claims go beyond the evidence

**The evidence is borrowed.** The returns of value portfolios come from studies the book cites, not from its own test. The "superinvestors" of Chapter 1 are managers chosen because they succeeded, so they can't show that the method caused the returns.

**Reproduction cost is a judgement.** WD-40's asset value rose from $55 million to $180 million when the authors counted three years of advertising and SG&A as assets. They say that "this decision requires judgment based on experience". So the franchise value, the gap that defines a moat, moves with that choice.

**The cost of capital moves the answer.** WD-40's EPV is $365 million at 6% and $183 million at 12%. The book picks 8% as its "preferred rate", without a test of that choice.

**Credit.** The book isolates growth, the least reliable layer, to "keep it from infecting" the other two. It states when growth is worth nothing, which most valuation methods leave out. It gives every step of the WD-40 valuation, so a reader can change any input.

## Use in this repo

**Which layers XBRL can compute (point 2).** Following #751, each layer is one of the four forms of `.claude/skills/literature-review/project.md`.

- **A checklist on point-in-time fundamentals: asset value and EPV.** `registry/datasets/sec-xbrl.yaml` gives current assets and liabilities, long-term debt and equity, each as filed. That gives Graham's net-net figure and book value now. EPV needs operating income, depreciation, capital expenditure and cash. #589 would add each of them, and total assets and liabilities. The cost of capital is a fixed choice, and the book's 6%, 8% and 12% show how far it moves the result. Each choice is a trial (#7).
- **A checklist: the value of growth.** Return on capital needs operating income and invested capital, which #589's fields give. A test of whether $\mathrm{ROC} > R$ is then a rule.
- **A language model's dated reading: the moat.** Whether a gap between EPV and asset value is a franchise or an error is the book's central judgement. Its sources of a franchise are things a 10-K describes: customer habits, switching costs, patents and market share. A model could rate them from the filing as filed (#568). It must be tested only after the model's release (`docs/soundness.md` O10).
- **Judgement that stays judgement.** Reproduction cost beyond the balance sheet, such as WD-40's three years of advertising, needs an estimate of what an entrant would spend. No filing states it.

**A check on the moat from the data.** The book's account of a franchise implies two things a screen can test without judgement. A franchise earns a return on capital above its cost of capital, year after year. And its market share stays stable. The first needs #589's fields. The second needs the revenue of each firm's competitors, which needs an industry code that `sec-xbrl` lacks.

**Survivorship.** The asset-value case picks firms whose earnings fall short of their assets. Many of them fail. Yahoo Finance has no delisted stocks, so a test on it sees only the ones that survived.

**Against the other reviews.** `security-analysis.md` (#752) reviews the 1940 text that this book builds on, and Greenwald's essay in its sixth edition repeats the three cases. `intelligent-investor.md` gives Graham's net-net rule, the asset layer at liquidation value. `narrative-and-numbers.md` (Damodaran) values growth through a story about the firm. This book values growth only behind a barrier, and asks the analyst to show the barrier first.

**For the maintainer.** None. The book suggests no change to the decision rule.
