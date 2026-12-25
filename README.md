# Improvement of "Which U.S. Workers Are More Exposed to AI on Their Jobs?" (Pew Research Center, 2023)

Report of 26 July 2023, in its corrected edition of 26 October 2023.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the report
by the census project, for its headline (19 percent of US workers in the jobs most exposed to AI) and for one survey result (32 against 11 percent
of workers in information and technology expect AI to help rather than hurt them). Everything is in `improved/`. It holds none of the authors'
materials and no input data. Pew Research Center has not reviewed it and bears no responsibility for it.

## Where to get the original materials

- **The report**: https://www.pewresearch.org/social-trends/2023/07/26/which-u-s-workers-are-more-exposed-to-ai-on-their-jobs/ (page) and
  https://www.pewresearch.org/wp-content/uploads/sites/20/2023/07/st_2023.07.26_ai-and-jobs-1.pdf (PDF, needed by the code). The authors published no code.
- **The survey**, American Trends Panel Wave 119: https://www.pewresearch.org/dataset/american-trends-panel-wave-119/. It needs a free account and acceptance of the
  terms of use. The file may not be passed on, so it is not here.
- **O*NET 27.3** (public, CC BY 4.0): https://www.onetcenter.org/dl_files/database/db_27_3_text.zip.
- **Current Population Survey**, twelve monthly public files of 2022 and their record layout (public):
  https://www2.census.gov/programs-surveys/cps/datasets/2022/basic/.
- **Employment by occupation, May 2022**, Bureau of Labor Statistics (public, by hand in a browser):
  https://www.bls.gov/oes/special-requests/oesm22nat.zip. Section 7 of the report says where our copy came from.

## Running

Python 3.11. From `improved/`, with the files in `inputs/` as listed in `inputs/SOURCES.tsv`:

    pip install -r requirements.txt
    python3 code/run_all.py inputs     # both results and every check, one to two minutes
    python3 test/run_test.py           # made-up data, no download needed

`improved/out/occupations.tsv` is computed from O*NET 27.3 by the U.S. Department of Labor, Employment and Training Administration, used under CC BY 4.0
and modified by us (averages over groups of activities and over occupations).
