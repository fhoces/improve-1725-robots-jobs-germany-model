# Improvement of "Technological Unemployment Revisited: Automation in a Search and Matching Framework" (Cords and Prettner)

Oxford Economic Papers 74(1), 2022. The text used here is the working paper, GLO Discussion Paper 308 (2019). The article of 2022 was not read.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. The authors solve their model in
Maple and prepare its targets in Stata. Both need a paid licence. This work writes the model for Germany in Python and computes the targets again
from the raw files. One more robot per thousand workers costs 1.67 low-skilled manufacturing jobs per robot (printed as 1.66) and creates 3.42 high-skilled ones, as
in the authors' files. Everything is in `improved/`. It holds none of the authors' files.

## Where to get the original materials

- **The working paper** (free): https://hdl.handle.net/10419/191611.
- **The article**: https://doi.org/10.1093/oep/gpab022 (paywall).
- **The authors' code and data**: the supplementary data on the page of the article, `gpab022_supplementary_data.zip`. Inside it is
  `Supplementary Material.7z`, which `bsdtar -xf` or 7-Zip can open.
- **Eurostat** serves the same four tables free of charge: lfsa_urgaed, lfsa_pgaed, ilc_di08 and lfsq_egan2.

The five files needed, with their place in the package and their checksums: `improved/inputs/SOURCES.tsv`.

## Running

Put the five files in one folder. Then, from the folder `improved/`:

    pip install -r requirements.txt
    python3 code/run_all.py <the folder with the five files>

It takes a few seconds. For the comparison with the authors' numbers, fill `code/stored_values_template.csv` from their worksheets and save it as
`stored_values.csv` in the same folder. Without it the main result is computed and the checks are skipped. Three targets are listed as missed at the
last digit, as the report explains. The result of every check is in `improved/out/checks.txt`.
