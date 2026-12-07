#!/usr/bin/env python3
"""Compact text format -> unit JSON files (used to write the B2/C1 extension units, Dec 2026).
Usage: units_from_text.py <course> file.txt [...]   (writes content/<course>/<LEVEL>/uNN.json)

Fields are separated by " | ", alternatives by " // ". One unit starts with "@":

@ B2 u11 🙂 Titel | Title
G goal | goal | goal
#W                              words:    t | s | emoji (add ~ for a symbolic picture; may be empty) | example | translation
#P                              phrases:  t | s | other correct word orders (optional, ' // ' between them)
#D Titel | Title | A Name f | B Name m     then lines   A: text | translation
#G Titel | Title                grammar point (several allowed)
E: explanation (\\n for a new paragraph)
TH: cell ¦ cell                 table header row;  T: cell ¦ cell = table row
X: example | translation
c: Satz mit ___ | opt // opt // opt | 2 | translation | why          (answer = number of the right option, from 1)
t: Satz mit ___ {hint} | answer // answer | translation | why   ({hint} optional, e.g. the infinitive)
o: Satz zum Ordnen. | translation | other order // other order      (third field optional)
r: task | cue | Satz mit ___ | answer // answer | translation | why   (rewrite the cue)
f: task | cue | opt // opt // opt | 1 | translation | why             (which sentence fits)
#R Titel | Title                reading:  t | s      and questions   ? Frage | question | opt // opt // opt | 1
#S                              sentences: t | s | other order // other order (third field optional)
#K Titel | Title                speaking: t | s      and prompts     ? Frage | question | Musterantwort | model answer | words to use (optional)
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def F(line, lo, hi=None):
    p = [x.strip() for x in line.split(" | ")]
    hi = hi or lo
    if not (lo <= len(p) <= hi):
        raise ValueError(f"expected {lo}–{hi} fields, got {len(p)}: {line[:90]}")
    return p + [""] * (hi - len(p))


def alts(x):
    return [a.strip() for a in x.split(" // ") if a.strip()]


def parse(text):
    units, u, sec, g = [], None, None, None
    for n, raw in enumerate(text.split("\n"), 1):
        line = raw.strip()
        if not line or line.startswith("//"):
            continue
        try:
            if line.startswith("@ "):
                lv, uid, emoji, rest = line[2:].split(" ", 3)
                t, s = F(rest, 2)
                u = {"id": uid, "level": lv, "emoji": emoji, "title": {"t": t, "s": s}, "goals": [], "words": [], "phrases": [],
                     "dialogue": None, "grammar": [], "reading": None, "sentences": [], "speaking": None}
                units.append(u); sec = None
            elif line.startswith("G ") and sec is None:
                u["goals"] = [x.strip() for x in line[2:].split(" | ")]
            elif line.startswith("#"):
                sec = line[1]; rest = line[2:].strip()
                if sec == "D":
                    t, s, a, b = F(rest, 4)
                    sp = lambda x: {"name": x.split()[1], "voice": x.split()[2]}
                    u["dialogue"] = {"title": {"t": t, "s": s}, "speakers": {"A": sp(a), "B": sp(b)}, "lines": []}
                elif sec == "G":
                    t, s = F(rest, 2)
                    g = {"id": f"g{len(u['grammar']) + 1:02d}", "title": {"t": t, "s": s}, "explain": "", "examples": [], "exercises": []}
                    u["grammar"].append(g)
                elif sec == "R":
                    t, s = F(rest, 2); u["reading"] = {"title": {"t": t, "s": s}, "text": [], "questions": []}
                elif sec == "K":
                    t, s = F(rest, 2); u["speaking"] = {"title": {"t": t, "s": s}, "lines": [], "prompts": []}
            elif sec == "W":
                t, s, e, xt, xs = F(line, 5)
                w = {"id": f"w{len(u['words']) + 1:02d}", "t": t, "s": s, "emoji": e.rstrip("~"), "ex": {"t": xt, "s": xs}}
                if e.endswith("~"): w["sym"] = True
                u["words"].append(w)
            elif sec == "P":
                t, s, al = F(line, 2, 3)
                x = {"id": f"p{len(u['phrases']) + 1:02d}", "t": t, "s": s}
                if al: x["alts"] = alts(al)
                u["phrases"].append(x)
            elif sec == "D":
                sp, rest = line.split(": ", 1); t, s, al = F(rest, 2, 3)
                x = {"sp": sp, "t": t, "s": s}
                if al: x["alts"] = alts(al)
                u["dialogue"]["lines"].append(x)
            elif sec == "G":
                k, rest = line.split(": ", 1)
                if k == "E": g["explain"] = rest.replace("\\n", "\n")
                elif k in ("T", "TH"):
                    g.setdefault("table", []).append([c.strip() for c in rest.split("¦")])
                    if k == "TH": g["thead"] = True
                elif k == "X":
                    t, s = F(rest, 2); g["examples"].append({"t": t, "s": s})
                elif k == "c":
                    t, o, a, s, why = F(rest, 5)
                    g["exercises"].append({"type": "choice", "t": t, "options": alts(o), "answer": int(a) - 1, "s": s, "why": why})
                elif k == "t":
                    t, a, s, why = F(rest, 4)
                    x = {"type": "type", "t": t, "answer": alts(a), "s": s, "why": why}
                    m = re.search(r"\s*\{([^}]*)\}", t)          # "Satz mit ___ {hint}": the hint is shown after the gap
                    if m: x["t"] = (t[:m.start()] + t[m.end():]).strip(); x["hint"] = m.group(1)
                    g["exercises"].append(x)
                elif k == "o":
                    t, s, al = F(rest, 2, 3)
                    x = {"type": "order", "t": t, "s": s}
                    if al: x["alts"] = alts(al)
                    g["exercises"].append(x)
                elif k == "r":
                    task, cue, t, a, s, why = F(rest, 6)
                    g["exercises"].append({"type": "type", "task": task, "cue": cue, "t": t, "answer": alts(a), "s": s, "why": why})
                elif k == "f":
                    task, cue, o, a, s, why = F(rest, 6)
                    g["exercises"].append({"type": "choice", "task": task, "cue": cue, "t": "___", "options": alts(o), "answer": int(a) - 1, "s": s, "why": why})
                else:
                    raise ValueError("unknown grammar line " + k)
            elif sec == "R":
                if line.startswith("? "):
                    qt, qs, o, a = F(line[2:], 4)
                    u["reading"]["questions"].append({"q": {"t": qt, "s": qs}, "options": alts(o), "answer": int(a) - 1})
                else:
                    t, s = F(line, 2); u["reading"]["text"].append({"t": t, "s": s})
            elif sec == "S":
                t, s, al = F(line, 2, 3)
                x = {"t": t, "s": s}
                if al: x["alts"] = alts(al)
                u["sentences"].append(x)
            elif sec == "K":
                if line.startswith("? "):
                    qt, qs, at, as_, h = F(line[2:], 4, 5)
                    q = {"q": {"t": qt, "s": qs}, "a": {"t": at, "s": as_}}
                    if h: q["h"] = h
                    u["speaking"]["prompts"].append(q)
                else:
                    t, s = F(line, 2); u["speaking"]["lines"].append({"t": t, "s": s})
            else:
                raise ValueError("line outside a section")
        except Exception as ex:
            raise SystemExit(f"line {n}: {ex}\n  {raw[:140]}")
    return units


def main():
    course = sys.argv[1]
    for fn in sys.argv[2:]:
        for u in parse(open(fn, encoding="utf-8").read()):
            u = {k: v for k, v in u.items() if v not in (None, [])}
            out = os.path.join(ROOT, "content", course, u["level"], u["id"] + ".json")
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "w", encoding="utf-8") as f:
                json.dump(u, f, ensure_ascii=False, indent=2); f.write("\n")
            print("wrote", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    main()
