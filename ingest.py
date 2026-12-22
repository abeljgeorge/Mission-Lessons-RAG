"""Build the search index from the reports in data/.

Usage (from the project root):
    python ingest.py                  # bring every report's chunks up to date
    python ingest.py --report mco     # only this report
    python ingest.py --rebuild        # re-embed everything, even unchanged chunks
    python ingest.py --dry-run        # write the chunks to data/processed/ without calling Gemini

Every chunk comes from one PDF page and carries its report, page and section,
so answers can cite the page (D-005). Only chunks that are missing or whose text
changed are embedded, so a rerun after a quota stop carries on where it stopped,
and adding a report doesn't re-embed the others (free quota, D-023).
"""

import argparse
import json
import os
import re
import time

import pypdfium2

from chunking import chunk_text
from config import CHUNK_OVERLAP, CHUNK_SIZE, DATA_DIR, EMBED_BATCH_SIZE, EMBED_TEXTS_PER_MINUTE, REPORTS

PROCESSED_DIR = os.path.join(DATA_DIR, "processed")


def read_pdf_pages(path):
    """Text of every page: [{"pdf_page": 1, "printed_page": 1 or None, "text": ...}]."""
    pdf = pypdfium2.PdfDocument(path)
    pages = []
    for i in range(len(pdf)):
        raw = pdf[i].get_textpage().get_text_range()
        text, printed = clean_page_text(raw)
        pages.append({"pdf_page": i + 1, "printed_page": printed, "text": text})
    pdf.close()
    return pages


def clean_page_text(raw):
    """Returns (text, printed_page_number). Unwraps lines into running text.

    - The page number printed at the top is taken off and returned separately.
    - PDFium marks a hyphen at a line break as U+FFFE ("Newton\\ufffe\\r\\nseconds"),
      so it becomes "-" and the two halves are joined.
    - Figure captions lose their first letter in this PDF ("igure 4"); it's put back.
    - Bullets stay on their own line; every other line break becomes a space.
    """
    lines = [line.strip() for line in raw.replace("\r\n", "\n").split("\n")]
    lines = [line for line in lines if line]
    printed = None
    if lines and re.fullmatch(r"\d{1,3}", lines[0]):
        printed = int(lines.pop(0))

    text = "\n".join(lines)
    text = re.sub(r"\ufffe\n?", "-", text)
    text = re.sub(r"(?m)^igure (\d)", r"Figure \1", text)
    text = re.sub(r"\n(?!•)", " ", text)
    text = re.sub(r"[ \t]+", " ", text).strip()
    return text, printed


def section_for(report, pdf_page):
    name = ""
    for start, _, section in report.get("sections", []):
        if start <= pdf_page:
            name = section
    return name


def check_sections(report, pages):
    """Fail loudly if a section heading isn't on the page config.py says."""
    by_page = {p["pdf_page"]: re.sub(r"\s+", " ", p["text"]) for p in pages}
    for start, heading, _ in report.get("sections", []):
        if heading not in by_page.get(start, ""):
            raise ValueError(f"{report['id']}: heading {heading!r} not found on PDF page {start}")


def chunks_for_report(report):
    """Chunks of one report, each kept within one page, with metadata."""
    if report.get("text"):
        # Apollo 13: words from the plain text, pages from the PDF (D-006). Stage 2.
        raise NotImplementedError(f"{report['id']}: plain-text reports are added in stage 2")

    pages = read_pdf_pages(report["pdf"])
    check_sections(report, pages)
    skip = set(report.get("skip_pages", []))

    chunks = []
    for page in pages:
        if page["pdf_page"] in skip or not page["text"]:
            continue
        section = section_for(report, page["pdf_page"])
        # The label line goes into the embedded text, so search and the answer model
        # both see which report, page and section an excerpt is from.
        header = f"{report['label']}, page {page['pdf_page']}" + (f". {section}" if section else "")
        for n, body in enumerate(chunk_text(page["text"], CHUNK_SIZE, CHUNK_OVERLAP)):
            metadata = {
                "source": report["label"],
                "report": report["id"],
                "mission": report["mission"],
                "pdf_page": page["pdf_page"],
                "section": section,
                "kind": "text",
            }
            if page["printed_page"] is not None:
                metadata["printed_page"] = page["printed_page"]
            chunks.append({
                "id": f"{report['id']}-p{page['pdf_page']:03d}-c{n:02d}",
                "text": f"{header}\n{body}",
                "metadata": metadata,
            })
    return pages, chunks


