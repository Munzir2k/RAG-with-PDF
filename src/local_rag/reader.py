"""PDF files -> a list of pages: {"source", "page", "text"}."""
import re
import pymupdf

from local_rag.config import load_config

# default text flags, but split joined letters such as "fi" into "f" + "i"
FLAGS = pymupdf.TEXTFLAGS_TEXT & ~pymupdf.TEXT_PRESERVE_LIGATURES


def clean(text):
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)   # "retrie-\nval" -> "retrieval"
    text = re.sub(r"[ \t]+", " ", text)            # many spaces -> one
    text = re.sub(r" ?\n ?", "\n", text)           # no spaces around line breaks
    text = re.sub(r"\n{3,}", "\n\n", text)         # many blank lines -> one
    return text.strip()


def read_pdf(path):
    with pymupdf.open(path) as doc:
        return [{"source": path.name, "page": i, "text": clean(page.get_text(flags=FLAGS))}
                for i, page in enumerate(doc, start=1)]


def read_folder(folder):
    pages = []
    for path in sorted(folder.glob("*.pdf")):
        try:
            pages += read_pdf(path)
        except Exception as e:                     # one bad file must not stop the rest
            print(f"SKIPPED {path.name}: {e}")
    return pages


def main():
    cfg = load_config()
    pages = read_folder(cfg["paths"]["pdf_dir"])
    if not pages:
        print(f"No readable PDFs in {cfg['paths']['pdf_dir']}")
        return

    for name in sorted({p["source"] for p in pages}):
        mine = [p for p in pages if p["source"] == name]
        empty = [p["page"] for p in mine if len(p["text"]) < cfg["reader"]["min_chars"]]
        chars = sum(len(p["text"]) for p in mine)
        print(f"{name}: {len(mine)} pages, {chars} characters, almost empty pages: {empty}")

    sample = max(pages, key=lambda p: len(p["text"]))
    print(f"\n--- sample: {sample['source']} page {sample['page']} ---")
    print(sample["text"][:600])


if __name__ == "__main__":
    main()
