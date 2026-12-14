# SPDX-License-Identifier: MIT
# My own model of SHRINCS-MPC node/src/agreement.rs progress() echo check (L80-105).
# One corrupt node c. It may send each honest node proposal A or B, then send each
# honest node an ECHO that is one of: digest-of-A-view, digest-of-B-view, or garbage.
# Honest node h computes d_h from the proposals it holds, and names the FIRST peer
# p != h (ascending id) whose echo differs from d_h (L100-104).
import itertools
tot=abort=corrupt_never=only_honest=all_honest_abort_no_corrupt=0
for c in range(4):
    H=[h for h in range(4) if h!=c]
    for props in itertools.product("AB",repeat=3):
        view={h:props[i] for i,h in enumerate(H)}          # what each honest node got from c
        d={h:"d"+view[h] for h in H}                        # honest digest
        for ech in itertools.product(["dA","dB","G"],repeat=3):
            e={h:ech[i] for i,h in enumerate(H)}           # echo c sends to h
            tot+=1
            named={}
            for h in H:
                for p in range(4):
                    if p==h: continue
                    got = e[h] if p==c else d[p]
                    if got!=d[h]:
                        named[h]=p; break
            if not named: continue
            abort+=1
            if c not in named.values():
                corrupt_never+=1
                only_honest+=1
                if len(named)==3: all_honest_abort_no_corrupt+=1
print(f"strategies={tot} aborting={abort} corrupt_never_named={corrupt_never} all_three_honest_abort_naming_only_honest={all_honest_abort_no_corrupt}")
# The concrete case: c=0 sends A to node 1, B to nodes 2,3; echoes dA to 1, dB to 2,3
from collections import Counter
per=Counter()
for c in range(4):
    H=[h for h in range(4) if h!=c]
    for props in itertools.product("AB",repeat=3):
        view={h:props[i] for i,h in enumerate(H)}; d={h:"d"+view[h] for h in H}
        for ech in itertools.product(["dA","dB","G"],repeat=3):
            e={h:ech[i] for i,h in enumerate(H)}; named={}
            for h in H:
                for p in range(4):
                    if p==h: continue
                    got=e[h] if p==c else d[p]
                    if got!=d[h]: named[h]=p; break
            if named and c not in named.values(): per[c]+=1
print("per corrupt id:",dict(per))
c=0;H=[1,2,3];view={1:"A",2:"B",3:"B"};d={h:"d"+view[h] for h in H};e={1:"dA",2:"dB",3:"dB"}
for h in H:
    for p in range(4):
        if p==h: continue
        got=e[h] if p==c else d[p]
        if got!=d[h]: print(f"node {h} aborts: node {p} broke the agreement"); break
