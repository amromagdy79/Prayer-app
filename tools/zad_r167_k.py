"""Part of r167-r180. Loaded by tools/zad_r167_r175_all.py; each patch asserts its own anchors."""
import base64, json, lzma

_PACKED = (
    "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"
)
_ITEMS.extend(json.loads(lzma.decompress(base64.b64decode(_PACKED)).decode("utf-8")))
