"""Question -> the chunks whose vectors are closest to it."""

import textwrap

import faiss
import numpy as np

from local_rag.config import load_config
from local_rag.embedder import Embedder, load_chunks

class Searcher:
    def __init__(self, cfg):
        self.top_k = cfg["search"]["top_k"]
        self.chunks = load_chunks(cfg)
        vectors = np.load(cfg["paths"]["vectors"])
        if len(vectors) != len(self.chunks):
            raise RuntimeError("Chunks and vectors don't match. Run python -m local_rag.embedder.")

        self.index =  faiss.IndexFlatIP(vectors.shape[1]) # inner product = cosine similarity for normalized vectors
        self.index.add(vectors)
        self.embedder = Embedder(cfg)

    def search(self, question, top_k=None):
        """Returns the best chunks, best first, each with its score."""
        k = min(top_k or self.top_k, len(self.chunks))
        query = self.embedder.embed_query(question).reshape(1, -1)
        scores, ids = self.index.search(query, k)
        return [{**self.chunks[i], "score": float(s)} for s, i in zip(scores[0], ids[0])]

def main():
    searcher = Searcher(load_config())
    print(f"{len(searcher.chunks)} chunks ready, Press Enter on an empty line to stop.")
    while question := input("\nQuestion: ").strip():
        for rank, hit in enumerate(searcher.search(question), start=1):
            print(f"\n{rank}. score {hit['score']:.3f} {hit['source']}, page {hit['page']}")
            print(textwrap.indent(textwrap.fill(hit["text"][:300],90), " "))

if __name__ == "__main__":
    main()
