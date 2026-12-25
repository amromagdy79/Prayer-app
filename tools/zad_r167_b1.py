"""Part of r167-r176. Loaded by tools/zad_r167_r175_all.py; each patch asserts its own anchors."""
import base64, json, lzma

_PACKED = (
    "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"
    "Wg=="
)
_ITEMS.extend(json.loads(lzma.decompress(base64.b64decode(_PACKED)).decode("utf-8")))
