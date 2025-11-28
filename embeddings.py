# embeddings.py
from functools import lru_cache
from typing import List

from sentence_transformers import SentenceTransformer


@lru_cache()
def _get_model() -> SentenceTransformer:
    """
    Lazily load the MiniLM model once and cache it.
    """
    # You can change to any SentenceTransformer model you like.
    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


def embed_text(text: str) -> List[float]:
    """
    Turn text into a vector.
    """
    model = _get_model()
    vec = model.encode(text)
    return vec.tolist()


def get_vector_size() -> int:
    """
    Returns the size of the embedding vector.
    """
    # One dummy encode to know the dimension
    return len(embed_text("test"))