"""Pages -> small overlapping chunks, saved as one JSON object per line."""
import argparse
import json
import re

from local_rag.config import load_config
from local_rag.reader import read_folder


def split_sentences(text, max_words):
    """Text -> sentences. A 'sentence' longer than max_words (tables, code) is cut."""
    pieces = []
    for sentence in re.split(r"(?<=[.!?])\s+", " ".join(text.split())):
        words = sentence.split()
        for i in range(0, len(words), max_words):
            pieces.append(words[i:i + max_words])
    return pieces


def chunk_text(text, max_words, overlap_words):
    chunks, current = [], []                       # current = sentences in the open chunk
    for sentence in split_sentences(text, max_words):
        if current and sum(map(len, current)) + len(sentence) > max_words:
            chunks.append(current)
            # start the next chunk with the last sentences of this one
            room = min(overlap_words, max_words - len(sentence))
            tail = []
            for old in reversed(current):
                if sum(map(len, tail)) + len(old) > room:
                    break
                tail.insert(0, old)
            current = tail
        current = current + [sentence]
    if current:
        chunks.append(current)
    return [" ".join(word for sentence in chunk for word in sentence) for chunk in chunks]


def make_chunks(pages, max_words, overlap_words):
    chunks = []
    for page in pages:
        for text in chunk_text(page["text"], max_words, overlap_words):
            chunks.append({"id": len(chunks), "source": page["source"],
                           "page": page["page"], "text": text})
    return chunks


def main():
    cfg = load_config()
    parser = argparse.ArgumentParser()
    parser.add_argument("--size", type=int, default=cfg["chunker"]["max_words"])
    parser.add_argument("--overlap", type=int, default=cfg["chunker"]["overlap_words"])
    args = parser.parse_args()
    if not 0 <= args.overlap < args.size:
        parser.error("overlap must be 0 or more, and smaller than size")

    chunks = make_chunks(read_folder(cfg["paths"]["pdf_dir"]), args.size, args.overlap)
    if not chunks:
        print("No text found. Run python -m local_rag.reader first.")
        return
    with open(cfg["paths"]["chunks"], "w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    sizes = [len(c["text"].split()) for c in chunks]
    print(f"size={args.size} overlap={args.overlap}: {len(chunks)} chunks, "
          f"words min {min(sizes)}, average {sum(sizes) / len(sizes):.0f}, max {max(sizes)}")

    # show two neighbouring chunks from the same page
    for a, b in zip(chunks, chunks[1:]):
        if (a["source"], a["page"]) == (b["source"], b["page"]):
            print(f"\n{a['source']} page {a['page']}")
            print(f"[chunk {a['id']} ends with]   ...{a['text'][-300:]}")
            print(f"[chunk {b['id']} starts with] {b['text'][:300]}...")
            break


if __name__ == "__main__":
    main()
