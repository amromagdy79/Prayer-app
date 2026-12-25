#!/usr/bin/env python3
"""r167-r182: the adhan screen, the home first screen and the prayer-time fixes.

Called from the workflow right after tools/zad_r166_lockscreen.py, on the review branch only. The parts
are loaded in order and each patch asserts its own anchors, so a partial application fails loudly.

  r167  the adhan notification and its full-screen intent no longer depend on the sound starting
  r168  a short local log of the adhan plus a row in the settings to read it
  r170  the home first screen: date line, prayer times inside the next-prayer card, tiles, radio
  r171  the radio and the sunnah card share one row, the ayah sits under it
  r172  a smaller radio row, a bigger ayah that steps down when the verse is long
  r173  the Fajr alarm follows the computed Fajr; the manual clock time stays available
  r174  Maghrib and Isha round up to the next minute, so the adhan is never early
  r175  an alarm that arrives too late posts a quiet notice instead of staying silent
  r176  the alarm is re-armed first, startForeground is guarded, and the log records the permissions
  r177  the near-prayer alert is re-armed from the adhan path, on boot and on update
  r178  an existing install keeps the Fajr alarm time he set by hand
  r179  the interface does not select text on a long press; reading text keeps selection
  r180  the adhan screen is pushed from the service the moment the adhan starts (the 15s poll stays)
  r182  short screens: the home rows tighten so the ayah card clears the tab bar
  r181  the nine fixes from the full review: verse fit, next-card text, Fajr alarm target, alarm
        timezone, selection exceptions, night accents, note share, notification routes, cancelled share
"""
import os

_PARTS = ['zad_r167_a.py', 'zad_r167_b1.py', 'zad_r167_b2.py', 'zad_r167_c.py', 'zad_r167_d.py', 'zad_r167_e.py', 'zad_r167_f.py', 'zad_r167_g.py', 'zad_r167_h.py', 'zad_r167_i.py', 'zad_r167_j.py', 'zad_r167_k.py', 'zad_r181_a.py', 'zad_r181_b.py', 'zad_r181_c.py']

_ITEMS = []
_here = os.path.dirname(os.path.abspath(__file__))
for _part in _PARTS:
    _path = os.path.join(_here, _part)
    with open(_path, encoding="utf-8") as _f:
        _src = _f.read()
    exec(compile(_src, _part, "exec"), {"__name__": "__main__", "__file__": _path, "_ITEMS": _ITEMS})

_JOINED = []
for _name, _src in _ITEMS:
    if "#" in _name:
        _base = _name.split("#")[0]
        if _JOINED and _JOINED[-1][0] == _base:
            _JOINED[-1] = (_base, _JOINED[-1][1] + _src)
            continue
        _JOINED.append((_base, _src))
    else:
        _JOINED.append((_name, _src))

for _name, _src in _JOINED:
    exec(compile(_src, _name, "exec"), {"__name__": "__main__", "__file__": __file__})
    print("applied " + _name)
print("r167-r182: done")
