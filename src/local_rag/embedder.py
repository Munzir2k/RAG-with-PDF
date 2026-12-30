"""Text -> vectors of 384 numbers. Similar meanings get similar vectors."""
import json
import time

import numpy as np
import torch
from sentence_transformers import SentenceTransformer

from local_rag.config import load_config


class Embedder:
    def __init__(self, cfg):
        self.cfg = cfg["embedder"]
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = SentenceTransformer(self.cfg["model"], device=self.device)

    def embed_passages(self, texts):
        return self.model.encode(texts, batch_size=self.cfg["batch_size"],
                                 normalize_embeddings=True, convert_to_numpy=True)

    def embed_query(self, question):
        return self.embed_passages([self.cfg["query_prefix"] + question])[0]

    def count_too_long(self, texts):
        """How many texts are longer than the model can read (the rest is ignored)."""
        ids = self.model.tokenizer(texts, truncation=False, verbose=False)["input_ids"]
        return sum(len(i) > self.model.max_seq_length for i in ids)


def load_chunks(cfg):
    with open(cfg["paths"]["chunks"], encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def demo(embedder):
    question = "How do plants make food?"
    sentences = ["Leaves use sunlight to turn water and carbon dioxide into sugar.",
                 "Plants need to be watered twice a week.",
                 "The bank raised its interest rates again."]
    scores = embedder.embed_passages(sentences) @ embedder.embed_query(question)
    print(f"Question: {question}")
    for score, sentence in sorted(zip(scores, sentences), reverse=True):
        print(f"  {score:.3f}  {sentence}")


def main():
    cfg = load_config()
    embedder = Embedder(cfg)
    print(f"Model: {cfg['embedder']['model']} on {embedder.device}\n")
    demo(embedder)

    texts = [c["text"] for c in load_chunks(cfg)]
    start = time.perf_counter()
    vectors = embedder.embed_passages(texts)
    seconds = time.perf_counter() - start
    np.save(cfg["paths"]["vectors"], vectors)

    print(f"\n{len(texts)} chunks -> vectors {vectors.shape} in {seconds:.1f} s")
    print(f"First vector starts with {np.round(vectors[0][:5], 3)}, "
          f"length {np.linalg.norm(vectors[0]):.3f}")
    print(f"Chunks too long for the model: {embedder.count_too_long(texts)}")


if __name__ == "__main__":
    main()
