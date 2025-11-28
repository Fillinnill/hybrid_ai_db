from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional


# ---------------- IMPORT FROM YOUR STORES ----------------
from neo4j_store import (
    create_concept_node,
    get_neighbors,create_relation,create_relation,
)

from qdrant_store import (
    upsert_concept,
    vector_search
)

# ---------------- FastAPI App ----------------
app = FastAPI(title="Hybrid Vector + Graph DB", version="1.0")


# ---------------- Request Models ----------------

class NodeCreateIn(BaseModel):
    id: str
    title: str
    text: str
    metadata: Dict[str, Any]


class NodeCreateOut(BaseModel):
    status: str
    id: str


class VectorSearchIn(BaseModel):
    query_text: str
    top_k: int = 5


class SearchGraphIn(BaseModel):
    start_id: str
    depth: int = 2


class HybridSearchIn(BaseModel):
    query_text: str
    vector_weight: float = 0.6
    graph_weight: float = 0.4
    top_k: int = 5
    
class EdgeIn(BaseModel):
    id: str
    source: str
    target: str
    type: str
    weight: float = 1.0


# ---------------- ENDPOINT: CREATE NODE ----------------

@app.post("/nodes", response_model=NodeCreateOut)
def create_node_endpoint(body: NodeCreateIn):
    try:
        # 1) Insert into Neo4j
        create_concept_node(
            concept_id=body.id,
            title=body.title,
            content=body.text,
            type_=body.metadata.get("type", "article"),
            tags=body.metadata.get("tags", [])
        )

        # 2) Insert into Qdrant
        upsert_concept(
            concept_id=body.id,
            title=body.title,
            content=body.text,
            type_=body.metadata.get("type", "article"),
            tags=body.metadata.get("tags", [])
        )

        return NodeCreateOut(status="created", id=body.id)

    except Exception as e:
        print("🔥 ERROR inserting node:", e)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/edges")
def create_edge_endpoint(edge: EdgeIn):
    """
    Create a relationship (edge) between two nodes in Neo4j.
    """
    create_relation(
        edge.id,
        edge.source,
        edge.target,
        edge.type,
        edge.weight,
    )
    return {"status": "created", "edge_id": edge.id}

# ---------------- ENDPOINT: VECTOR SEARCH ----------------

@app.post("/search/vector")
def vector_search_endpoint(body: VectorSearchIn):
    try:
        results = vector_search(body.query_text, body.top_k)
        return {"mode": "vector_only", "results": results}
    except Exception as e:
        print("🔥 Vector search error:", e)
        raise HTTPException(status_code=500, detail=str(e))


# ---------------- ENDPOINT: GRAPH SEARCH ----------------

@app.post("/search/graph")
def search_graph_endpoint(body: SearchGraphIn):
    try:
        neighbors = get_neighbors(body.start_id, depth=body.depth)
        return {"mode": "graph_only", "start_id": body.start_id, "results": neighbors}
    except Exception as e:
        print("🔥 Graph search error:", e)
        raise HTTPException(status_code=500, detail=str(e))


# ---------------- ENDPOINT: HYBRID SEARCH ----------------

@app.post("/search/hybrid")
def hybrid_search_endpoint(body: HybridSearchIn):
    try:
        vector_results = vector_search(body.query_text, body.top_k)
        graph_neighbors = get_neighbors(body.query_text, depth=1)

        return {
            "mode": "hybrid",
            "vector_weight": body.vector_weight,
            "graph_weight": body.graph_weight,
            "vector_results": vector_results,
            "graph_results": graph_neighbors
        }

    except Exception as e:
        print("🔥 Hybrid search error:", e)
        raise HTTPException(status_code=500, detail=str(e))


# ---------------- ROOT ----------------

@app.get("/")
def home():
    return {"status": "running", "message": "Use /docs to test the API"}