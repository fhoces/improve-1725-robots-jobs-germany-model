"""Block 1. The targets of the model for Germany, 2011 to 2015, from the raw files.

Our translation of four Stata do-files of the authors and of the sheet "Calculation" of their workbook Germany.xlsx.
Stata keeps a new variable in single precision unless told otherwise; f32() does the same.
"""
import csv
import os
import numpy as np

GERMANY = "Germany (until 1990 former territory of the FRG)"
LOW = ("Less than primary, primary and lower secondary education (levels 0-2)",
       "Upper secondary and post-secondary non-tertiary education (levels 3 and 4)")
HIGH = "Tertiary education (levels 5-8)"
YEARS = ("2011", "2012", "2013", "2014", "2015")


def f32(v):
    return float(np.float32(v))


def number(text):
    """destring, force ignore(", "): commas and blanks go; what is still no number is missing (None)."""
    t = text.replace(",", "").replace(" ", "")
    try:
        return float(t)
    except ValueError:
        return None


def rows(folder, name):
    path = os.path.join(folder, name)
    if not os.path.exists(path):
        raise SystemExit(f"STOP: input file missing: {name}. See inputs/SOURCES.tsv for where to get it.")
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
        out = [{k.lower(): v for k, v in r.items()} for r in csv.DictReader(f)]
    out = [r for r in out if r["geo"] == GERMANY and r["sex"] == "Total"]
    if not out:
        raise SystemExit(f"STOP: no rows for Germany in {name}")
    return out


def stata_mean(values):
    v = [x for x in values if x is not None]
    return f32(sum(v) / len(v))


def low_then_high(data):
    """The step shared by the do-files on unemployment and on income.

    data: rows of the chosen years, in the order of the file. The low-skilled value of a year is the plain mean of the
    two lower education groups. As in the do-files it is read from the row above, so a year gives one low-skilled row
    (the second of the two groups) and one high-skilled row. Returns (year, 'low' or 'high', value) in order.
    """
    mean_low = {}
    for y in {r["time"] for r in data}:
        mean_low[y] = stata_mean([number(r["value"]) for r in data if r["time"] == y and r["isced11"] in LOW])
    out = []
    for i, r in enumerate(data):
        if r["isced11"] == HIGH:
            v = number(r["value"])
            if v is not None:
                out.append((r["time"], "high", f32(v)))
        elif r["isced11"] in LOW and i > 0 and data[i - 1]["isced11"] in LOW:
            out.append((r["time"], "low", mean_low[data[i - 1]["time"]]))
    return out


def unemployment(folder):
    data = [r for r in rows(folder, "lfsa_urgaed_1_Data.csv") if r["time"] in YEARS]
    both = low_then_high(data)
    return (stata_mean([v for _, s, v in both if s == "low"]), stata_mean([v for _, s, v in both if s == "high"]))


def return_to_skill(folder):
    data = [r for r in rows(folder, "ilc_di08_1_Data.csv")
            if r["time"] in YEARS and r["indic_il"] != "Median equivalised net income"]
    both = low_then_high(data)
    premium = []
    for i, (year, _, value) in enumerate(both):          # value over the value of the row above, inside a year
        if i > 0 and both[i - 1][0] == year:
            premium.append(f32(value / both[i - 1][2]))
    return stata_mean(premium)


def labor_force(folder):
    data = [r for r in rows(folder, "lfsa_pgaed_1_Data.csv") if r["time"] in YEARS]
    low = f32(sum(number(r["value"]) or 0 for r in data if r["isced11"] in LOW))
    high = f32(sum(number(r["value"]) or 0 for r in data if r["isced11"] == HIGH))
    return f32(low / 5), f32(high / 5)


def manufacturing_share(folder):
    data = rows(folder, "lfsq_egan2_1_Data.csv")
    total = stata_mean([number(r["value"]) for r in data if r["nace_r2"] == "Total - all NACE activities"])
    manuf = stata_mean([number(r["value"]) for r in data if r["nace_r2"] == "Manufacturing"])
    return f32(manuf / total)


def vacancies(folder):
    """Vacancies in thousands by skill: the mean of 20 quarters (table 1) times the mean share by education (table 6)."""
    import warnings
    import openpyxl
    path = os.path.join(folder, "Germany.xlsx")
    if not os.path.exists(path):
        raise SystemExit("STOP: input file missing: Germany.xlsx. See inputs/SOURCES.tsv for where to get it.")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        book = openpyxl.load_workbook(path, data_only=True)
    years = {int(y) for y in YEARS}
    count = [r[2] for r in book["1"].iter_rows(values_only=True) if r[0] in years and r[1] in (1, 2, 3, 4)]
    share = [r[1:4] for r in book["6"].iter_rows(values_only=True) if r[0] in years]
    if len(count) != 20 or len(share) != 5:
        raise SystemExit("STOP: the vacancy tables do not hold 20 quarters and 5 years")
    mean = sum(count) / 20
    low = sum(a + b for a, b, _ in share) / 5            # no vocational degree, and vocational degree
    return mean * low / 100, mean * (100 - low) / 100    # the rest is high-skilled, as in the workbook


def compute(folder):
    u_low, u_high = unemployment(folder)
    force_low, force_high = labor_force(folder)
    vac_low, vac_high = vacancies(folder)
    ul, uh = u_low / 100, u_high / 100
    return {"k": return_to_skill(folder), "ul": ul, "uh": uh,
            "theta_l": vac_low / (ul * force_low), "theta_h": vac_high / (uh * force_high),
            "labor_force_l": force_low, "labor_force_h": force_high, "share": manufacturing_share(folder)}
