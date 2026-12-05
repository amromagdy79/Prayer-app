import sys
p = sys.argv[1] if len(sys.argv) > 1 else "index.html"
s = open(p, encoding="utf-8").read()
n = 0

def rep(old, new, why):
    global s, n
    assert s.count(old) == 1, "r150: %s -> found %d" % (why, s.count(old))
    s = s.replace(old, new)
    n += 1

# 1) the time field looked washed out: its background sat only 1.09-1.16:1 from the
#    card behind it and its 1px --line border was invisible. give it a real edge,
#    a heavier value and a touch more room, without touching the picker itself.
_OLD = (".field.tpick { display: inline-flex; align-items: center; justify-content: center; "
        "gap: 6px; min-width: 104px; max-width: 132px; padding: 10px 12px; font-weight: 700; "
        "font-variant-numeric: tabular-nums; color: var(--ink); background: var(--surface-2); "
        "border: 1px solid var(--line); border-radius: 12px; cursor: pointer; }")
_NEW = (".field.tpick { display: inline-flex; align-items: center; justify-content: center; "
        "gap: 7px; min-width: 120px; max-width: 150px; padding: 11px 14px; font-size: 1.06rem; "
        "font-weight: 800; font-variant-numeric: tabular-nums; color: var(--ink); "
        "background: var(--surface-2); border: 1.5px solid var(--accent-2); border-radius: 13px; "
        "cursor: pointer; box-shadow: 0 2px 8px rgb(0 0 0 / 0.10); }\n"
        ".field.tpick:active { transform: scale(0.985); }")
rep(_OLD, _NEW, "time field edge")

# 2) --card is never defined in any theme, so these two fell back to plain #fff and
#    showed as white boxes in every theme (most obvious on the dark palette).
assert s.count("var(--card, #fff)") == 2, "r150: interval controls -> found %d" % s.count("var(--card, #fff)")
s = s.replace("var(--card, #fff)", "var(--surface-2)")
n += 1

open(p, "w", encoding="utf-8").write(s)
print("r150: %d edits applied" % n)
