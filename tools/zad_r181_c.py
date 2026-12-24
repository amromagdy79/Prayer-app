"""Part of r167-r182. Loaded by tools/zad_r167_r175_all.py; each patch asserts its own anchors."""
import base64, json, lzma

_PACKED = (
    "/Td6WFoAAATm1rRGAgAhARwAAAAQz1jM4AVCAjxdAC3ghPRhMV9LuKkoVGTLZhVb8trZFEf0VpwoPeInSJLR6BrRp8gtUTnybH0+6tqwkWgyfbJBjtMASpdd"
    "bWeNM1kyjqlvCj1VPEzPLW+xPn6IVZT2ysQnyKfnJhECOoq6xK8Aw8+cSBaXwQIcqB/su5uBi5S4bYnHtpuxpPAKOHdvmTi5g7xK5NZTTiApxSC3MLeWJzma"
    "AHbo6wLXwZjup5hpoFhKYdxfQOwflih0/57XOTS/yB9k7Fle0W35ofQN+XK+PvhZxstOzyyt4w5NbhHEXx2LKvOrajaTWXjlTahhbrWdQEFLQcsjvWNFPgda"
    "NRYe+rc1N+TuuhHgFYZtbsVsA+oyebtdWm+zvBuwUdLeOc9Om2vjSufpxDuVqbFVRWh4ubGavW4w8ZtlVA6Kqr0GWAg62gWa0jlk30pIGTxfoEb7OWPxlYSi"
    "8L/17VhCz75wo5re/ZoKCYwADXkv8CFiMzGuBPuQWgzCtARk6RG2WNyV6GdEUvSNDGjJTeSYJ46sKekpD6HXxtvQeymRURWpGi7n8F3XLFZEEFgteSGcBzgt"
    "nl/j/0gzDI+2VRot6OWqnDSDG1CzU9GxHKT0hytBtEfeG/UJrgeJL3eIKIeyW6XCwohRkbsGOQnIYkD5pZIYeUnOszBNjvO6uWIpZ5PuYTfztV8nitjeejvU"
    "JcyT9RfQTDqbzUpliN5LS4b2hR7ylUmx0fZKPN4AMG7ccpOhLlOdxYIsqjRYSEPmgNjdM9/eAEHVuhNY6eegAMVJNXfHEqBZAAHYBMMKAABhKNehscRn+wIA"
    "AAAABFla"
)

_ITEMS += json.loads(lzma.decompress(base64.b64decode(_PACKED)).decode("utf-8"))
