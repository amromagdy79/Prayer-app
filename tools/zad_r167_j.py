"""Part of r167-r179. Loaded by tools/zad_r167_r175_all.py; each patch asserts its own anchors."""
import base64, json, lzma

_PACKED = (
    "/Td6WFoAAATm1rRGAgAhARwAAAAQz1jM4AfGA8pdAC3ghPRhMV9LuKkfBH0MpjA077NG4fENnYRMcoqqsR4y+GEojYZTeuHzXgTn"
    "z8UEzRtB0kKc0BfkwT4XUvva5EL7TGJ8MlV/x7eB0re/nIEomU0/b16FRfIT1Vqa/jDGABS+e7z386U0ZImQXIEFZVl7vPVZRIH9"
    "rgBs1PefqAK7XDSScDclsrwNJV3TkBRQxCfrDF9dC2Q2mt15LplxlICbbwMaslfn4rZY+X6WA5AO+qjEUnQifqtZh5NAUulo4nGR"
    "//dfKBP8LwXkqyswYg1cLYVn7Hz+qKWsNudWxytIlVS+BXsFhWegPdcuaSTlNt4T3y9PpKV9NW8TzAEp52V08KP3XfJ3rF7i+Sgx"
    "X2jpRecCvsxg+JBOmaSFzNtwgcVPXKwlw0ULvn+1DBXyMi7wXxo7pRbcQc/hYcUTgjRQSjlA7VzLzQHGHP+8kZCnFOkYve+gbxfl"
    "P90vGUxpR7uiZXAqg+/dSd1dnMiiq+p7MpzJTIQXRnhOXAnsEpBBAlUV38dWaYjzbNfxJ8jNvLT6dFNuTUyRquHYR3CUU5bXFV7T"
    "zsknIgz8D5M7JHNySt5rYNVgp5HuxJyS/jvJiTWjooS7gQ8u41LmXAjj0wzVUpXBPluvl0E57h2SFImKJzqrj52YyVHHMqt9PKkz"
    "G/ODYjCf5OG9Py4jBGeCu/AItad/mPFGwfe+xLoAHOodtLjxJuSvYhfz0Cr50uoQ9j9qjkRnHy5+dN10kxcCHRDdwMtrvBKI6KIC"
    "Ccf7k+z+j/upOXo/gLe70GwsJ7u8T9sulbEUa6FKKDZGnvloKcbp3nLqCRYHUjj7RI7lqL9vKEs3+N6GWurnBHJI/jaNEgBmOBJ/"
    "Wq4iwSWfCwDHuFWBqDKdE2kuoqAtquYCo73gBbXQXPQQB9mwAs+SB8aTbD6ejrgggf5H51FAzLxP21pUXd34YyAVCtHZ6fbuB1hr"
    "O8EmljN+DLL6VYXLnL2BKqINhwXfmipHizkOt+WWE/wNqmmK2Y8AZt0v34+UtpS/pjdNNvZiNsuQ1i1vJ09RnhlJto2wSLycxZxE"
    "9NvJzMVWs5xNo96WGn8ZvfKZ0HYhGQgVtjSExPoGRa1RlWRyNhSOylsep4qnBb6XxdpbZ3183Yq7PmQz4JBWpXnsO065JOPoV+06"
    "6Ku6XaAfRtFV8F8NUTuC5hsuNVpGl9e5mwSFuGgisStnhaB0HbJQ/NUNswzW71SdkoSiv1CrQzXyvlW6k4uU1VA0QoiU3wc+wKli"
    "VjeXTCGCbJoKqJfxrJFzf865NMEcE2i6smgAAABRSliMtIEZPQAB5gfHDwAA0GGuUbHEZ/sCAAAAAARZWg=="
)
_ITEMS.extend(json.loads(lzma.decompress(base64.b64decode(_PACKED)).decode("utf-8")))
