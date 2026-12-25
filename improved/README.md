# Robots, jobs and skills in Germany, in Python

The report is [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

    python3 code/run_all.py <inputs folder> [<output folder>]     # targets, calibration, main result, checks
    python3 code/check_eurostat_today.py <inputs folder>          # optional, needs the internet
    python3 test/first_check.py code <inputs folder>              # the stored solution in our equations, needs stored_values.csv

- `code/targets.py`: the targets from the raw files. `code/model.py`: the model. `code/run_all.py`: everything, with the checks.
- `code/parameters_from_paper.csv`: the printed parameters, with table and page.
- `out/choices.tsv`: every choice. `out/equations.tsv`: each equation and its place in the paper.
- `log/frozen.txt`: the match rule, set before the first run.
