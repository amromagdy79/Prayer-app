#!/usr/bin/env python3
"""r164: the colour he picks in Settings reaches the notification card.

pnThemeColors() returned an empty card for every choice except "مع الثيم", so
AdhanService.build() kept `themed` false and the card never took his colour -
only the digits did, inside the cream pill, which reads as "the notification
never changes". A picked colour is now the card itself; "مع الثيم" keeps the
hero card exactly as before and "الافتراضي" still paints nothing.
"""
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "index.html"
s = open(path, encoding="utf-8").read()

old = """  function pnThemeColors() {
    if ((state.pnColor || "theme") !== "theme") return { card: "", frame: "", digits: "" };
    var card = cssHex("--hero-2"), dig = cssHex("--gold-2");
    if (!card || !dig) return { card: "", frame: "", digits: "" };
    return { card: card, frame: cssHex("--accent-2") || dig, digits: dig };
  }"""

new = """  function pnThemeColors() {
    // r164: a colour he picks himself is the card itself (it used to be dropped here, so the card never changed).
    // "مع الثيم" keeps the hero card and "الافتراضي" still paints nothing, exactly as before.
    var pick = state.pnColor || "theme";
    var dig = cssHex("--gold-2");
    var card = pick === "theme" ? cssHex("--hero-2") : (/^#[0-9a-fA-F]{6}$/.test(pick) ? pick : "");
    if (!card || !dig) return { card: "", frame: "", digits: "" };
    return { card: card, frame: cssHex("--accent-2") || dig, digits: dig };
  }"""

assert s.count(old) == 1, "r164: pnThemeColors anchor -> found %d" % s.count(old)
s = s.replace(old, new)
open(path, "w", encoding="utf-8").write(s)
print("r164 ok: the picked colour is sent as the notification card")
