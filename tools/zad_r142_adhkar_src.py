#!/usr/bin/env python3
"""r142: complete the adhkar Quran source labels.

Adds surah + ayah numbers to the spots that still lacked them after r141:
  1. sleep: ayat al-kursi had only the name "آية الكرسي"      -> البقرة: ٢٥٥
  2. after-prayer: Ikhlas had only the timing note            -> الإخلاص: ١–٤ (+ note)
  3. after-prayer: Falaq                                      -> الفلق: ١–٥ (+ note)
  4. after-prayer: Nas                                        -> الناس: ١–٦ (+ note)
  5. DUAS_NEW riding dua: "دعاء الركوب في سورة الزخرف" (no ayah) -> الزخرف ١٣–١٤
  6. evening: البقرة ٢٨٥-٢٨٦ latin hyphen -> arabic dash

Idempotent and tolerant: prints skip/MISS instead of failing when an anchor is
already applied or absent, so it can run on top of any build state.
"""
import pathlib
import re
import sys

path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "assets/public/index.html")
s = path.read_text(encoding="utf-8")
orig = s
applied = []


def note(msg):
    print("[r142] " + msg)


def sub(pattern, repl, label, marker):
    global s
    new_s, n = re.subn(pattern, repl, s, count=1)
    if n:
        s = new_s
        applied.append(label)
        note("ok: " + label)
    elif marker in s:
        note("skip (already applied): " + label)
    else:
        note("MISS (anchor absent): " + label)


# 1) sleep: ayat al-kursi name only
sub(
    r'src: "آيَةُ الْكُرْسِيِّ"',
    'src: "الْبَقَرَةِ: ٢٥٥"',
    "sleep: ayat al-kursi -> البقرة: ٢٥٥",
    'src: "الْبَقَرَةِ: ٢٥٥"',
)

# 2-4) after-prayer three quls: surah + ayah, keeping the timing note
QULS = [
    ("قُلْ هُوَ اللَّهُ أَحَدٌ", "الْإِخْلَاصِ: ١–٤", "prayer: ikhlas -> الإخلاص: ١–٤"),
    ("قُلْ أَعُوذُ بِرَبِّ الْفَلَقِ", "الْفَلَقِ: ١–٥", "prayer: falaq -> الفلق: ١–٥"),
    ("قُلْ أَعُوذُ بِرَبِّ النَّاسِ", "النَّاسِ: ١–٦", "prayer: nas -> الناس: ١–٦"),
]
TIMING = "ثَلَاثَ مَرَّاتٍ بَعْدَ الْمَغْرِبِ وَالْفَجْرِ"
for quote, label, name in QULS:
    pattern = (
        r'(t: "' + re.escape(quote) + r'[^"]*",\s*c: 1, cFM: 3, src: ")'
        + re.escape(TIMING)
        + r'(")'
    )
    repl = r"\g<1>" + label + " (" + TIMING + r")\g<2>"
    sub(pattern, repl, name, label + " (")

# 5) DUAS_NEW riding dua: surah named, no ayah numbers
sub(
    r'(src: "رَوَاهُ مُسْلِمٌ، وَهُوَ مِنْ دُعَاءِ الرُّكُوبِ فِي سُورَةِ الزُّخْرُفِ)(")',
    r"\g<1> ١٣–١٤\g<2>",
    "duas: riding dua -> الزخرف ١٣–١٤",
    "فِي سُورَةِ الزُّخْرُفِ ١٣–١٤",
)

# 6) evening Baqarah 285-286: latin hyphen -> arabic dash
sub(
    r'src: "الْبَقَرَةِ: ٢٨٥-٢٨٦"',
    'src: "الْبَقَرَةِ: ٢٨٥–٢٨٦"',
    "evening: ٢٨٥–٢٨٦ dash",
    'src: "الْبَقَرَةِ: ٢٨٥–٢٨٦"',
)

if s != orig:
    path.write_text(s, encoding="utf-8")
    note("wrote %s (%d change(s))" % (path, len(applied)))
else:
    note("no change")
