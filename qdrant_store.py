from qdrant_client import QdrantClient, models
from embeddings import embed_text
from typing import List, Dict, Any

QDRANT_URL = "http://localhost:6333"
COLLECTION = "hybrid_concepts"

client = QdrantClient(url=QDRANT_URL)


def _point_id_from_concept(concept_id: str) -> int:
    """Convert string concept id to numeric for Qdrant storage."""
    return abs(hash(concept_id)) % (10**12)


def upsert_concept(concept_id: str, title: str, content: str, type_: str, tags: List[str]):
    """Create or update concept in Qdrant with embedding."""
    vector = embed_text(f"{title}. {content}")

    client.upsert(
        collection_name=COLLECTION,
        points=[
            models.PointStruct(
                id=_point_id_from_concept(concept_id),
                vector=vector,
                payload={
                    "concept_id": concept_id,
                    "title": title,
                    "content": content,
                    "type": type_,
                    "tags": tags,
                },
            )
        ],
    )


def vector_search(query: str, top_k: int = 5):
    """Search vector similarity."""
    vector = embed_text(query)

    results = client.search(
        collection_name=COLLECTION,
        query_vector=vector,
        limit=top_k,
    )

    return [
        {
            "score": hit.score,
            "concept_id": hit.payload["concept_id"],
            "title": hit.payload["title"],
            "type": hit.payload["type"],
            "tags": hit.payload.get("tags", []),
        }
        for hit in results
    ]