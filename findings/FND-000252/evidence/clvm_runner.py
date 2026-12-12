# My own runner: compiles both programs with the bundled `run` tool, then runs every case with `brun`
# on the compiled CLVM text and text arguments, through the package's launch_tool bindings.
import chialisp as m
print("compiler package: chialisp", m.get_version())
def tool(name, *args): return m.launch_tool(name, [name, *args], 0 if name == "brun" else 2).decode()
progs = {}
for p in ("verify", "verify_pad8"):
    clvm = tool("run", "--fail-on-error", "-d", "--symbol-output-file", f"/tmp/{p}.sym", f"/in/{p}.clsp")
    if not clvm.lstrip().startswith("("): raise SystemExit(f"COMPILE-FAIL {p}: {clvm.strip()[:300]}")
    progs[p] = clvm.strip()
    print(f"compiled {p}: {len(progs[p])} chars of CLVM text")
for line in open("/in/cases_text.txt"):
    name, args = line.rstrip("\n").split("\t")
    res = []
    for p, prog in progs.items():
        out = tool("brun", "--fail-on-error", "-c", "-m", "11000000000", prog, args).strip()
        last = out.splitlines()[-1] if out else ""
        cost = next((l.split("=")[1].strip() for l in out.splitlines() if l.startswith("cost")), "-")
        res.append(f"{p}: " + (f"ACCEPT (cost {cost})" if last == "()" else "REJECT [" + last[:60] + "]"))
    print(name, "|", " | ".join(res))
