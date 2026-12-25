# Which U.S. Workers Are More Exposed to AI on Their Jobs? (Pew Research Center, 2023): code written from the report

What was done and how it was checked: [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/run_all.py`: runs both parts and writes `out/`.
- `code/survey.py`: weighted shares of the survey answers by industry. It writes shares only.
- `code/headline.py`: importance ratings, occupations, ranking and shares of workers. The lists of activities are read from the report's PDF.
- `test/run_test.py`: made-up data with known answers.
- `out/checks.txt`: every check. `out/choices.tsv`: every choice with its place in the report.
- `out/survey_shares.tsv` and `out/headline_groups.tsv`: our shares, with passed or failed against the printed number.
- `out/occupations.tsv`: our exposure measure for 498 occupations.

## Input layout

    inputs/survey/W119_Dec22.zip
    inputs/report/report.pdf
    inputs/onet/db_27_3_text.zip
    inputs/cps/jan22pub.dat.gz ... dec22pub.dat.gz
    inputs/cps/2022_Basic_CPS_Public_Use_Record_Layout_plus_IO_Code_list.txt
    inputs/bls/national_M2022_dl.xlsx
    inputs/printed/page19.tsv      (optional, typed by the reader, see section 7 of the report)
