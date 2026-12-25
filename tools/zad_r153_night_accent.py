#!/usr/bin/env python3
"""r153: the calmer palette after Maghrib keeps each theme's own accent hue."""
p = "index.html"
s = open(p, encoding="utf-8").read()

OLD = (':root[data-night="1"]:not([data-theme="night"]) {\n'
       '  --accent: #6fc3ae; --accent-2: #3f9c88; --on-accent: #06130f;\n'
       '  --bg: #0a1715; --surface: #10231f; --surface-2: #163029;\n'
       '  --ink: #e6f2ee; --muted: #9ab5ad; --line: #1f3a34;\n'
       '  --shadow: 0 10px 28px rgb(0 0 0 / 0.40);\n'
       '  --pattern: rgb(111 195 174 / 0.05);\n'
       '}')

NEW = OLD + """

/* r153: after Maghrib the theme stays calm but keeps its own colour. The block above painted every
   theme with the emerald teal, which is what made the emerald theme look washed out. */
:root[data-night="1"][data-theme="emerald"] {
  --accent: #1f8a76; --accent-2: #2e8a79; --on-accent: #ffffff;
  --bg: #0d1f1c; --surface: #122a25; --surface-2: #17352e;
  --ink: #eaf5f1; --muted: #a9c4bb; --line: #22443c;
  --pattern: rgb(31 138 118 / 0.06);
}
:root[data-night="1"][data-theme="fajr"] {
  --accent: #2f6bb0; --accent-2: #b45309; --on-accent: #ffffff;
  --bg: #0c1524; --surface: #12202f; --surface-2: #17293c;
  --ink: #e9eef7; --muted: #a3b3c8; --line: #24384f;
  --pattern: rgb(47 107 176 / 0.07);
}
:root[data-night="1"][data-theme="madina"] {
  --accent: #8a5f2a; --accent-2: #b8924a; --on-accent: #ffffff;
  --bg: #1a1208; --surface: #241a0e; --surface-2: #2e2213;
  --ink: #f3ead9; --muted: #c2b498; --line: #3a2c18;
  --pattern: rgb(138 95 42 / 0.08);
}
:root[data-night="1"][data-theme="sand"] {
  --accent: #8a6a2b; --accent-2: #b8924a; --on-accent: #ffffff;
  --bg: #1b1509; --surface: #251d0f; --surface-2: #2f2514;
  --ink: #f4ecdb; --muted: #c3b699; --line: #3b2e18;
  --pattern: rgb(138 106 43 / 0.08);
}"""

assert s.count(OLD) == 1, ("r153: calm palette anchor", s.count(OLD))
s = s.replace(OLD, NEW)
open(p, "w", encoding="utf-8").write(s)
print("r153: the calm night palette keeps each theme's accent")
