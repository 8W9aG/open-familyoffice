# Quaternion Algebras

**Citation.** John Voight (now at the University of Sydney). *Quaternion Algebras*. Graduate Texts in Mathematics 288. Springer, 2021. ISBN 978-3-030-56692-0 (print), DOI [10.1007/978-3-030-56694-4](https://doi.org/10.1007/978-3-030-56694-4). Open access. The licence, Creative Commons Attribution-NonCommercial 4.0, comes from a search summary of the publisher's page, because the author's PDF doesn't state it. The author keeps a corrected post-publication version on [his site](https://jvoight.github.io/quat.html). The work was funded by NSF awards DMS-0901971 and DMS-1151047 and by a Simons Collaboration award. Dartmouth College supported the open-access publication.

**Status.** **Not applicable.** It is a graduate text in pure mathematics. Nothing in it bears on how the project builds, tests or paper trades a strategy.

**Read.** Read on 2026-11-28 from the post-publication version, v.1.0.7u of 5 August 2026, 883 pages, as text extracted from the author's PDF. Springer's pages and OAPEN refused the fetch. I read the edition note, the preface, the guide to reading it, the acknowledgements and the contents. I also read the end of chapter 1, where the author lists applications. I didn't read the body of the 43 chapters.

## Summary

A reference text on quaternion algebras, which the author treats as "noncommutative quadratic fields". It has five parts. They are algebra, arithmetic (orders, ideals and class numbers), and analysis (zeta functions and the trace formula). Then come geometry and topology (hyperbolic geometry and Kleinian groups), and arithmetic geometry (Shimura curves and modular forms). Each chapter opens with an introductory section, and the preface suggests six paths through the book for courses of different kinds. Outside mathematics, chapter 1 names three uses of quaternions. Space–time codes for wireless channels are one. Rotations in computer graphics and in the attitude control of aircraft and spacecraft, where they avoid "gimbal lock", are another. Lorentz transformations in physics are the third.

## Where the claims go beyond the evidence

**Nothing to test.** It is a mathematics text, with proofs and not empirical claims. The author's own errata list, which the post-publication version includes, corrects the printed edition.

## Use in this repo

**No bearing.** None of its theory touches the project's markets, metrics or portfolios. The issue asked whether quaternions appear in quantitative finance or in learning on time series. Quaternion-valued neural networks exist, for signals with three or four related channels, such as colour images, 3D motion and audio. Their use on financial series is rare, and the project has no multi-channel signal of that kind. Quaternions also represent 3D rotations, but a portfolio's weights and factor rotations live in more dimensions, where the ordinary matrix methods of `sharpe_test.py` and `independence.py` already apply. So nothing carries over.
