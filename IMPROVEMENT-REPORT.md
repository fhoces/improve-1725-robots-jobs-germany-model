# Improvement report: Technological Unemployment Revisited, without Maple and Stata

| | |
|---|---|
| Study | Technological Unemployment Revisited: Automation in a Search and Matching Framework |
| Authors | Dario Cords and Klaus Prettner, 2022 |
| Version used | Text: GLO Discussion Paper 308 (2019), https://hdl.handle.net/10419/191611. Code and data: supplementary data of the article in Oxford Economic Papers 74(1), https://doi.org/10.1093/oep/gpab022. The article itself was not read (paywall) |
| Census score before | 3 of 6: code and data published, licensed software needed (Maple; Stata for the targets) |
| Census score after | 6 of 6: the main result runs again with free software, and the targets that the authors made from data are computed again from the raw files; marks "our translation; our code for the model; replacement ratios and other parameters as printed" |
| Date | 25 December 2026 |
| Done by | Claude Opus 5.6 (code, checks, this report), under the census project's improvement protocol |
| Cost | 4.95 dollars at API list prices: 2.54 for the searches, the code and its checks and 2.41 for the second check and this repository |

## 1. Summary
The authors solve their model in Maple and prepare its targets in Stata. Both need a paid licence. This work writes the model in Python from
the equations of the paper, and translates the Stata code. The main result comes out as the authors stored it.

| One more robot per thousand workers, Germany | This work | Stored by the authors | Printed (2019) |
|---|---|---|---|
| Low-skilled manufacturing jobs lost per robot | 1.66607 | 1.666073 | 1.66 |
| High-skilled manufacturing jobs created per robot | 3.42122 | 3.421219 | 3.42 |
| Change in low-skilled employment, points of the population | -0.03290538 | -0.03290539 | -0.033 |
| Change in high-skilled employment, points of the population | 0.06757001 | 0.06757000 | 0.068 |

## 2. What the authors published
A working paper of 2019 and the article of 2022. The article has a supplementary file. It holds Maple worksheets for Germany, Austria,
Australia and the United States, Stata do-files, raw Eurostat files, a workbook with vacancy tables of the Institute for Employment Research
(IAB), and an online appendix with derivations. It has no readme. Searches by title on GitHub, Zenodo and Harvard Dataverse in December
2026 gave no other copy and no version in other software. The authors' own web pages were not opened.

## 3. What was improved
- `code/targets.py`: the targets for 2011 to 2015 from the raw files. It translates four Stata do-files (a fifth is a second copy of one of
  them) and the formulas of the vacancy workbook.
- `code/model.py`: the model, equation by equation. It solves seven equations for seven parameters, then the steady state for 7.6 and
  for 8.6 robots per thousand workers.
- `code/run_all.py`: one command for everything, with the checks.
- `code/check_eurostat_today.py`: optional. It compares the shipped Eurostat cells with what Eurostat serves today.
- `out/equations.tsv`: each equation of the paper beside its place in the worksheets.

In the authors' package the numbers go from Stata to the workbook and to the worksheets by hand. Here one command does the whole way.

## 4. How it was checked
The checks were run by the agent that wrote the code. A second agent then wrote its own version from the paper before it read this code, and
got the same pair (1.66607 and 3.42122). The match rule was set before the first run: both numbers of the pair round to 1.66 or
1.67 and to 3.42, and both changes agree with the stored values at four digits.

- **Match rule: met.** See the table above.
- **Stored solution in our equations, before any solving: passed.** All seven equations hold to 0.0000000005. The stored
  steady states for 7.6 and 8.6 robots also solve our equations.
- **Our seven parameters against the stored ones: passed.** They agree to six digits or more. So do employment, unemployment, wages and
  output before and after.
- **Targets from the raw files: five of eight numbers agree within the tolerance set before the run, and three miss it.** The tolerance was half a
  unit of the last digit that the authors typed. The two ratios of vacancies to unemployment and the manufacturing share miss it, by 2 to 4 parts
  in 100 million. After the first run we added a second look at these three. The code keeps numbers in single precision, as Stata does. In the
  double precision of the workbook the two ratios agree. The manufacturing share is the same number as the authors' once both are in single
  precision. The three stay reported as missed. The main run was not changed, and the pair does not move at five decimals.