def save_processed(report, pages, chunks):
    """Keep what was indexed, so it can be read and checked without the database."""
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    with open(os.path.join(PROCESSED_DIR, f"{report['id']}_pages.json"), "w", encoding="utf-8") as f:
        json.dump(pages, f, ensure_ascii=False, indent=1)
    with open(os.path.join(PROCESSED_DIR, f"{report['id']}_chunks.jsonl"), "w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")


def index_chunks(collection, report, chunks, rebuild=False):
    """Embed the chunks that are missing or changed; drop indexed chunks that no longer exist."""
    from rag_system import embed_texts  # needs the API key, so only imported when embedding

    indexed = collection.get(where={"report": report["id"]}, include=["documents", "metadatas"])
    current = {c["id"]: c for c in chunks}
    up_to_date = set() if rebuild else {
        id_ for id_, doc, meta in zip(indexed["ids"], indexed["documents"], indexed["metadatas"])
        if id_ in current and doc == current[id_]["text"] and meta == current[id_]["metadata"]
    }
    stale = [id_ for id_ in indexed["ids"] if id_ not in up_to_date]
    if stale:
        collection.delete(ids=stale)
        print(f"  Removed {len(stale)} old or changed chunks.")
    todo = [c for c in chunks if c["id"] not in up_to_date]
    print(f"  {len(up_to_date)} chunks already indexed, {len(todo)} to embed.")

    # Stay under the free tier's per-minute limit (each text counts as one request).
    seconds_per_batch = 60 * EMBED_BATCH_SIZE / EMBED_TEXTS_PER_MINUTE
    for i in range(0, len(todo), EMBED_BATCH_SIZE):
        started = time.monotonic()
        batch = todo[i : i + EMBED_BATCH_SIZE]
        embeddings = embed_texts([c["text"] for c in batch], task_type="RETRIEVAL_DOCUMENT")
        collection.add(
            ids=[c["id"] for c in batch],
            documents=[c["text"] for c in batch],
            embeddings=embeddings,
            metadatas=[c["metadata"] for c in batch],
        )
        print(f"  Embedded {min(i + EMBED_BATCH_SIZE, len(todo))}/{len(todo)}")
        if i + EMBED_BATCH_SIZE < len(todo):
            time.sleep(max(0, seconds_per_batch - (time.monotonic() - started)))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--report", choices=[r["id"] for r in REPORTS], help="only this report")
    parser.add_argument("--rebuild", action="store_true", help="re-embed every chunk, even unchanged ones")
    parser.add_argument("--dry-run", action="store_true", help="write chunks to data/processed/, don't embed")
    args = parser.parse_args()

    collection = None
    if not args.dry_run:
        import chromadb

        from config import CHROMA_PATH, COLLECTION_NAME

        collection = chromadb.PersistentClient(path=CHROMA_PATH).get_or_create_collection(
            COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
        )

    for report in REPORTS:
        if args.report and report["id"] != args.report:
            continue
        print(f"{report['label']}:")
        try:
            pages, chunks = chunks_for_report(report)
        except NotImplementedError as e:
            print(f"  Skipped: {e}")
            continue
        save_processed(report, pages, chunks)
        print(f"  {len(pages)} pages, {len(chunks)} chunks.")
        if collection is not None:
            index_chunks(collection, report, chunks, rebuild=args.rebuild)

    if collection is not None:
        print(f"Index now holds {collection.count()} chunks.")


if __name__ == "__main__":
    main()
