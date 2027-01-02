# Do thematic fund holdings foretell what a firm says later? (#5258)

He, Hsu, Tamoni and Zhang ([review](../literature/ai-rank-score.md)) give each stock a vector from the funds that hold it. They find that a stock near the AI funds' holdings later discloses an AI role, even when no AI fund owns it. This study repeats the disclosure test with public SEC files only, on AI and on clean energy. It reads no return, so it says nothing about the paper's return premium.

## Findings

**Co-holding adds nothing to the 10-K.** For firms that no theme fund holds, text and industry rank later disclosers with an AUC of 0.846 (AI) and 0.849 (clean energy). With co-holding the AUC is 0.843 in both.

**The text does the work.** It adds 0.100 to the AUC of industry and size for AI, and 0.150 for clean energy.

**The co-holding score isn't broken.** It ranks the theme's own holdings above other stocks with an AUC from 0.89 to 0.98. It knows what the funds own, but not who will disclose next.

**Public data can support the test from 2020.** At least 99.8% of the market fund's value links to a company. Names, closures and filing dates are all public. The labels are the weak part: a reading of 60 disclosures found that 60% (AI) and 73% (clean energy) were real supply roles.

## The gains

AUC gains for first disclosures within two years, averaged over the cohorts of 2022, 2023 and 2024. The interval comes from 2,000 bootstrap draws of companies. It doesn't include the chance in the training cohorts.

| Gain | AI | Clean energy |
| --- | ---: | ---: |
| Text, over industry and size | 0.100 (0.079 to 0.124) | 0.150 (0.094 to 0.213) |
| Co-holding, over industry and size | -0.002 (-0.009 to 0.004) | -0.009 (-0.030 to 0.013) |
| **Co-holding, over industry, size and text** | **-0.003 (-0.005 to 0.000)** | **-0.007 (-0.017 to 0.002)** |
| The same, without Nvidia, Microsoft and Broadcom | -0.001 (-0.002 to 0.001) | -0.006 (-0.017 to 0.003) |
| The same, only firms that some fund holds | -0.001 (-0.003 to 0.001) | -0.008 (-0.020 to 0.004) |
| The same, five role sentences and not two | 0.016 (0.009 to 0.024) | 0.001 (-0.017 to 0.024) |
| Membership, over text, all firms | 0.001 (-0.002 to 0.004) | 0.001 (0.000 to 0.001) |
| Co-holding, over text and membership, all firms | -0.009 (-0.013 to -0.005) | -0.005 (-0.017 to 0.008) |

- **Shuffled holdings do as well.** The shuffle swaps each fund's stocks within one industry and a similar size, 200 times. Real holdings beat almost none of the shuffles: p is 1.00 for AI and 1.00 for clean energy.
- **One gain is above zero.** With five role sentences, co-holding adds 0.016 for AI. Shuffled holdings add 0.012 on average, so most of it is industry and size. The rest is small (p = 0.005), and it is one of many comparisons. Its first training cohort has 6 such firms. Clean energy doesn't repeat it.
- **Two rows came later.** The row for firms in a fund, and the shuffles of the five-sentence outcome, were added after the first scores.

Each test alone, for firms that no theme fund holds:

| Theme | Cohort | Firms | First roles | AUC with text | AUC with text and co-holding | Log loss with text | Log loss with both |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AI | 2022 | 3,228 | 137 | 0.859 | 0.857 | 0.150 | 0.150 |
| AI | 2023 | 2,928 | 177 | 0.838 | 0.831 | 0.198 | 0.200 |
| AI | 2024 | 2,691 | 209 | 0.841 | 0.841 | 0.231 | 0.231 |
| Clean energy | 2022 | 3,324 | 43 | 0.849 | 0.855 | 0.058 | 0.059 |
| Clean energy | 2023 | 3,063 | 30 | 0.844 | 0.832 | 0.055 | 0.055 |
| Clean energy | 2024 | 2,897 | 25 | 0.855 | 0.841 | 0.048 | 0.049 |

## What is public, and when