- **One solution: passed.** Five starting points for the parameters end at the same solution, and so do 16 for each steady state.
  The seven equations can also be solved one after the other, with no solver. This gives the same parameters. The second agent searched
  a wide range of labor market tightness for each steady state and found one solution.
- **Tests that must fail: all 12 are caught.** Examples: a stored parameter raised by 0.1 percent, the two skills swapped, no change at all.
  The second agent planted 14 other errors, one at a time: 13 in the code and one wrong cell in the raw unemployment file. All were caught.
- **Eurostat today: the same.** All 85 cells behind the targets are equal to what Eurostat served on 25 December 2026.
- **Repeat from a fresh copy: identical.**

The targets printed in the working paper of 2019 differ from those of the package in three rows. A side run with the printed ones gives 1.63 and 3.41.

### Where each input of the main run comes from

| Input | Source here |
|---|---|
| Return to skill; two unemployment rates; labor force by skill; manufacturing share | Computed from the raw Eurostat files |
| Two ratios of vacancies to unemployment | Computed from the IAB vacancy tables in the workbook and the Eurostat files |
| Two replacement ratios (0.71) | From another study (Hall and Milgrom, 2008), as printed in Table 2. The authors also use them as targets |
| Ten parameters of Table 1 | From other studies or set to 1, as printed |
| Seven parameters of Table 3 | Solved here |

No number that the authors stored enters the main run.

## 5. What it does not do
- It covers Germany only. The other three countries and the variant where workers choose their skill are not rebuilt.
- It does not check the numbers taken from other studies: the replacement ratios of 0.71, the share of low-skilled workers, the
  number of robots and the parameters of Table 1.
- It does not compare the vacancy tables with the institute's own files. They are used as they stand in the authors' workbook.
- The article of 2022 was not read. The printed numbers here are those of the working paper of 2019.
- It says nothing on whether the model is a good description of the German labor market.

## 6. Choices the paper does not state
The full list is in `out/choices.tsv`. The ones that matter most:
- **Unit of robots.** Robots enter as 7.6 per thousand workers beside employment as a share of the population, as in the worksheets.
- **Points of the population.** The change in each skill's employment is measured against the whole population, not against the skill group.
- **From points to jobs.** The change in points is multiplied by 10 and divided by the manufacturing share (0.1975).
- **Low-skilled mean.** The unemployment rate and the income of the low-skilled are plain means of two education groups, not weighted by size.
- **Replacement ratio.** It is the flow income of the unemployed over the wage.
- **Solver.** The worksheets call Maple's solver with no starting point. We use scipy.

## 7. How to get the data
The repository holds no data. The supplementary file of the article is on the journal's page (link above). Five files are needed.
`inputs/SOURCES.tsv` gives their place in the package and their checksums. Eurostat serves the four tables free of charge (codes lfsa_urgaed,
lfsa_pgaed, ilc_di08, lfsq_egan2). The model parameters are in `code/parameters_from_paper.csv`, each with its table and page.
For the checks, fill `code/stored_values_template.csv` with the authors' stored values and save it as `stored_values.csv` in the inputs folder.

## 8. How to run it
Python 3.11 with numpy 1.26, scipy 1.13 and openpyxl. It takes a few seconds. From the folder `improved/`:

    python3 code/run_all.py <inputs folder>

Results go to `out/`. Without `stored_values.csv` the main result is computed and the checks are skipped, with a message.

## 9. Files
None of the authors' files is included. `code/`: the programs, the printed parameters and the template. `inputs/SOURCES.tsv`: the list of files
to fetch. `out/`: targets, parameters, steady states, main result, side runs, checks, choices and equations. `log/frozen.txt`: the match rule and
the tests as set before the first run, with a dated note on what was added after it. `test/first_check.py`: the stored solution in our equations.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 6 of 6, does not change.
