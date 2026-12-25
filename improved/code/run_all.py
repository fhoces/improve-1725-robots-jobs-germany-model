"""Robots, jobs and skills in Germany: targets, calibration, one more robot, checks.

Usage: python3 code/run_all.py <inputs folder> [<output folder>]
The inputs folder holds five raw files of the authors' package (inputs/SOURCES.tsv) and, for the checks only,
stored_values.csv, filled by the reader from the template in this folder.
"""
import csv
import os
import sys
from fractions import Fraction
sys.dont_write_bytecode = True
import numpy as np
import model
import targets as block1

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES7 = ("low-skill replacement ratio", "high-skill replacement ratio", "return to skill", "low-skill unemployment",
          "high-skill unemployment", "free entry, low-skilled", "free entry, high-skilled")
STARTS = [(0.5, 0.5, 0.5, 0.05, 0.05, 0.5, 0.5), (1, 1, 0.8, 0.02, 0.02, 1, 1), (0.1, 0.1, 0.9, 0.01, 0.1, 0.3, 0.3),
          (2, 2, 0.6, 0.1, 0.01, 0.8, 0.2), (0.3, 1.5, 0.7, 0.03, 0.03, 0.6, 0.9)]
THETA_STARTS = [(a, b) for a in (0.01, 0.1, 0.5, 2) for b in (0.01, 0.1, 0.5, 2)]


def table(path):
    with open(path, newline="") as f:
        return {r["name"]: r["value"].strip() for r in csv.DictReader(f)}


def last_digit(text):
    """Half a unit of the last digit of a number as it is written."""
    return 0.5 * 10.0 ** -len(text.split(".")[1]) if "." in text else 0.5


def significant(x, digits):
    """Half a unit of the given significant digit of x."""
    return 0.5 * 10.0 ** (np.floor(np.log10(abs(x))) + 1 - digits)


def gap(ours, theirs):
    """What checks.txt says about a comparison: the gap, never the authors' stored number itself."""
    a, b = ours.split(" and "), theirs.split(" and ")
    try:
        return "relative gap " + " and ".join(f"{abs(float(x) / float(y) - 1):.0e}" for x, y in zip(a, b))
    except (ValueError, ZeroDivisionError):
        return "expected: " + theirs


def rule(p, stored):
    """The match rule of log/frozen.txt. Returns the two parts."""
    pair_ok = round(-p["jobs_l"], 2) in (1.66, 1.67) and round(p["jobs_h"], 2) == 3.42
    change_ok = abs(p["change_l"] - stored["change_l"]) < 5e-6 and abs(p["change_h"] - stored["change_h"]) < 5e-6
    return pair_ok, change_ok


