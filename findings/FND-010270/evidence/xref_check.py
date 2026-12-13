#!/usr/bin/env python3
"""Number the sections of the Family B SHRINCS specification the way LaTeX does
(article class: \\section, \\subsection, \\subsubsection; \\appendix switches to
letters) and print, for every literal "Section~X" reference in the chapter
files, the heading that X resolves to.

Usage: python3 -I xref_check.py <path to shrincs_spec directory>
Reads only main.tex and content/*.tex. Standard library only.
"""
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
main = (root / "main.tex").read_text()
order = re.findall(r"^\\(input|appendix)\{?([^}\n]*)\}?", main, re.M)

numbers = {}            # "9.4" -> heading
where = {}              # file -> list of (line, number, heading)
sec = sub = subsub = 0
appendix = False
for kind, arg in order:
    if kind == "appendix":
        appendix = True
        sec = 0
        continue
    path = root / arg
    for lineno, line in enumerate(path.read_text().splitlines(), 1):
        m = re.match(r"\s*\\(section|subsection|subsubsection)\{(.*)\}\s*$", line)
        if not m:
            continue
        level, title = m.groups()
        if level == "section":
            sec, sub, subsub = sec + 1, 0, 0
            num = (chr(ord("A") + sec - 1) if appendix else str(sec))
        elif level == "subsection":
            sub, subsub = sub + 1, 0
            num = f"{chr(ord('A') + sec - 1) if appendix else sec}.{sub}"
        else:
            subsub += 1
            num = f"{chr(ord('A') + sec - 1) if appendix else sec}.{sub}.{subsub}"
        numbers[num] = (title, f"{path.name}:{lineno}")

for kind, arg in order:
    if kind != "input":
        continue
    path = root / arg
    for lineno, line in enumerate(path.read_text().splitlines(), 1):
        for ref in re.findall(r"Section~([0-9A-Z]+(?:\.[0-9]+)*)", line):
            title, loc = numbers.get(ref, ("<no such section>", "-"))
            print(f"{path.name}:{lineno}: Section {ref} -> {title} [{loc}]")
