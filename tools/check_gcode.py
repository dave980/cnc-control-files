#!/usr/bin/env python3
"""Check G-code files for problems that make FluidNC stop a job (ALARM:17).

This is the only copy. It lives in dave980/cnc-control-files, tools/.
Other repos (morbic12_build, cabinets) point here and don't keep their own.

Usage: python3 tools/check_gcode.py file.nc [more.nc ...]
       python3 tools/check_gcode.py            (every .nc under the current
                                                folder, except macros/)
Exit code 1 if anything is wrong, so a git hook can block the commit.

It checks job files. The machine macros in macros/ use FluidNC expressions
(#<var>, o-words, IF, WHILE) that it doesn't understand, so they're left out
of the no-argument run and the hook, and are checked by hand.
"""
import re, sys, pathlib

MAX_LINE = 72           # keep well inside FluidNC and sender line limits
SAFE = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,:/+-_")
WORD = re.compile(r"([A-Z])\s*([-+]?\d*\.?\d+)")

def check(path):
    problems = []
    feed_set = False
    for n, raw in enumerate(pathlib.Path(path).read_bytes().splitlines(), 1):
        try:
            line = raw.decode("ascii")
        except UnicodeDecodeError:
            problems.append((n, "non-ASCII character (e.g. a fancy minus or x sign)"))
            line = raw.decode("ascii", "replace")
        if len(line) > MAX_LINE:
            problems.append((n, "line longer than %d characters" % MAX_LINE))
        # comments: ( ) must not nest and must close on the same line
        depth, code = 0, []
        for c in line:
            if c == ";" and depth == 0:
                break                      # rest of line is a ; comment
            if c == ";" and depth:
                problems.append((n, "';' inside a ( ) comment - some senders cut the line there"))
                break
            if c == "(":
                depth += 1
                if depth > 1:
                    problems.append((n, "bracket inside a comment - FluidNC ends the comment at the first ')'"))
                    break
            elif c == ")":
                if depth == 0:
                    problems.append((n, "')' with no matching '('"))
                    break
                depth -= 1
            elif depth == 0:
                code.append(c)
            elif c not in SAFE:
                problems.append((n, "character %r in a comment - use letters, digits, space and . , : / + - _ only" % c))
                break
        else:
            if depth:
                problems.append((n, "comment not closed on this line"))
        code = "".join(code).upper().strip()
        if not code:
            continue
        leftover = WORD.sub("", code).replace(" ", "")
        if leftover:
            problems.append((n, "text outside a comment that is not G-code: %r" % leftover))
        words = WORD.findall(code)
        gs = [float(v) for k, v in words if k == "G"]
        if any(k == "F" for k, _ in words):
            feed_set = True
        if 53 in gs and not ({0, 1} & set(gs)):
            problems.append((n, "G53 needs G0 or G1 on the same line"))
        if {1, 2, 3} & set(gs) and not feed_set:
            problems.append((n, "G1/G2/G3 before any feed rate F is set"))
    return problems

def main(argv):
    files = argv or [str(p) for p in pathlib.Path(".").rglob("*.nc")
                     if "macros" not in p.parts and ".git" not in p.parts]
    bad = 0
    for f in files:
        for n, msg in check(f):
            print("%s:%d: %s" % (f, n, msg)); bad += 1
    if bad:
        print("\n%d problem(s). Fix them before running the file." % bad)
    else:
        print("OK: %d file(s) checked, no problems." % len(files))
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
