Part of [[RAG - How it works]].

> [!abstract] Goal Turn each PDF into a list of clean pages: `{"source", "page", "text"}`.

Keeping the file name and page number from the start is what makes ==page citations== possible later.

## Core code

```
FLAGS = pymupdf.TEXTFLAGS_TEXT & ~pymupdf.TEXT_PRESERVE_LIGATURES
def read_pdf(path):    with pymupdf.open(path) as doc:        return [{"source": path.name, "page": i, "text": clean(page.get_text(flags=FLAGS))}                for i, page in enumerate(doc, start=1)]
```

`clean()` is my own function in `reader.py`.

## Why the text needs cleaning

|Problem in the PDF|Fix|
|---|---|
|"fi" stored as one joined character, so a search for "find" misses it|Turn off `TEXT_PRESERVE_LIGATURES`|
|A word split across two lines: `retrie-` / `val`|Join the two halves|
|Extra spaces and blank lines|Reduce them with regex|
|A scanned page with no text|Flag it, because it needs OCR|

> [!warning] Side effect Joining split words also removes real hyphens at the end of a line: `low-` / `level` becomes `lowlevel`.

## Run and check

```
python -m local_rag.reader
```

- [ ] The page count matches the PDF viewer
- [ ] The sample reads in the right order, also with two columns
- [ ] Only blank or scanned pages are listed as almost empty

## Setup errors I hit

> [!bug]- `The 'ssl' module is unavailable` pip couldn't download over HTTPS. Usual cause with conda on Windows: the environment isn't properly activated. Check with `python -c "import ssl; print(ssl.OPENSSL_VERSION)"`.

> [!bug]- `error in hand-gesture-recognition setup command` A `setup.py` from my gesture project was in the folder. Deleting it fixed this. `pyproject.toml` does that job.

> [!bug]- `No module named 'local_rag'` The package files didn't exist yet. Python needs `src/local_rag/__init__.py`, then `python -m pip install -e .`