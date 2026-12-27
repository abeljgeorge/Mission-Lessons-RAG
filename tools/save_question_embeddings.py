"""Save the embeddings of every question the app offers (stage 7, D-061).

    python tools/save_question_embeddings.py

The free tier allows 1,000 embedding requests a day, and each text counts as one. With this file the app makes
none at the start and none when someone picks an offered question. Run it again after changing questions.py,
OVERVIEW_QUERY or EMBEDDING_MODEL: only new texts are embedded, and ones no longer used are dropped.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import questions  # noqa: E402
import rag_system  # noqa: E402
from config import EMBEDDING_MODEL, OVERVIEW_QUERY, QUESTION_EMBEDDINGS_PATH  # noqa: E402


def wanted():
    """Each question, the search wording of those that have one, and the text that ranks summary passages."""
    texts = [t for q in questions.ALL for t in (q.text, q.search) if t] + [OVERVIEW_QUERY]
    return list(dict.fromkeys(texts))


def main():
    texts = wanted()
    before = len([t for t in texts if t in rag_system.saved_embeddings()])
    vectors = np.array(rag_system.embed_texts(texts, "RETRIEVAL_QUERY"), dtype="float32")
    np.savez_compressed(QUESTION_EMBEDDINGS_PATH, model=EMBEDDING_MODEL, texts=np.array(texts), vectors=vectors)
    print(f"{len(texts)} texts saved, {len(texts) - before} of them new: {QUESTION_EMBEDDINGS_PATH}")


if __name__ == "__main__":
    main()
