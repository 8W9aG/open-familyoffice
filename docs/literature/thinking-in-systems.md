# Thinking in Systems, through Meadows's Leverage Points

**Citation.** Donella H. Meadows. *Thinking in Systems: A Primer*. Edited by Diana Wright. Chelsea Green, 2008. ISBN 978-1-60358-055-7, from Open Library's record. **This page doesn't review the book**, which has no open copy. It reviews the author's own open essay on the same subject, which sets out the twelve leverage points that the issue names:

- Donella Meadows. "[Leverage Points: Places to Intervene in a System](https://donellameadows.org/archives/leverage-points-places-to-intervene-in-a-system/)". 1999. Hosted by the Donella Meadows Project, about 10,000 words.

**Status.** **Not applicable.** The essay is argument from experience, with no data of its own, and it gives no rule to test. Four of its ideas become checks for the project. First, delays cause oscillation. Second, positive loops run until something stops them. Third, the goals and rules of a system matter more than its parameters. Fourth, rarely used safeguards are the first to be cut.

**Read.** Read on 2026-11-28, the whole essay, from the project's web page as plain text. I quote only short phrases. The book is unread, as the maintainer decided for books with no open copy (2026-11-27). So the book's "system traps", such as "seeking the wrong goal" and "rule beating", aren't quoted here. The issue names them, and the essay covers the same ground through its leverage points.

## Summary

**Claim.** Leverage points are "places within a complex system ... where a small shift in one thing can produce big changes in everything". They are "not intuitive. Or if they are, we intuitively use them backward". The essay ranks twelve, "in increasing order of effectiveness". They run from parameters such as taxes and subsidies, at 12, to the goals of the system at 3. Above the goals come the paradigm at 2, and the power to transcend paradigms at 1.

**The points that bear on the project.**

- **Delays (9).** "Delays in feedback loops are critical determinants of system behavior. They are common causes of oscillations." Power plants take years to build and last decades, so "almost every electricity industry in the world experiences long oscillations between overcapacity and undercapacity". She adds that "the great push to reduce information and money transfer delays in financial markets is just asking for wild gyrations".
- **Negative loops (8).** A balancing loop needs "a goal", "a monitoring and signaling device" and "a response mechanism". One mistake is to strip away "emergency" responses "because they aren't often used and they appear to be costly".
- **Positive loops (7).** "A system with an unchecked positive loop ultimately will destroy itself." Usually "a negative loop will kick in sooner or later". Slowing the gain of a positive loop is "usually a more powerful leverage point" than strengthening negative loops.
- **Information flows (6).** Who has access to information, and when.
- **Rules (5).** "If you want to understand the deepest malfunctions of systems, pay attention to the rules, and to who has power over them."
- **Goals (3).** If the goal is wrong, "everything further down the list ... will be twisted to conform to that goal".

**Findings.** None. The essay cites Forrester's models and Dennis Meadows's model of commodity cycles as examples, without data.

## Where the claims go beyond the evidence

**The ranking is a judgement.** The list grows in the essay itself, from nine items on a flip chart to twelve. The essay gives no test of the order. It is the view of an experienced modeller.

**Its examples are its own models.** Forrester's world and urban models stand as evidence that leverage points are counterintuitive. Their own predictions are not checked in the essay.

**Credit.** It warns that leverage points are hard to find in a new system, and that "there are no cheap tickets to mastery". It names delays as a cause of cycles, which commodity and capacity cycles bear out.

## Use in this repo

**State a thesis as a loop, with what stops it.** A momentum or crowded-trade strategy rides a positive loop. The essay's point is that such a loop runs until a negative loop stops it. A thesis should then name the stopping loop and its signal, such as crowding, valuation or funding. The verdict can check that the strategy's exit rule watches that signal (#12). A strategy that can't name what ends its edge is a bet that the loop runs forever (`strategy-decay.md`).

**Delays make cycles that a strategy could time.** Capacity cycles in commodities and semiconductors come from the delay between investment and output (`chip-war.md`). A strategy that trades the phase of such a cycle needs point-in-time data on capacity and orders, dated by release. It also needs the length of the delay to be stable, which the essay doesn't show.

**The project's goal and rules are its highest leverage points.** The project hill-climbs a metric under a set of rules: the north star and the verdict. By the essay's ranking, a wrong goal twists everything below it. If the metric can rise while the strategy gets worse, the search will find that way. Three guards already exist:

- The trial ledger counts every attempt, so the search's luck is charged (#7).
- The selection tests compare the best with its rivals (`open_familyoffice/evaluation/stats/selection.py`, #11).
- The look-ahead oracle catches one way to beat the rules (#87).

A fourth would check the result against a measure that the search didn't optimise, such as a second metric or a later period.

**Keep the rarely used safeguards.** Costs, the stress windows and the risk checks rarely change a verdict. That makes them the ones that look costly and get removed. The essay's point is that they matter most in the conditions the backtest saw least (`open_familyoffice/evaluation/stats/stress.py`, #219).
