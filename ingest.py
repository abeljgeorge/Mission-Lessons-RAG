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
from config import (
    CHUNK_OVERLAP, CHUNK_SIZE, DATA_DIR, EMBED_BATCH_SIZE, EMBED_TEXTS_PER_MINUTE, FIGURES_PATH, REPORTS,
)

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


# --- Reports whose words come from a plain-text version (Apollo 13, D-006 and D-029) ---


def read_text_lines(report):
    """The plain text's lines for the chapters in scope, with duplicates dropped and errata applied."""
    with open(report["text"], encoding="utf-8-sig") as f:
        lines = f.read().splitlines()

    first, last = report["text_lines"]
    keep = [True] * len(lines)
    for dup_start, dup_end, original_start in report.get("duplicate_lines", []):
        n = dup_end - dup_start + 1
        copy = [l.rstrip() for l in lines[dup_start - 1 : dup_end]]
        original = [l.rstrip() for l in lines[original_start - 1 : original_start - 1 + n]]
        if copy != original:
            raise ValueError(f"{report['id']}: lines {dup_start}-{dup_end} no longer repeat lines from {original_start}")
        for i in range(dup_start - 1, dup_end):
            keep[i] = False

    end = last if last is not None else len(lines)
    text = "\n".join(l for i, l in enumerate(lines[first - 1 : end], first - 1) if keep[i])
    # Every U+FFFD in this text is a lost degree sign ("-297\ufffd F").
    text = text.replace("\ufffd", "°")
    for wrong, right, page, why in report.get("errata", []):
        if text.count(wrong) != 1:
            raise ValueError(f"{report['id']}: erratum {wrong!r} (p. {page}, {why}) found {text.count(wrong)} times")
        text = text.replace(wrong, right)
    return text


def unwrap(paragraph, vocabulary):
    """Join a paragraph's lines, deciding what a hyphen at a line end was:
    - a split word if the joined word is in the report ("acci-/dent" -> "accident");
    - a real hyphen if the hyphenated form is in the report, or both halves are words and
      the joined one isn't ("Earth-/return" -> "Earth-return");
    - otherwise a split word ("thermo-/static" -> "thermostatic")."""
    def join(m):
        left, right = m.group(1), m.group(2)
        joined, hyphenated = (left + right).lower(), f"{left}-{right}".lower()
        if joined in vocabulary:
            return left + right
        # Halves of 3 letters or fewer are often fragments that happen to be abbreviations ("typ-/ical").
        both_words = len(left) > 3 and left.lower() in vocabulary and right.lower() in vocabulary
        if hyphenated in vocabulary or both_words:
            return f"{left}-{right}"
        return left + right

    paragraph = re.sub(r"(\w+)-[ \t]*\n[ \t]*(\w+)", join, paragraph)
    return re.sub(r"\s+", " ", paragraph).strip()


def shingles(text, n=3):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {tuple(words[i : i + n]) for i in range(len(words) - n + 1)}


def align_to_pages(paragraphs, page_texts):
    """Give each paragraph the PDF page whose scanned text shares most of its 3-word sequences.

    Pages may only stay the same or go up, because the plain text follows the PDF's order.
    Without that rule, timeline entries that appear in both Table 4-II (pp. 138-142) and the
    Part 4 summary (pp. 143-146) match the wrong copy. Solved by dynamic programming:
    the best total match with page numbers never decreasing. Paragraphs that match nothing
    (headings like "Determinations", or "ASSESSMENT" scanned as "ASSESSmNT") take the page
    of the next paragraph that does match, since a heading starts what follows it.

    Returns [(page, score)] where score is the share of the paragraph's sequences found on that page.
    """
    page_numbers = sorted(page_texts)
    page_grams = [shingles(page_texts[p]) for p in page_numbers]
    para_grams = [shingles(p) for p in paragraphs]
    scores = [[len(g & pg) / len(g) if g else 0.0 for pg in page_grams] for g in para_grams]

    n_pages = len(page_numbers)
    best = [0.0] * n_pages  # best total so far, ending on page j
    back = []
    for row in scores:
        running, running_j, choice, new = -1.0, 0, [], []
        for j in range(n_pages):
            if best[j] > running:
                running, running_j = best[j], j
            new.append(running + row[j])
            choice.append(running_j)
        best = new
        back.append(choice)
    j = max(range(n_pages), key=lambda k: best[k])
    path = []
    for i in range(len(paragraphs) - 1, -1, -1):
        path.append(j)
        j = back[i][j]
    path.reverse()

    result = [(page_numbers[j], scores[i][j]) for i, j in enumerate(path)]
    next_page = None
    for i in range(len(result) - 1, -1, -1):
        if result[i][1] == 0:
            result[i] = (next_page or result[i][0], 0.0)
        else:
            next_page = result[i][0]
    return result


