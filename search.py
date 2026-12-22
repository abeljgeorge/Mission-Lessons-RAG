"""Keyword search (BM25) and the fusion that combines it with embedding search (D-024).

Embedding search finds passages with the same meaning, but in these reports many
passages are about the same topic (thrusters, trajectory, small forces), so their
distances sit close together and the one with the exact fact can rank 10th.
Keyword search ranks passages that share the question's rarer words, such as
"underestimated" and "factor", which is often where the fact is. Reciprocal rank
fusion adds the two rankings, so a passage near the top of either one comes up.
"""

import math
import re
from collections import Counter

# Common question words that say nothing about which passage answers it.
STOP_WORDS = set(
    "a an and are as at be by did do does for from had has have how in is it its of on or "
    "that the their this to was were what when which who why with".split()
)
RRF_K = 60  # the usual constant: dampens the gap between rank 1 and rank 2


def tokenize(text):
    """Lowercase words and numbers, keeping decimals like 4.45 whole."""
    return [w for w in re.findall(r"[a-z0-9]+(?:\.[0-9]+)?", text.lower()) if w not in STOP_WORDS]


def chunk_body(document):
    """The chunk text without its label line ("Mars Climate Orbiter report, page 16. ...").

    The label repeats in every chunk of a report, so it only adds noise to keyword scores.
    """
    return document.split("\n", 1)[1] if "\n" in document else document


class KeywordIndex:
    """BM25 over every chunk in the collection. Built in memory; a few hundred chunks take milliseconds."""

    def __init__(self, ids, documents, k1=1.5, b=0.75):
        self.ids = ids
        self.k1, self.b = k1, b
        self.docs = [Counter(tokenize(chunk_body(d))) for d in documents]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.avg_length = sum(self.lengths) / max(len(self.lengths), 1)
        df = Counter(word for d in self.docs for word in d)
        n = len(self.docs)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()}

    @classmethod
    def from_collection(cls, collection):
        data = collection.get(include=["documents"])
        return cls(data["ids"], data["documents"])

    def rank(self, query):
        """Chunk ids, best match first. Chunks sharing no word with the query are left out."""
        words = tokenize(query)
        scores = []
        for id_, tf, length in zip(self.ids, self.docs, self.lengths):
            score = 0.0
            for w in words:
                if w in tf:
                    norm = tf[w] + self.k1 * (1 - self.b + self.b * length / self.avg_length)
                    score += self.idf[w] * tf[w] * (self.k1 + 1) / norm
            if score > 0:
                scores.append((score, id_))
        return [id_ for _, id_ in sorted(scores, key=lambda s: -s[0])]


def fuse(*rankings):
    """Reciprocal rank fusion: each list adds 1 / (RRF_K + rank) to a chunk's score."""
    scores = Counter()
    for ranking in rankings:
        for rank, id_ in enumerate(ranking, 1):
            scores[id_] += 1 / (RRF_K + rank)
    return [id_ for id_, _ in scores.most_common()]
