"""Part of r167-r176. Loaded by tools/zad_r167_r175_all.py; each patch asserts its own anchors."""
import base64, json, lzma

_PACKED = (
    "/Td6WFoAAATm1rRGAgAhARwAAAAQz1jM4AbeA1ddAC3ghPRhMV9LuKkVgLgNO7G/oHd6C65FZphsx0DUMNz1D15oB1kXur7074zh"
    "gEUJw+oCS7sRbk78M4NycK+Kli2o2zZF6ZbtSagw2hsDPrvDrxXKzepD//nYuEumbOZew0TsyTHdRWU1py30NEYsb1qQuPQmtefV"
    "aY/l0UzTXW3KbEaPB7K7jnSXnwNi+CFTAVp49YAy2WO1ulzoCbgmdxobVQc7xV8BkGO4RofQBFeJPdaWBUQAK2s5GGYHwQckINUo"
    "u9tvaX6xkWDBHzvyPbxhoYMCiBEhsmEQXl1pTiW+4482mv0KLn+9Ho9RqzfZ70gpQyhKcgrfhej5+lewU5LzS3ZfBsaVoyINa19G"
    "zAZmR2wRjL3NOJ4lkEOGZtE7EQUUmftNW9eqr0jL9cmc/jUL+oloM7MOBCh5oO08g9w+489kWmsly3puwTyZv3oyWXz8eNRxcYYB"
    "KZf6503Wcr/MM3RXlt097ArHlXP48yjjh8P23WWrH7+vXbLt9luTJFTa2/zVgq1bWNkHzrFXUWcXor0znmBOmouxkw4WRlYSceMa"
    "i4eJWMlDBcP7qjcuW2Fe65OdhjEulCHDQ92AIO5FILJx0Op3ZVeyBOeBdCxKazVapOD6b09beNX+3JVQf+iUgWOtJeIyjvq3d1QB"
    "AtNx2CSrnYD2DSCzFR7Y8eVg9tGIHCX/y9gH0/BO4k+xz1bpWte5USbDSpwK/lNUajVzpzSAsZqSN19S320d0UUBP7IzTQQEoUcx"
    "dAHoJKw5fs1WI5zfAGp0gelbfLhtkQV53O6aQZilaD/RlrPn8aqeFFEMAZLck9LFP7k4hO8acKXSSkCAIeX8Bvzb+LDBA+9ZatZD"
    "Vp/6G8qo2gqcjYHJdCicH6rVyXxH+vBhvfRcobtw2CPJMNtYJO2KVnTTt4q0hfewnO6gXtnB3/5nA0iqVBLYPoP/+IEYbcJ4xgCz"
    "hjT5Sob0KlHDM3U+BTzAHI1/TMPL77XfN1grXOBnxRzrfDc9fLJZ+Xr5jetdYsQ9/H9etcGM0j/L9jxRrLludVhlQ9VSJPZVh6E4"
    "oo4aFGDBpjl1DE0l6nG/FVnmFS3D83Sm1tKYnKKhpq8LjCi4SrQZhg4fO27vztmkBaN5qZtk1tZ02eEnwAAAwaK2r8KtQywAAfMG"
    "3w0AAFZw/KmxxGf7AgAAAAAEWVo="
)
_ITEMS.extend(json.loads(lzma.decompress(base64.b64decode(_PACKED)).decode("utf-8")))
