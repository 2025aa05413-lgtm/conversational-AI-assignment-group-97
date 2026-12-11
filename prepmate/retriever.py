import json
import faiss
from sentence_transformers import SentenceTransformer
from .config import DATA_PATH, MODEL_NAME, TOP_K

class ResourceRetriever:
    """Semantic retrieval with optional difficulty and topic constraints."""
    def __init__(self, model_name=MODEL_NAME):
        self.resources = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        self.model = SentenceTransformer(model_name)
        self.texts = [self._resource_text(r) for r in self.resources]
        vectors = self.model.encode(self.texts, convert_to_numpy=True, normalize_embeddings=True, show_progress_bar=False).astype("float32")
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)

    @staticmethod
    def _resource_text(item):
        return " ".join([item["title"], item["category"], item["level"], " ".join(item["skills"]), item["description"], " ".join(item.get("target_roles", [])), item.get("resource_type", "")])

    def search(self, query, top_k=TOP_K, level=None, category=None):
        if not query.strip():
            return []
        vector = self.model.encode([query], convert_to_numpy=True, normalize_embeddings=True, show_progress_bar=False).astype("float32")
        # Search the full index before applying hard constraints so a relevant item
        # is not lost simply because it ranked below the initial top-k candidates.
        scores, indices = self.index.search(vector, len(self.resources))
        output = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0:
                continue
            item = dict(self.resources[int(idx)])
            if level and item.get("level", "").lower() != level.lower():
                continue
            if category and item.get("category", "").lower() != category.lower():
                continue
            item["similarity"] = float(score)
            output.append(item)
        return output[:top_k]
