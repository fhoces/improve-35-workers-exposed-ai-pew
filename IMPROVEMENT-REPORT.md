# Improvement report: US workers' exposure to AI, and what they expect from it

| | |
|---|---|
| Study | Which U.S. Workers Are More Exposed to AI on Their Jobs? |
| Authors | Pew Research Center, 2023 |
| Version used | Report of 26 July 2023, corrected edition of 26 October 2023 (PDF, 50 pages), https://www.pewresearch.org/social-trends/2023/07/26/which-u-s-workers-are-more-exposed-to-ai-on-their-jobs/ |
| Census score before | 3 of 6: code not published (scored on the survey result; the headline alone was at 3) |
| Census score after | 6 of 6: both numbers are computed again and match (filed at 5 on 25 December 2026; the project lead ruled the same day: "7"); mark "our code; the authors' list of activities as printed; the Census Bureau's occupation list in place of the BLS crosswalk; the survey house's weights as shipped" |
| Date | 25 December 2026 |
| Done by | Claude Opus 5.6, under the census project's improvement protocol |
| Cost | 4.34 dollars at API list prices: 2.24 for the searches, the code and its checks and 2.10 for the second check and this repository |

## 1. Summary
The authors published their method, a list of rated work activities and the survey file, but no code. This repository adds code for the headline (the share of US
workers in the jobs most exposed to AI) and for the survey result (what workers in information and technology expect from AI). The headline comes out at 18.62
percent against the printed 19, and the survey result at 31.93 and 10.86 percent against the printed 32 and 11.
The headline uses another occupation list than the authors' crosswalk and takes their judgment of each activity as printed, and the survey shares use weights that
come ready-made in the file. It was first filed at level 5 for these reasons. The project lead ruled on 25 December 2026 that the printed list of activities and the
stand-in occupation list count as inputs for level 6 ("7" on the scale of 1 to 7 then in use), so the study is at level 6 after improvement.

## 2. What the authors published
- The report, with a full method statement (PDF pages 26 to 32) and the three lists of work activities with high, medium and low exposure (pages 27 and 28).
- The data of the survey, American Trends Panel Wave 119, behind a free account. It holds the answers, the weights and notes. It has no code for this report.
- No code, and no table of exposure by occupation beyond 60 example occupations (pages 44 to 46).
- Places searched in November 2026: the report's pages, the GitHub organization of Pew Research Center (99 repositories), GitHub, Zenodo, Harvard Dataverse, Hugging Face,
  OSF and the web. Searched again on 25 December 2026: GitHub and DataCite. No package was found.

## 3. What was improved
- **The survey result** (`code/survey.py`). Weighted shares of employed adults by industry, from the survey file.
- **The headline** (`code/headline.py`). Four steps, as the report describes them. Importance ratings of 41 work activities (O*NET 27.3) are averaged within the authors'
  three groups. Detailed occupations are combined into the occupations of the Current Population Survey. These are ranked by the relative importance of high-exposure
  activities, and the top quarter is "most exposed". The twelve monthly survey files of 2022 then give the share of workers in them.
- **One command** (`code/run_all.py`) runs both and writes each number beside the printed one. The lists of activities are read from the authors' PDF. They are not in our code.

## 4. How it was checked
All choices were written down before any result was computed. The list is kept by the census project, and `out/choices.tsv` has the same choices. The full list of checks is in `out/checks.txt`.

| Check | Ours | Printed |
|---|---|---|
| Survey: AI will help more than hurt, information and technology (pages 18 and 19) | 31.93 | 32 |
| Survey: AI will hurt more than help | 10.86 | 11 |
| Survey: shares for ten industries that round to the printed number (page 19) | 40 | 40 |
| Employed adults in the survey file | 6,497 | 6,497 |
| Headline: share of workers in the most exposed jobs (page 6) | 18.62 | 19 |
| Share in the least exposed jobs (page 6) | 22.68 | 23 |
| Men and women in the most exposed jobs, millions (page 15) | 13.26 and 14.90 | nearly 13 and 14.6 |
| Ratings of mechanical drafters: low, medium, high (page 29) | 2.16, 2.88, 3.28 | 2.16, 2.88, 3.28 |
| Shares by sex, race, birthplace and education that round to the printed number (pages 6 and 13) | 23 | 26 |
| Example occupations in the right group (pages 44 and 46) | 40 | 40 |

What fell short:
- We rank 498 occupations with 151.3 million workers. The report has 485 with 148 million. The groups therefore have 125 and 124 occupations, against 122 and 121.
- Three of the 26 shares by group round to another number. All three are shares in the least exposed jobs. The largest distance is 0.80 points.
- The headline alone does not show that the method is right. If the ratings are summed in each group, and not averaged as the report says, the headline is 19.00. That
  variant fails elsewhere: only 10 of the 26 shares by group match, and 15.45 million men are in the most exposed jobs, against nearly 13 million in the report.