SECTION_PATTERNS = {
    "chapter": re.compile(r"^CHAPTER (\d+)\b"),  # the title follows on the same unwrapped line
    "part": re.compile(r"^PART (\d+)\.? +(.+)$"),
    "finding": re.compile(r"^(\d+)\. Findings?$"),
    "recommendation": re.compile(r"^(\d+)\. "),
}


ACRONYMS = {"Ksc", "Msc", "Csm", "Sm", "Lm", "Cm", "Nr", "Lox", "Rcs", "Sps", "Ac", "Dc", "Cddt", "Liof"}


def sentence_case(heading):
    """'TESTING AT KSC' -> 'Testing at KSC'."""
    words = heading.lower().split()
    words = [w.upper() if w.capitalize() in ACRONYMS else w for w in words]
    return " ".join(words)[:1].upper() + " ".join(words)[1:]


def section_label(state):
    """'Chapter 5, part 2 (Assessment of accident), finding 4' from the current headings."""
    label = f"Chapter {state['chapter']}" if state.get("chapter") else ""
    if state.get("part"):
        label += f", part {state['part']} ({sentence_case(state['part_title'])})"
    if state.get("topic"):
        label += f", {sentence_case(state['topic'])}"
    if state.get("finding"):
        label += f", finding {state['finding']}"
    return label


def number_recommendations(records):
    """Say in the section name how many recommendations there are: "part 4 (Recommendations, 9 in total)" (D-060).

    They take two pages, so no passage shows them all, and the answer model rightly won't count a list it
    can't see whole (t27). The numbers are the report's own; the build stops if they aren't 1, 2, 3 ...
    """
    part = [r for r in records if r["section"].endswith("(Recommendations)")]
    numbers = [int(m.group(1)) for r in part if (m := SECTION_PATTERNS["recommendation"].match(r["text"].strip()))]
    if not numbers or numbers != list(range(1, len(numbers) + 1)):
        raise ValueError(f"The recommendations aren't numbered in order: {numbers}")
    for r in part:
        r["section"] = r["section"].replace("(Recommendations)", f"(Recommendations, {len(numbers)} in total)")


