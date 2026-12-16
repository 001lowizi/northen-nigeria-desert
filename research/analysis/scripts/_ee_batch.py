"""
Phase 03 helper - safe multi-aggregation getInfo.

Earth Engine rejects large payloads with "Too many concurrent aggregations"
when a single ee.Dictionary.getInfo() fans out to more than roughly 6-8
reduceRegion nodes at once. The pilot window passed with 13 by luck; the first
scaled window failed. Anything that reports many zones at once goes through
`batched()` so at most `size` aggregations are in flight per request.

Each chunk is a separate getInfo, so the composite graph is walked more than
once. That is cheap here (one window is ~5 s) and costs no more quota than the
chunking itself requires.
"""

import ee


def batched(ee_dict, size=5):
    """Evaluate an ee.Dictionary in sequential chunks of `size` keys."""
    items = list(ee_dict.items())
    out = {}
    for i in range(0, len(items), size):
        chunk = dict(items[i:i + size])
        out.update(ee.Dictionary(chunk).getInfo())
    return out
