"""Part of r167-r177. Loaded by tools/zad_r167_r175_all.py; each patch asserts its own anchors."""
import base64, json, lzma

_PACKED = (
    "/Td6WFoAAATm1rRGAgAhARwAAAAQz1jM4AdAAsZdAC3ghPRhMV9LuKklFIT+KeTicxBvGA5nMl29aVSCkulgTsruTVYfwgUChtKb"
    "Kz2Kd8I3HcIQL8UEHWUpQ/lzvWFmvPjhOyCeLx+cEP03TjyUNpnGkmLXyrM6xJmXx+cjPqT6h5M1pV3hC4I1Xjr7ArC2PDY2oeA+"
    "aspYncsCU0O9CSRXPN5VezJycz/vU7oobjKGnfH/Ai02/7nGa6mavY4mPMG+1uD7ABM235DxxegqtxAaBd6OD3I1mB75ZLQ3S5Y3"
    "PMd0I6GQVld9xxYvg4cTpFeufSapcIXBQtAQEgnh3glZ99+FThJugu++XctWwQCVoW5MdyZQCQ5e5W0NuAhKs082+KegYxVwpFNj"
    "ehyObrkA8n5tzBaN+iVhIHYNuV4Al+78CFfT+1ZxdwgVXdVaAQN48ASjHarFhpoXc4hFBJFOcagQbepV5wsMGhUK16rdnnBuYR8q"
    "86OBjJEplbe5bTmR1U7pPZla7s+nBDfSq/kjlOV5AKOaAS5EdGA/vy2PE5Q5v9LOhromDaAwIn8xKUzvEvrYUXA+N+l6Q3T+ZIRe"
    "zmeTkr2c6AsAKT7y+O5m250/+OrlcIb+OPFyYA55Rp+/G/P9D20zWUR5qISiB5NyC8GMEho7mD8IWso5nyiXqTcL11CB8SXnHz2J"
    "ETmyo2b59vVN4aR/3l7Awrgnt4MMzuFzh7K1WjYNZF/76ZTKVlVVF4mqNjkFgvGCdRd71LaN/5KT2qdMXxzsyfdLd2nkmjMr92kX"
    "izIXvJktAeZ/56VUqulZLtZTTBka14MzejLCz7MhiZk7PYUbqJrQtomTlMxECBG44XMsoU70miwPsWYV0eNd39YcYNOaWx82Poyq"
    "9g+Xg7DC3Zq/ybm2SMF2N9ibM3r7GULNTRxyNnzCvr94jNY2OhPhCKhJZRTUBit/PQr+rod9MapGdZA1BEKfDsYAAAAAcwV4El/L"
    "yFAAAeIFwQ4AAE1FVpSxxGf7AgAAAAAEWVo="
)
_ITEMS.extend(json.loads(lzma.decompress(base64.b64decode(_PACKED)).decode("utf-8")))