def text_report_chunks(report):
    """Apollo 13: paragraphs from the plain text, each given its PDF page, then chunked per page."""
    text = read_text_lines(report)
    raw_paragraphs = [p for p in re.split(r"\n[ \t]*\n", text) if p.strip()]
    # The report's own spellings, from words that aren't split across a line break.
    # (Joining the splits first would put every joined form in the list, so nothing could be tested.)
    unsplit = re.sub(r"\w+-[ \t]*\n[ \t]*\w+", " ", text).lower()
    vocabulary = set(re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", unsplit))
    vocabulary |= {part for word in list(vocabulary) for part in word.split("-")}
    vocabulary |= set(report.get("hyphenated_words", []))
    paragraphs = [unwrap(p, vocabulary) for p in raw_paragraphs]

    first_page, last_page = report["pdf_pages"]
    pdf_pages = {p["pdf_page"]: p for p in read_pdf_pages(report["pdf"])}
    page_texts = {n: pdf_pages[n]["text"] for n in range(first_page, last_page + 1)}
    alignment = align_to_pages(paragraphs, page_texts)

    # Track chapter, part, topic heading and finding number while reading in order.
    state, records = {}, []
    for para, (page, score) in zip(paragraphs, alignment):
        line = para.strip()
        if m := SECTION_PATTERNS["chapter"].match(line):
            state = {"chapter": int(m.group(1))}
        elif m := SECTION_PATTERNS["part"].match(line):
            state = {"chapter": state.get("chapter"), "part": int(m.group(1)), "part_title": m.group(2).strip()}
        elif m := SECTION_PATTERNS["finding"].match(line):
            state["finding"] = int(m.group(1))
        elif line.isupper() and len(line) > 3 and not re.match(r"^\d", line) and state.get("part"):
            state["topic"] = line
            state.pop("finding", None)
        records.append({"text": para, "pdf_page": page, "score": round(score, 2), "section": section_label(state),
                        "chapter": state.get("chapter"), "part": state.get("part"), "finding": state.get("finding")})
    number_recommendations(records)
    return pdf_pages, records


def chunks_for_report(report):
    """Chunks of one report, each kept within one page, with metadata."""
    if report.get("text"):
        return chunks_from_text_report(report)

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


def chunks_from_text_report(report):
    """Group consecutive paragraphs with the same page and section, then chunk each group."""
    pdf_pages, records = text_report_chunks(report)
    groups = []
    for r in records:
        key = (r["pdf_page"], r["section"])
        if groups and groups[-1]["key"] == key:
            groups[-1]["paragraphs"].append(r["text"])
        else:
            groups.append({"key": key, "record": r, "paragraphs": [r["text"]]})

    chunks, per_page = [], {}
    for g in groups:
        page, section = g["key"]
        r = g["record"]
        header = f"{report['label']}, page {page}" + (f". {section}" if section else "")
        for body in chunk_text("\n\n".join(g["paragraphs"]), CHUNK_SIZE, CHUNK_OVERLAP):
            n = per_page.get(page, 0)
            per_page[page] = n + 1
            metadata = {
                "source": report["label"],
                "report": report["id"],
                "mission": report["mission"],
                "pdf_page": page,
                "section": section,
                "kind": "text",
            }
            for key in ("chapter", "part", "finding"):
                if r.get(key) is not None:
                    metadata[key] = r[key]
            chunks.append({"id": f"{report['id']}-p{page:03d}-c{n:02d}", "text": f"{header}\n{body}", "metadata": metadata})

    # What was used, for review: every paragraph with its page and how well it matched.
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    with open(os.path.join(PROCESSED_DIR, f"{report['id']}_alignment.json"), "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=1)
    first, last = report["pdf_pages"]
    pages = [pdf_pages[n] for n in range(first, last + 1)]
    return pages, chunks


def figure_chunks(report):
    """One chunk per figure whose description has been reviewed by hand (D-013, D-053)."""
    with open(FIGURES_PATH, encoding="utf-8") as f:
        figures = [x for x in json.load(f) if x["report"] == report["id"]]
    chunks, per_page = [], {}
    for figure in figures:
        page = figure["page"]
        n = per_page.get(page, 0)
        per_page[page] = n + 1
        if not figure.get("reviewed"):
            continue
        name = f"Figure {figure['number']}" if figure["number"] else "Photo"
        section = f"{name}: {figure['caption'].rstrip('.')}"
        body = f"{section}. {figure['description']}"
        if figure["labels"]:
            body += f" Labels: {'; '.join(figure['labels'])}."
        chunks.append({
            "id": f"{report['id']}-p{page:03d}-f{n:02d}",
            "text": f"{report['label']}, page {page}. {section}\n{body}",
            "metadata": {"source": report["label"], "report": report["id"], "mission": report["mission"],
                         "pdf_page": page, "section": section, "kind": "figure", "figure": figure["id"]},
        })
    print(f"  {len(chunks)} of {len(figures)} figure images are reviewed and go in the index.")
    return chunks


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
        pages, chunks = chunks_for_report(report)
        chunks += figure_chunks(report)
        save_processed(report, pages, chunks)
        print(f"  {len(pages)} pages, {len(chunks)} chunks.")
        if collection is not None:
            index_chunks(collection, report, chunks, rebuild=args.rebuild)

    if collection is not None:
        print(f"Index now holds {collection.count()} chunks.")


if __name__ == "__main__":
    main()
