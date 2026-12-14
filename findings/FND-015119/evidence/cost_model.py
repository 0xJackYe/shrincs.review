# Own model (standard library only; python -I cost_model.py runner-log.txt [performance_report.md]).
# Reads the measured cost bounds from runner-log.txt and compares them with the kWU column of
# docs/shrincs_liquid_benchmarks/performance_report.md at 9d3791a2331928d6596abf922c5125ffec58aeeb.
#
# Liquid rule for a Simplicity spend (rust-simplicity Cost::is_budget_valid / get_budget,
# feature "elements"): cost <= 1000 * (serialized witness stack length + 50), cost in
# milli weight units. So a program whose cost bound is C needs a witness stack of at least
# ceil(C / 1000) - 50 bytes. Witness bytes weigh 1 WU each, so that is also its minimum weight.
# The report's own note (line 39) says the transaction was padded to match the cost.
import math, re, sys

log = open(sys.argv[1], encoding="utf-8").read().splitlines()

# Report numbers as printed on lines 15-27 (kWU, witness vBytes, fee $); read from the file when given.
report = {"q=1": (37.755, 9439, 0.6), "q=2": (37.774, 9444, 0.82), "q=10": (38.445, 9612, 0.68),
          "q=100": (45.345, 11337, 0.89), "stateless": (92.450, 23113, 1.59)}
if len(sys.argv) > 2:
    txt = open(sys.argv[2], encoding="utf-8").read().splitlines()
    got = {}
    for l in txt:
        m = re.match(r"\s*\|\s*(\d+)\|\s*\d+\s*\|\s*(\d+)\s*\|\s*\d+\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|", l)
        if m: got["q=" + m.group(1)] = (float(m.group(3)), int(m.group(2)), float(m.group(4)))
        m = re.match(r"\s*\|\s*4396\s*\|\s*(\d+)\s*\|\s*\d+\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|", l)
        if m: got["stateless"] = (float(m.group(2)), int(m.group(1)), float(m.group(3)))
    assert got == report, ("report file differs from the numbers quoted here", got)
    print("report numbers read from the given performance_report.md; they match the values quoted above")

cost = {}
for l in log:
    if l.startswith("#") or "cost=" not in l: continue
    f = [x.strip() for x in l.split("|")]
    src, case, build = f[1], f[2], f[3]
    case = {"stateful": "q=1"}.get(case, case)
    c = int(re.search(r"cost=(\d+)", f[4]).group(1))
    k = (src, case)
    if k in cost: assert cost[k] == c, ("builds disagree", k)  # every listed row agrees across builds
    cost[k] = c

def kwu(c): return c / 1e6
def need_wu(c): return math.ceil(c / 1000) - 50

print()
print("1. Same example programs, parent commit d13165d -> commit 9d3791a (cost bound, kWU)")
print("%-10s %10s %10s %8s" % ("case", "d13165d", "9d3791a", "change"))
for case in ["q=1", "stateless", "q=2", "q=10", "q=100", "q=206"]:
    a, b = cost[("prev-src", case)], cost[("target-src", case)]
    print("%-10s %10.3f %10.3f %7.1f%%" % (case, kwu(a), kwu(b), 100 * (b - a) / a))

print()
print("2. Report row vs what the program at 9d3791a needs")
print("%-10s %11s %12s %15s %13s %13s" % ("case", "report kWU", "9d3791a kWU", "min witness WU", "share of tx", "min witness vB"))
for case in ["q=1", "q=2", "q=10", "q=100", "stateless"]:
    r_kwu, r_vb, r_fee = report[case]
    c = cost[("target-src", case)]
    w = need_wu(c)
    print("%-10s %11.3f %12.3f %15d %12.1f%% %13d" % (case, r_kwu, kwu(c), w, 100 * w / (r_kwu * 1000), math.ceil(w / 4)))

