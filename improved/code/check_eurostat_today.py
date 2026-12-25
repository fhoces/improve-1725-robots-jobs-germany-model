"""Optional, needs the internet: are the four Eurostat files in the package still what Eurostat serves?

Usage: python3 code/check_eurostat_today.py <inputs folder>. Asks Eurostat's free public service four questions and
compares the cells that enter the targets. Prints counts, writes nothing.
"""
import json
import os
import sys
import urllib.request
sys.dont_write_bytecode = True
import targets as b

URL = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
EDU = dict(zip(("ED0-2", "ED3_4", "ED5-8"), (*b.LOW, b.HIGH)))
NACE = {"TOTAL": "Total - all NACE activities", "C": "Manufacturing"}
ASK = [("lfsa_urgaed_1_Data.csv", "lfsa_urgaed", "&age=Y15-64", "isced11", EDU, ""),
       ("lfsa_pgaed_1_Data.csv", "lfsa_pgaed", "&age=Y15-64", "isced11", EDU, ""),
       ("ilc_di08_1_Data.csv", "ilc_di08", "&age=Y18-64&unit=EUR&statinfo=MEAN_EI", "isced11", EDU, ""),
       ("lfsq_egan2_1_Data.csv", "lfsq_egan2", "&age=Y15-64", "nace_r2", NACE, "-Q4")]
bad = 0
for name, code, extra, dim, groups, end in ASK:
    ask = f"{URL}{code}?geo=DE&sex=T{extra}&sinceTimePeriod=2011&untilTimePeriod=2015{end}" + "".join(f"&{dim}={g}" for g in groups)
    with urllib.request.urlopen(ask, timeout=60) as f:
        d = json.load(f)
    g_index, t_index = d["dimension"][dim]["category"]["index"], d["dimension"]["time"]["category"]["index"]
    if len(d["value"]) != len(g_index) * len(t_index):
        sys.exit(f"STOP: {code}: the answer has another shape than expected")
    ours = {(r["time"], r[dim]): b.number(r["value"]) for r in b.rows(sys.argv[1], name)
            if r.get("indic_il", "") != "Median equivalised net income"}
    same = sum(ours[(t.replace("-", ""), groups[g])] == d["value"][str(i * len(t_index) + j)]
               for g, i in g_index.items() for t, j in t_index.items())
    bad += same != len(d["value"])
    print(f"{code}: {same} of {len(d['value'])} cells equal (Eurostat's table last updated {d['updated'][:10]})")
sys.exit(1 if bad else 0)
