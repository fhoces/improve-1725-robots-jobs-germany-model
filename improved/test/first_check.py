"""Check 2 alone, before any solving: the stored solutions in our equations."""
import csv,sys; sys.path.insert(0,sys.argv[1]); sys.dont_write_bytecode=True
from fractions import Fraction
import model
q={r["name"]:float(Fraction(r["value"])) for r in csv.DictReader(open(sys.argv[1]+"/parameters_from_paper.csv"))}
s={r["name"]:float(r["value"]) for r in csv.DictReader(open(sys.argv[2]+"/stored_values.csv"))}
v=[s["param_"+n] for n in model.UNKNOWN]; t={n[7:]:x for n,x in s.items() if n.startswith("target_")}
for n,x in zip("replace_low replace_high skill_return u_low u_high entry_low entry_high".split(),model.seven_residuals(v,t,q)): print(n,"%.3e"%x)