- With 13 occupations left out at random, so that 485 remain, the headline lies between 17.7 and 19.9 in 95 percent of draws, and rounds to 19 in 69 percent. The match is
  not a proof that the same occupations were used. The matching shares by group, and the numbers of men and women, are the stronger evidence. The 40 example
  occupations do not tell the two variants apart.

Tests that must fail do fail. With the low-exposure list in place of the high one the headline is 23.10, and with the high and medium lists exchanged it is 28.70. A random
choice of 125 occupations gives a share that rounds to 19 in 2.9 percent of draws. Another question of the survey, or another industry, does not give 32 and 11. Tests on
made-up data are in `test/`. The run was repeated from a clean copy with the same result.

**Second check (25 December 2026).** A second agent wrote its own code from the report and the inputs, before it opened this one. It got the same numbers: 31.93, 10.86,
18.62 and 22.68, with 498 occupations and 151.3 million workers. No main number moved. Changes after the check:
- The level went from 6, as first proposed, to 5. The project lead then set it at 6 (see the summary).
- The wrong variant above was added to the code.
- Printed chart numbers were taken out of the output files.
- Two readings of printed targets had been corrected during the build: the row by education on page 6, and two spellings of example occupations. Both agree with the page.

Two more runs of the second check looked at the extra occupations. They are not in the code. With the 13 smallest occupations left out, so that 485 remain, the headline is
18.59. With a stricter reading of the Census Bureau's list, in which a combined code takes only the detailed occupations of that same code, 495 occupations remain and it is 18.66.

## 5. What it does not do
- It does not judge the authors' classification of activities. The three groups rest on "the collective judgment of Center analysts" (page 27) and are taken as printed.
- It does not compute wages, skills, or the exposure of industries.
- It does not rebuild the survey's weights. They come with the file.
- The row "All workers" of the chart on page 19 equals our shares for all adults in the survey (16.2, 30.5, 15.2 and 37.6). Our shares for employed adults are 18.8, 33.6,
  16.7 and 30.6. The ten rows by industry match for employed adults.

## 6. Choices the paper does not state
All are in `out/choices.tsv`. The ones that matter:
- **Crosswalk.** The report used a crosswalk of the Bureau of Labor Statistics, whose site refuses automated downloads. We used the list of occupation codes in the Census
  Bureau's record layout of the same survey. This may explain the 13 extra occupations. We could not check it.
- **Employment weights** for combining detailed occupations: the national table of May 2022 of the Bureau of Labor Statistics. Simple means give 18.64.
- **Weight of the population survey**: the final person weight. The composite weight gives 18.63.
- **Base**: workers in the ranked occupations, not all employed people. The report does not say which. Its own numbers do: 13 and 14.6 million over 148 million (page 31) is
  18.6 percent, and over 158 million it is 17.5. With all employed people as the base our share is 17.73, which rounds to 18.
- **The cut**: a quarter of the occupations, rounded up. One occupation fewer gives 18.59, one more 18.72.

## 7. How to get the data
The repository holds no data. Addresses and SHA-256 sums are in `inputs/SOURCES.tsv`.
- Survey: https://www.pewresearch.org/dataset/american-trends-panel-wave-119/. It needs a free Pew Research Center account and acceptance of the terms of use.
- O*NET 27.3, text files: https://www.onetcenter.org/dl_files/database/db_27_3_text.zip.
- Current Population Survey, twelve monthly public files of 2022 and their record layout: www2.census.gov, no account.
- Employment by occupation, May 2022: https://www.bls.gov/oes/special-requests/oesm22nat.zip, by hand in a browser. The site refuses automated downloads. Our copy of the
  file came with the public replication package of another study, "The Simple Macroeconomics of AI" (Daron Acemoglu). We did not compare it with a fresh copy from the
  Bureau. Without this file, simple means give 18.64.
- The report's PDF, for the lists of activities and the printed numbers.
- The numbers of the chart on page 19 are drawn and not text. We typed them by eye for one check and do not pass them on. To repeat that check, type them in
  `inputs/printed/page19.tsv` with the columns `industry_code` (the code in the survey file, or `all`), `help`, `equal`, `hurt` and `not_sure`. Without the file the check is skipped.

## 8. How to run it
From the folder `improved/`, with Python 3.11 with the packages of `requirements.txt`.

    python3 code/run_all.py <inputs folder>     # about one to two minutes
    python3 test/run_test.py                    # made-up data, no download needed

## 9. Files
All in `improved/`.
- `code/`: the three scripts. `test/`: tests on made-up data.
- `inputs/SOURCES.tsv`: every input with its address, date and sum.
- `out/`: checks, choices, shares by group, and our exposure measure for 498 occupations.
- There is no `original/` folder. The authors' materials are linked, not copied.
