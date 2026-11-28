"""Embed each index record's search text with a small model the website can also run in the browser
(transformers.js), and write int8 vectors next to the index.

  python pipeline/embed.py            -> data/vectors.bin (int8, row-major, index order) + data/vectors.json
The text embedded is the atlas's abstracted, topic-light fields (EMBED_FIELDS in pipeline/publish.py), so
nearest neighbours tend to share structure (the same kind of story, design or plot) rather than topic.
"""
import json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
MODEL = "BAAI/bge-small-en-v1.5"            # browser twin: Xenova/bge-small-en-v1.5 (CLS pooling, normalized)
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


def main():
    sys.path.insert(0, str(ROOT / "pipeline"))
    from publish import embed_text
    from sentence_transformers import SentenceTransformer
    rows = [json.loads(l) for l in open(ROOT / "data" / "index.jsonl")]
    m = SentenceTransformer(MODEL)
    v = m.encode([embed_text(r) for r in rows], batch_size=64, normalize_embeddings=True, show_progress_bar=False)
    q = np.clip(np.round(v * 127), -127, 127).astype(np.int8)
    (ROOT / "data" / "vectors.bin").write_bytes(q.tobytes())
    (ROOT / "data" / "vectors.json").write_text(json.dumps({"model": "Xenova/bge-small-en-v1.5", "dim": int(q.shape[1]),
                                                           "n": len(rows), "query_prefix": QUERY_PREFIX, "ids": [r["id"] for r in rows]}))
    print("embedded", len(rows), "records,", q.nbytes // 1024, "KB")


if __name__ == "__main__":
    main()