- **Delay.** A report comes out a median of 58 days after its date, and 4% take over 60. In 25 EDGAR headers, no acceptance time was later than the filing date. So a cut at the filing date reads nothing early.
- **Start.** The data sets begin in late 2019, with 618 exchange-traded funds (ETFs) in the first quarter and 1,900 in the next. The paper starts in 2012 and 2018.
- **Names.** 1,331 of 6,532 ETFs changed their reported name at least once. Each report holds the name of its own time, so the theme rule reads that one.
- **Closures.** 1,096 ETFs had filed nothing since January 2026. Only 217 of them marked a report as their last. Their old reports stay in the files, so a closed fund isn't lost.
- **Assets.** Each report has the fund's net assets.
- **Identifiers.** The SEC's fails-to-deliver files give a CUSIP's ticker by date. The ticker in a filing's XBRL file name gives the company. CRSP isn't available here, so the yardstick is Vanguard's total-market fund.

| Cohort | ETFs | Companies | Value linked | AI funds | Stocks they hold | Clean energy funds | Stocks they hold | Companies in no focused fund |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2020 | 2,249 | 3,482 | 99.81% | 7 | 143 | 9 | 78 | 913 |
| 2021 | 2,542 | 3,925 | 99.84% | 7 | 156 | 13 | 105 | 1,038 |
| 2022 | 2,913 | 3,977 | 99.87% | 9 | 189 | 19 | 139 | 1,111 |
| 2023 | 3,224 | 3,736 | 99.92% | 12 | 204 | 18 | 132 | 1,067 |
| 2024 | 3,666 | 3,565 | 99.95% | 19 | 244 | 18 | 137 | 904 |

**Firms lost.** In each cohort, 196 to 342 companies had no earlier 10-K with an Item 1 that the splitter found. Another 70 to 162 had none in the next two years. Some of those were bought or failed, so the result covers firms that went on filing.

## Crowding, apart from returns

Overlap is the mean share of weight that two funds of a theme have in common. The shuffle is the same as above.

| Cohort | AI overlap | Shuffled | Clean energy overlap | Shuffled |
| --- | ---: | ---: | ---: | ---: |
| 2020 | 0.18 | 0.04 | 0.37 | 0.05 |
| 2021 | 0.14 | 0.04 | 0.33 | 0.05 |
| 2022 | 0.17 | 0.04 | 0.29 | 0.05 |
| 2023 | 0.19 | 0.05 | 0.27 | 0.04 |
| 2024 | 0.25 | 0.06 | 0.25 | 0.04 |

Two AI funds share about four times as much weight as industry and size explain. Two clean energy funds share six to eight times as much. AI funds have grown more alike since 2021, while their number rose from 7 to 19. This measures common ownership within the funds only, and not their share of a company.

## The method

The plan on #5258 fixed the rules before any score. `scripts/fund_theme_rules.py` holds them.

- **Cohorts.** 31 December of 2020 to 2024. Each reads only what was filed by that day.
- **Theme funds** are ETFs whose own name states the theme. Leveraged, income and bond funds are out, and so are funds that a model runs.
- **The outcome** is a first 10-K within two years whose Item 1 has two sentences that say the firm supplies the theme. A firm with such a 10-K before the cohort is out.
- **Co-holding.** Each stock gets 32 numbers from a singular value decomposition of the active weights in 355 to 526 focused ETFs. The score is its likeness to the theme's funds, weighted by assets.
- **Text.** The last 10-K's count of theme words, its length, and its likeness to the 10-Ks of the firms that the theme's funds hold.
- **Models.** Logistic regressions, fitted only on cohorts whose two years were over by the test's day.

## Limits

- **The labels are noisy.** The rule also catches firms that only use AI, and it once took an autoinjector ("AI") for artificial intelligence. Among 60 firms with no role by the rule, 10 had one on reading. One agent read the labels, and knew what the rule said. Noise like this hides small gains. The [labels](fund-theme-disclosure-labels.jsonl) are kept.
- **This isn't the paper's model.** The paper uses a neural model, more funds, more inputs, a longer history and language-model labels. It controls for industry, and not for the text of the last 10-K. So this study doesn't refute its estimate of 1.17 percentage points.
- **The tests overlap.** The three windows share years, and all sit in the AI boom. Clean energy has only 25 to 43 first roles a test.

## Run it again

The results are in [`fund-theme-disclosure.jsonl`](fund-theme-disclosure.jsonl). `scripts/fund_theme_data.py` and `scripts/fund_theme_study.py` list their steps. The SEC's files take about 15 GB, and the 10-Ks about 80 minutes at the SEC's request limit.