def main():
    if len(sys.argv) < 2 or not os.path.isdir(sys.argv[1]):
        raise SystemExit("STOP: give the inputs folder: python3 code/run_all.py <inputs folder> [<output folder>]")
    inputs = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(HERE), "out")
    os.makedirs(out, exist_ok=True)
    q = {k: float(Fraction(v)) for k, v in table(os.path.join(HERE, "parameters_from_paper.csv")).items()}

    # the main run: raw files, targets, parameters, pair. Nothing stored by the authors enters here.
    t = block1.compute(inputs)
    v = next((s for s in (model.calibrate(t, q, x) for x in STARTS) if s is not None), None)
    if v is None:
        raise SystemExit("STOP: the calibration was not solved from any starting point")
    p = model.pair(v, t["share"], q)

    def save(name, rows):
        with open(os.path.join(out, name), "w", newline="") as f:
            csv.writer(f, delimiter="\t").writerows(rows)
    save("targets.tsv", [("target", "value")] + [(k, f"{x:.10g}") for k, x in t.items()])
    save("parameters.tsv", [("parameter", "value")] + [(k, f"{x:.10g}") for k, x in zip(model.UNKNOWN, v)])
    save("equilibrium.tsv", [("variable", "robots_7.6", "robots_8.6")]
         + [(k, f"{p['before'][k]:.10g}", f"{p['after'][k]:.10g}") for k in p["before"]])
    save("main_result.tsv", [("quantity", "value")] + [(k, f"{p[k]:.8g}") for k in ("change_l", "change_h", "jobs_l", "jobs_h")])
    print("One more robot per thousand workers, Germany (from 7.6 to 8.6)")
    print(f"  low-skilled employment  {p['change_l']:+.6f} points   {p['jobs_l']:+.4f} manufacturing jobs per robot")
    print(f"  high-skilled employment {p['change_h']:+.6f} points   {p['jobs_h']:+.4f} manufacturing jobs per robot")

    # the checks
    path = os.path.join(inputs, "stored_values.csv")
    text = table(path) if os.path.exists(path) else {}
    if not text or any(x == "" for x in text.values()):
        print("The checks were not run: fill code/stored_values_template.csv and save it as stored_values.csv in the inputs folder.")
        return 0
    s = {k: float(x) for k, x in text.items()}
    lines, failed, missed = [], [], []

    def check(group, name, ours, theirs, ok):
        lines.append(f"{'passed' if ok else 'FAILED'}  {group}  {name}: {ours}, {gap(ours, theirs)}")
        if not ok:
            failed.append(name)

    for k in t:
        w = text["target_" + k]
        ok = abs(t[k] - s["target_" + k]) <= last_digit(w) * (1 + 1e-6)
        if ok or k not in ("theta_l", "theta_h", "share"):
            check("1 target", k, f"{t[k]:.10g}", w, ok)
        else:       # reported as a miss, then looked at again below (added after the first run); the main run is not changed
            lines.append(f"MISSED  1 target  {k}: {t[k]:.10g}, relative gap {abs(t[k] / s['target_' + k] - 1):.1e}")
            missed.append(k)
    # why three targets miss at the last digit: Stata's single precision, and the numbers retyped by hand in the workbook
    vac = block1.vacancies(inputs)
    for k, u, force, n in (("theta_l", "ul", "labor_force_l", vac[0]), ("theta_h", "uh", "labor_force_h", vac[1])):
        x, w = n / (round(t[u], 4) * round(t[force], 2)), text["target_" + k]
        check("1b in the arithmetic of the workbook", k, f"{x:.10g}", w, abs(x - s["target_" + k]) <= last_digit(w))
    check("1b as single-precision numbers", "share", f"{np.float32(t['share'])!s}", f"{np.float32(s['target_share'])!s}",
          np.float32(t["share"]) == np.float32(s["target_share"]))
    st = {k: s["target_" + k] for k in t}
    sv = np.array([s["param_" + k] for k in model.UNKNOWN])
    for n, x in zip(NAMES7, model.seven_residuals(sv, st, q)):
        check("2 stored solution in our equations", n, f"{x:.1e}", "0", abs(x) < 5e-7)
    for tag, P in (("before", q["P"]), ("after", q["P_after"])):
        e = model.entry_residuals(np.log([stored_theta(s["u" + i + "_" + tag], sv[m]) for i, m in (("l", 4), ("h", 3))]), sv, P, q)
        for n, x in zip(NAMES7[5:], e):
            check("2 stored equilibrium in our equations", f"{n}, {P} robots", f"{x:.1e}", "0", abs(x) < 5e-7)
    for k, x in zip(model.UNKNOWN, v):
        check("3 parameter", k, f"{x:.10g}", text["param_" + k], abs(x - s["param_" + k]) < significant(s["param_" + k], 6))
    for k in ("L", "H", "ul", "uh", "wl", "wh", "Y"):
        for tag in ("before", "after"):
            a = s[f"{k}_{tag}"]
            check("3 equilibrium", f"{k} {tag}", f"{p[tag][k]:.10g}", text[f"{k}_{tag}"], abs(p[tag][k] - a) < significant(a, 6))
    pair_ok, change_ok = rule(p, s)
    for k in ("change_l", "change_h"):
        check("4 RULE, four digits", k, f"{p[k]:.8f}", text[k], abs(p[k] - s[k]) < 5e-6)
    check("4 RULE, pair rounds to 1.66 or 1.67 and to 3.42", "jobs per robot", f"{p['jobs_l']:.5f} and {p['jobs_h']:.5f}",
          f"{text['jobs_l']} and {text['jobs_h']}", pair_ok)

    sols = [model.calibrate(t, q, x) for x in STARTS]
    got = [x for x in sols if x is not None]
    far = max(np.max(np.abs(x / v - 1)) for x in got)
    check("5 other starts, calibration", f"{len(got)} of {len(sols)} starts end at a solution", f"largest gap {far:.0e}", "same solution", far < 1e-8)
    hand = model.calibrate_by_hand(t, q)
    far = np.max(np.abs(hand / v - 1))
    check("5 calibration solved step by step", "seven parameters", f"largest gap {far:.0e}", "same solution", far < 1e-8)
    for P, base in ((q["P"], p["before"]), (q["P_after"], p["after"])):
        eq = [model.equilibrium(v, P, q, x) for x in THETA_STARTS]
        got = [x for x in eq if x is not None]
        far = max(abs(x[k] / base[k] - 1) for x in got for k in ("L", "H"))
        check("5 other starts, equilibrium", f"{P} robots, {len(got)} of {len(eq)} starts end at a solution", f"largest gap {far:.0e}", "same solution", far < 1e-8)

    lines.append("")
    lines.append("Tests that must fail (each line says whether the check caught the error)")

    def must_fail(name, passed, detail):
        lines.append(f"{'caught' if not passed else 'NOT CAUGHT'}  {name}: {detail}")
        if passed:
            failed.append("must fail: " + name)

    for i, k in enumerate(model.UNKNOWN):
        w = sv.copy()
        w[i] *= 1.001
        big = np.max(np.abs(model.seven_residuals(w, st, q)))
        must_fail(f"stored {k} raised by 0.1 percent (check 2)", big < 5e-7, f"largest residual {big:.1e}")
    big = np.max(np.abs(model.seven_residuals(sv[[1, 0, 2, 4, 3, 6, 5]], st, q)))
    must_fail("skills swapped in the stored parameters (check 2)", big < 5e-7, f"largest residual {big:.1e}")
    sw = dict(t, theta_l=t["theta_h"], ul=t["uh"])
    w = model.calibrate_by_hand(sw, q)
    must_fail("low-skilled given the high-skilled targets (check 3)",
              all(abs(x - y) < significant(y, 6) for x, y in zip(w, sv)), f"cost of a low-skilled vacancy {w[1]:.4f}")
    flat = dict(change_l=0.0, change_h=0.0, jobs_l=0.0, jobs_h=0.0)
    must_fail("no change at all (check 4)", any(rule(flat, s)), "0 and 0 jobs")
    for name, qq in (("sigma 1/2 in place of 1/3 (check 4)", dict(q, sigma=0.5)),
                     ("robots counted per worker, 0.0076 to 0.0086 (check 4)", dict(q, P=q["P"] / 1000, P_after=q["P_after"] / 1000))):
        w = model.calibrate_by_hand(t, qq)
        r = model.pair(w, t["share"], qq)
        must_fail(name, any(rule(r, s)), f"{r['jobs_l']:.3f} and {r['jobs_h']:.3f} jobs")

    # side runs
    side = [("run", "change_low_points", "change_high_points", "jobs_low", "jobs_high")]
    side.append(("main run", *[f"{p[k]:.8f}" for k in ("change_l", "change_h", "jobs_l", "jobs_h")]))
    old = {k: float(x) for k, x in table(os.path.join(HERE, "printed_2019_from_paper.csv")).items()}
    told = {k: old["target_" + k] for k in ("k", "ul", "uh", "theta_l", "theta_h", "share")}
    vold = model.calibrate_by_hand(told, q)
    for name, w, share in (("targets as typed in the worksheet", model.calibrate_by_hand(st, q), st["share"]),
                           ("seven parameters as stored", sv, st["share"]),
                           ("targets printed in the working paper of 2019", vold, told["share"]),
                           ("targets of 2019, share from the raw file", vold, t["share"])):
        r = model.pair(w, share, q)
        side.append((name, *[f"{r[k]:.8f}" for k in ("change_l", "change_h", "jobs_l", "jobs_h")]))
    save("side_runs.tsv", side)

    lines.append("")
    lines.append(f"RESULT: {'no check failed' if not failed else 'FAILED: ' + '; '.join(failed)}"
                 + (f"; missed at the last digit typed by the authors: {', '.join(missed)} (see 1b)" if missed else ""))
    lines.append(f"MATCH RULE: {'met' if pair_ok and change_ok else 'not met'}")
    with open(os.path.join(out, "checks.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print(lines[-2])
    print(lines[-1])
    return 1 if failed else 0


def stored_theta(u, s):
    """Tightness behind a stored unemployment rate (Equation 13 or 14 turned round, with a matching elasticity of 0.5)."""
    return (s * (1 - u) / u) ** 2


if __name__ == "__main__":
    sys.exit(main())
