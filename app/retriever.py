from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re

def chunks(text: str, size: int = 900, overlap: int = 150):
    text = re.sub(r"\\s+", " ", text).strip()
    if not text:
        return []
    out, start = [], 0
    while start < len(text):
        end = min(len(text), start + size)
        out.append(text[start:end])
        if end == len(text):
            break
        start = max(start + 1, end - overlap)
    return out

class CaseIndex:
    def __init__(self, cases: list[dict]):
        self.cases = {c["case_id"]: c for c in cases}
        self.docs = []
        for case in cases:
            for n, chunk in enumerate(chunks(case["text"])):
                self.docs.append({
                    "case_id": case["case_id"], "title": case["title"],
                    "chunk_id": n, "text": chunk
                })
        corpus = [d["text"] for d in self.docs] or [" "]
        self.vectorizer = TfidfVectorizer(max_features=100000, ngram_range=(1, 2), strip_accents="unicode")
        self.matrix = self.vectorizer.fit_transform(corpus)

    def search_cases(self, query: str, k: int = 5) -> list[dict]:
        if not query.strip() or not self.docs:
            return []
        q = self.vectorizer.transform([query])
        scores = cosine_similarity(q, self.matrix).ravel()
        ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)
        best = {}
        for idx, score in ranked:
            doc = self.docs[idx]
            cid = doc["case_id"]
            if cid not in best:
                best[cid] = {"case_id": cid, "title": doc["title"], "score": float(score),
                             "preview": doc["text"][:350]}
            if len(best) >= k:
                break
        return list(best.values())

    def read_case(self, case_id: str) -> dict:
        case = self.cases.get(str(case_id))
        if not case:
            raise KeyError(f"Affaire introuvable : {case_id}")
        return case

    def search_passages(self, query: str, case_id: str, k: int = 4) -> list[dict]:
        candidates = [(i, d) for i, d in enumerate(self.docs) if d["case_id"] == str(case_id)]
        if not candidates:
            return []
        q = self.vectorizer.transform([query])
        indices = [i for i, _ in candidates]
        scores = cosine_similarity(q, self.matrix[indices]).ravel()
        ranked = sorted(zip(candidates, scores), key=lambda x: x[1], reverse=True)[:k]
        return [{"case_id": d["case_id"], "chunk_id": d["chunk_id"],
                 "score": float(score), "text": d["text"]} for ((_, d), score) in ranked]
