# Good Economics for Hard Times, through Its Authors' Nobel Lectures

**Citation.** Abhijit V. Banerjee and Esther Duflo. *Good Economics for Hard Times*. PublicAffairs, 2019. ISBN 978-1-61039-950-0, from Open Library's record. **This page doesn't review the book**, which has no open copy. It reviews the authors' two companion Nobel lectures, given on 8 December 2019 and open on nobelprize.org:

- Abhijit Vinayak Banerjee. "[Field Experiments and the Practice of Economics](https://www.nobelprize.org/uploads/2019/10/banerjee-lecture.pdf)". Prize Lecture, 19 pages. A revised version is in the *American Economic Review* 110(7), 1937–1951, 2020.
- Esther Duflo. "[Field Experiments and the Practice of Policy](https://www.nobelprize.org/uploads/2019/10/duflo-lecture.pdf)". Prize Lecture, 27 pages. A revised version is in the *American Economic Review* 110(7), 1952–1973, 2020.

Banerjee writes that the two "are companion papers and should probably be read together". The lectures describe the work of J-PAL's researchers.

**Status.** **Not applicable.** The lectures are about how to learn from field experiments, not about markets. Three of their rules carry over to the project's evaluation. Generalise from many sites, count the results that failed, and expect effects at scale to differ. Most of the issue's questions concern the book's own subjects: trade shocks, slow adjustment, growth forecasts, automation and climate. The lectures don't answer them, and the page doesn't guess.

**Read.** Read on 2026-11-28 from the two PDFs, with `pdftotext`. I read Banerjee's framing of the four objections and his answers on generalisation. I read Duflo's account of how lessons are drawn (her Section 2, on microcredit), of scaling up, and of "plumbing problems". I read the other parts by searching for their key terms, not line by line. The book is unread, as the maintainer decided for books with no open copy (2026-11-27).

## Summary

**Claim.** Banerjee answers four objections to randomised controlled trials (RCTs). They are that RCTs can't generalise, can't address big questions, don't build theory, and don't need economists. He argues that "each of these questions is based on a misunderstanding of both what economics today actually does" and of RCTs. Duflo argues that RCT results reach policy through many experiments and close work with governments, not through one study.

**How the lectures say evidence accumulates.**

- **Generalise a concept, not a program.** Run "the same concept in multiple locations to build confidence". Banerjee cites Meager (2019), whose pooling found the impact of microcredit on earnings "very similar across widely different locations". It was also, "at best, quite small".
- **One study isn't a finding.** In Duflo's words, "RCT researchers do not come to sweeping conclusions about the potential impact of a program based on any single experiment". Instead, "each experiment is like a dot on a pointillist painting".
- **The objections she answers.** Results "may be highly context-dependent". "The process of shelving what does not work may lead to selection bias, reflecting researcher luck more than reality." And at scale, "prices might respond, spillover effects might affect non-participants, political economy reactions might alter program effects".
- **Scaling up.** Duflo describes taking a program from a proof of concept to the government's own staff, testing each step. One lesson is that "it takes many experiments".

**Findings, as the lectures report them.** Banerjee cites a multi-country program for the very poor. Households in it are "substantially richer, healthier and happier than those not included in the program in all but one of the countries". Data from Bangladesh and India "seven and ten years after" show consumption effects "as large as at 36 months". Duflo writes that "over 400 million people have been reached by programs that were scaled up" after J-PAL researchers evaluated them. The authors "try to keep conservative" that count.

## Where the claims go beyond the evidence

**The 400 million is the authors' own count.** It counts reach, not effect, and it comes from the organisation that ran the studies. The lecture doesn't give its method.

**The lectures answer their critics' strawman.** Duflo draws "the strawman" of RCT critique as a figure and answers it. That makes the case clearly, but it answers the weakest form of each objection, by design.

**Credit.** Both lectures say plainly when a result is small, as with microcredit. They name the biases their method is open to, such as shelving null results and effects that alter at scale.

## Use in this repo

**Replicate a strategy across markets, and pool it.** A strategy that works in one market and one period is one dot. The project's version of "the same concept in multiple locations" is the same rule tested on several markets and periods. The results should then be pooled, with the spread between them reported, as Meager does for microcredit. A rule that only works in one place is likely luck (#7).

**Count what was shelved.** "Shelving what does not work" is the file-drawer problem, and the trial ledger exists to stop it (#7). Every variant tried enters the ledger, including the ones that failed. The haircut and the deflated Sharpe ratio then charge for them (`open_familyoffice/evaluation/stats/haircut.py`, #94).

**Effects differ at scale.** A small trial may not survive being scaled up, because prices respond. A strategy is the same. A backtest at small size ignores the price impact of a large one. The cost model charges impact by size (`open_familyoffice/costs/costs.py`, #9), and the stress report's liquidity measure shows where size would bind (`open_familyoffice/evaluation/stats/stress.py`).

**Prefer a natural experiment for a qualitative thesis.** To test a story such as "tariffs hurt exposed firms", compare exposed and unexposed firms around a dated announcement, with the dates fixed in advance. That is the project's event-study method (`event-studies.md`), and it is closer to the lectures' standard than a model fitted after the fact.

**Not answered here.** The issue's questions on the China shock, slow adjustment and under-reaction, growth forecasting, automation and climate need the book itself. If the maintainer provides a copy, they can be added.
