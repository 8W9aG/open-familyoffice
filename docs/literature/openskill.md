# OpenSkill: A faster asymmetric multi-team, multiplayer rating system

**Citation.** Vivek Joshy (independent researcher, India). *OpenSkill: A faster asymmetric multi-team, multiplayer rating system*. *Journal of Open Source Software* 9(93), 5901, submitted on 21 July 2023 and published on 9 January 2024. [doi.org/10.21105/joss.05901](https://doi.org/10.21105/joss.05901). The open copy is [arXiv:2401.05451v1](https://arxiv.org/abs/2401.05451). The [code](https://github.com/vivekjoshy/openskill.py) has the MIT licence. The paper states no funding.

**Status.** **Planned.** The study of trader skill (#3709) rates Polymarket wallets, 13F filers and football teams with this package. #3761 would test a second design.

**Read.** Read on 2026-12-20 from the text layer of the arXiv PDF: 7 pages, all in the paper's own words. The paper has no equations and no figures. It says little about its method, so I also read three other things:

- the source of `openskill` 6.2.0, the version that #3709 uses. I read `BradleyTerryFull` in part, and not the other four models.
- the three benchmark notebooks, with their stored output, as they were on 6 January 2024, three days before publication.
- the package's manual, API page and FAQ, through a subagent that gave short quotes.

I did not rerun the benchmarks, because Zenodo refused the download of their data. [Weng and Lin (2011)](https://jmlr.org/papers/v12/weng11a.html), the source of the update rules, has its own review issue (#3760).

## Summary

**Claim.** OpenSkill rates players in games with many teams of unequal size. The paper says that its accuracy is "on par" with TrueSkill, at 3 times the speed of a popular Python version of TrueSkill.

**Method.** The package is a pure Python version of Weng and Lin's Bayesian approximation. Each player has a skill `mu` and an uncertainty `sigma`, which start at 25 and 25/3. There are five models, and the paper recommends Plackett-Luce for most uses. The paper names the families but doesn't list the five. The benchmarks compare Plackett-Luce with Lee's `trueskill` package on matches of the game Overwatch.

**Findings, as the source reports them.**

| Data | Measure | OpenSkill | TrueSkill |
| --- | --- | --- | --- |
| Overwatch, at least 2 matches a player | Winners predicted | 556 of 635 (87.56%) | 587 of 635 (92.44%) |
| The same | Run time | 0.97 s | 3.41 s |
| Overwatch, 1 match a player | Winners predicted | 799 of 1,133 (70.52%) | 830 of 1,133 (73.26%) |
| The same | Run time | 17.64 s | 58.35 (no unit given) |
| Chess | Accuracy and speed | "similar", in less time | No numbers |
| PUBG | Accuracy | 92.03% | Not tested |
| PUBG | Rank-biased overlap | 64.11 | Not tested |

The paper states two limits. Players can't have weights for their share of a win, and a player who is present for part of a game gets no special treatment. Version 6.2.0 does accept weights.

## Where the claims go beyond the evidence

**"On par" is not what the tables show.** TrueSkill predicts more winners in both. In the first table, it gets 31 more of 635 right. Both systems predict the same matches, so a paired test fits. The systems can disagree on at most 127 matches, so the gap is at least 2.75 standard errors. In the second table, it is at least 1.2. The paper gives no error for either.

**The split lets the future in.** The notebook splits the matches into training and test sets at random, not by date. So a rating can read matches that came after the one that it predicts. Both systems have this advantage, so it inflates both accuracies.

**Most test matches are left out.** The notebook keeps 5,661 matches and tests on 1,869. It scores only the 635 in which every player also appears in the training set. The paper doesn't say so.

**The PUBG accuracy measures almost nothing.** The notebook sorts the true order by the predicted order. Then it checks whether the first team of each list is the same, which the sort guarantees. I ran that check on random ratings, with 400 games of 12 teams. It scored 100%, while the true winner was picked in 8% of games. It failed only when teams tied for a place. So 92.03% isn't evidence of skill.

**The chess claim has no support in the repository.** The only chess notebook predicts whether a game is a draw. It doesn't run TrueSkill. Its accuracy is 96.62%, with no base rate beside it.

**Some of the speed is the other package's.** The paper says this itself: TrueSkill with a SciPy backend takes about 8 seconds. It gives no hardware and no repeated runs.

**Credit.** The notebooks, data and stored output are public, so a reader can find these points. The table prints TrueSkill's better accuracy plainly.

## Use in this repo

**Which models the package has.** The docstrings in 6.2.0 name these algorithms of Weng and Lin:

| Model | Algorithm |
| --- | --- |
| `BradleyTerryFull`, which #3709 uses | 1 |
| `BradleyTerryPart` | 2 |
| `ThurstoneMostellerFull` | 3 |
| `ThurstoneMostellerPart` | Based on 3 |
| `PlackettLuce` | 4 |

For two new players in a game of two, Plackett-Luce and both Bradley-Terry models gave the same update. So the paper's choice of Plackett-Luce matters only with three teams or more, and #3709 has two.

**What `tau` does.** Before each game, the package replaces $\sigma^2$ with $\sigma^2 + \tau^2$. The default is 25/300. This keeps `sigma` above zero, so that old results fade. I rated one player against an equal opponent of known strength:

| Games | `sigma`, default `tau` | `sigma`, `tau` near 0 |
| --- | --- | --- |
| 10 | 4.97 | 4.97 |
| 100 | 2.04 | 1.98 |
| 1,000 | 1.44 | 0.84 |
| 5,000 | 1.44 | 0.48 |

- **The fade counts games, not days.** A wallet that stops for a year keeps its `sigma`. The paper calls this "time decay", but the user must raise `sigma` by hand.
- **Zero is ignored in a call.** `rate(tau=0)` uses the model's default, because the code tests `tau` for truth. To turn it off, set `tau=0` in the constructor.

**What `limit_sigma` does.** It stops `sigma` from rising in a game, which `tau` can cause. The default is off. The manual says that without it, the cautious rating can rise after a loss. It doesn't make `sigma` more honest, because it can only make it smaller. Passed to `rate`, it also stays on for later calls.

**Calibration when games are not independent.** The paper says nothing on this, and neither do the documentation pages that I read. So I simulated it. Each of 1,500 players has a true skill drawn from the package's own prior. Each gets 100 updates against an opponent of known strength. In the later rows, the updates are copies of fewer real results.

| Copies of each result | Real results | True skill inside the 95% interval |
| --- | --- | --- |
| 1 | 100 | 97% |
| 5 | 20 | 71% |
| 10 | 10 | 53% |
| 25 | 4 | 24% |

So `sigma` is sound when the model's assumptions hold, and fails fast when results repeat. Copies are the extreme case. Markets that settle together on one event are correlated and not equal, so their loss is smaller. This supports #3761's plan to make one update from each group of games. `tau` doesn't fix this.

**Two formulas for one probability.** Reading the code showed a fault that the paper doesn't mention. `BradleyTerryFull` updates ratings with a logistic curve, but `predict_win` uses a normal curve on the same scale. So its forecasts are more extreme than the beliefs behind the updates:

| Lead in `mu`, with `sigma` 1.5 | `predict_win` | The update's own probability |
| --- | --- | --- |
| 1 | 0.565 | 0.541 |
| 3 | 0.689 | 0.621 |
| 5 | 0.795 | 0.695 |
| 10 | 0.950 | 0.838 |

A test of calibration that uses `predict_win` would find the ratings too confident, even with independent games. #3709 and #3761 should use the update's own probability. I put this on both issues.

**The score `mu - 3 sigma`.** The package's documentation calls 3 a 99.7% interval. That reading needs an honest `sigma`, so the table above applies to it. #3709 also found that this score isn't neutral across prices.

**What the benchmarks mean for our markets.** They measure the share of winners predicted. A bet needs a probability that beats the price, so accuracy alone says nothing about an edge. Our own football ratings show the gap. [`football-elo-disagreement`](../../registry/strategies/football-elo-disagreement.md) lost 4.1% of each unit staked against the odds.

**For the study's paper.** #3709 should not cite this work for accuracy equal to TrueSkill's. It can cite it as the source of the code.

**For the maintainer.** None. The paper suggests no change to the decision rule.
