#!/usr/bin/env python3
"""r148: the release APK is app-release.apk now, but the share links inside the page still point at
app-debug.apk. Point them at the real file (the workflow also publishes an app-debug.apk copy so the
links inside copies that are already installed keep working)."""
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "index.html"
s = open(p, encoding="utf-8").read()
n = s.count("releases/latest/download/app-debug.apk")
assert n >= 1, "r148: no share link found"
s = s.replace("releases/latest/download/app-debug.apk", "releases/latest/download/app-release.apk")
open(p, "w", encoding="utf-8").write(s)
print("r148: %d share/download link(s) now point at app-release.apk" % n)
