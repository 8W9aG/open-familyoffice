# Fooled by Randomness

**Citation.** Nassim Nicholas Taleb. *Fooled by Randomness: The Hidden Role of Chance in the Markets and in Life*. Texere, New York, 2001, the first edition. An essay of 14 chapters in three parts, with notes. A second edition (Random House, 2004) revised the text and added material. This page read the first edition, so its page numbers and wording are the 2001 edition's.

**Status.** **Planned.** The repo already does most of what the book asks for. It counts every trial, deflates the Sharpe ratio for them, and reports skew, drawdown and CVaR. The book's one argument with no counterpart here is judging a result by its alternative paths. #445 would report a backtest's drawdown and ruin over block-bootstrapped histories.

**Read.** Read on 2026-11-28 from a PDF that the maintainer supplied: a scan of the 2001 edition, two pages to an image, with no text layer. No OCR was available, so three subagents read the page images. They covered pp. 20–59 (chapters 1–3), pp. 84–141 (chapters 6–9 and the start of Part II) and pp. 166–168 (part of chapter 11). I checked Table 3.1, the cohort of managers on pp. 128–129 and the backtester on p. 135 against the images myself. Not read: the prologue, chapters 4, 5 and 10, the rest of chapter 11, chapters 12–14 and the epilogue.

## Summary

**Claim.** People take luck for skill, above all in trading. A record is the one path that happened out of many that could have. Among enough traders, some will have great records by chance. And a strategy that wins often and small, and loses rarely and big, looks safe until it doesn't.

**Method.** An essay, with no data of its own. It argues by stories from the author's career, by thought experiments, and by small worked numbers, some from his own Monte Carlo simulations. Its one cited study on trading rules is Sullivan, Timmermann and White.

**Its worked numbers.** These are illustrations, not data.

| Setting | Number | Where |
| --- | --- | --- |
| A "dentist" earning 15% over bills, at 10% volatility, looks at his account | the chance of a gain is 93% over a year, 67% over a month, 54% over a day and 50.02% over a second | Table 3.1, p. 57 |
| The same, noise to performance | 0.7 to 1 over a year, 30 to 1 over an hour | p. 58 |
| 10,000 managers, each with a fair 50% chance of a good year | "313 managers who made money for five years in a row. Out of pure luck." | p. 128 |
| 10,000 managers, each expected to lose (45% chance of a good year) | 184 still have five good years, "less than 2% of the original cohort" | p. 129 |
| A bet that wins $1 at 999 in 1,000 and loses $10,000 at 1 in 1,000 | an expected loss of about $9, though it wins almost always | Table 6.1, p. 85 |
| A market that rises 1% with 70% chance and falls 10% with 30% chance | an expectation of −2.3, so be short though the rise is likely | Table 6.2, p. 88 |

## Where the claims go beyond the evidence

**Stories stand in for data.** Several claims rest on his own experience: about traders who blew up, about MBAs, and about the advantage of older traders. For example, "I have anecdotal evidence in my business that MBAs tend to blow up" (p. 37). The simulations of traders that he mentions give no figures.

**The thought experiments assume what they show.** The cohorts of managers are fair coins, or coins biased to lose. They show that luck alone can produce records. They don't show how much of the real record is luck, which needs data on real managers and the number who started.

**The rules are rules of thumb.** A move is "deemed to be noise" unless it exceeds the usual daily change (p. 166). A confidence below 90% means "the story would be dead" (p. 166). Neither has a stated basis.

**One small inconsistency.** "19 pleasant surprises for every unpleasant one" over 20 years (p. 58) implies a 95% chance of a good year. Table 3.1 gives 93%.

**Credit.** The arguments are sound where they matter, and the author says what he can't answer. On when a record is truly not luck: "To be honest, I am unable to answer it" (p. 141). For the formal version of his survivorship point, he cites Sullivan, Timmermann and White. Inference on "the subset of surviving trading rules may be misleading" (p. 135).

## Use in this repo

**The monkeys are the trial count, and the repo counts them.** "I have rarely seen anyone count the monkeys" (p. 114). The trial ledger records every strategy and parameter set run (`trials.py`, #7). DSR deflates the Sharpe ratio for the number of trials and their spread (`metrics.dsr`). That is the book's point that the best record "depends more on the size of the initial sample" than on skill (p. 129). StepM tests the selected trial against the whole family (`verdict.py`), which is the Sullivan, Timmermann and White approach (`reality-check-and-spa.md`).

**The backtester is the ledger's reason to exist.** The book's backtester tries 1.83%, then 1.2%, "until I find something that works well" (p. 135). Each of those is a trial. A search that a strategy runs inside its own code is the same thing, out of the ledger's sight (#435).

**Survivorship is flagged on the data.** The book's survivors, the funds and millionaires that are still visible, are the datasets that drop delisted assets. Each evaluation warns when it reads such a dataset (`survivorship: biased`, #231).

**Alternative histories need a report.** The book judges a result "by the costs of the alternative" (p. 26), and its tool is Monte Carlo, "creating artificial history" (p. 41). The repo has the means: `metrics.bootstrapped` resamples blocks of returns. But the tearsheet shows only the drawdown that happened (`tearsheet.py`). #445 would add the median and the 5% worst drawdown over resampled paths, and the share of paths that end in ruin.

**Skew is in the metrics, and the hit rate isn't.** The book's point is that "it is not how likely an event is to happen that matters". What matters is "how much is made when it happens" (p. 88). The repo reports no hit rate. PSR and DSR include skew and kurtosis (`metrics.psr_from`). The Sortino ratio, maximum drawdown and CVaR report the size of the losses (`metrics.py`, #8). The stress report tests the strategy in crises (`stress.crises`, #219).

**A short, calm record understates rare losses.** A rare loss may simply not be in the sample: "our knowledge about the *absence* of red balls will increase very slowly" (p. 96). The minimum track record length grows with negative skew and with kurtosis (`metrics.min_track_record`), so it asks for more data in exactly this case. RQ5 (#32) sets how long a paper trade runs. The dentist table argues for reviewing it at long intervals, because over a day the record is mostly noise.

**A verdict is a failure to reject, not a proof.** "I can use data to disprove a proposition, never to prove one" (p. 101). The verdict's "paper trade" means the strategy hasn't yet failed its tests. It doesn't mean the strategy is proven, and its record should say so.

**A question for the maintainer.** The book's surviving traders "know before getting involved in the trading strategy which events would prove their conjecture wrong" (p. 110). Should a strategy state, in the registry before its paper trade starts, the result that would end it? That would be a change to the protocol, so it's a question, not an issue.
