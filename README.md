# Hybrid AI DB – Vector + Graph Native Database

This project is a **minimal but functional Vector + Graph Native Database** for hybrid
retrieval in AI applications. It combines:

- **Qdrant** for vector storage & cosine similarity search  
- **Neo4j** for graph storage (nodes + edges)  
- **FastAPI** for a clean HTTP API (CRUD + search)  
- **SentenceTransformers** for text embeddings

It is built for the Devfolio **Vector + Graph Native Database** problem statement.

---

## 1. Features

- ✅ Vector storage with cosine similarity (`Qdrant`)
- ✅ Graph storage with nodes, edges, and metadata (`Neo4j`)
- ✅ Hybrid retrieval: vector similarity + graph adjacency
- ✅ CRUD for nodes and edges
- ✅ Vector-only, graph-only, and hybrid search endpoints
- ✅ Real-time local inference with MiniLM embeddings
- ✅ Interactive API docs at `http://127.0.0.1:8000/docs`

---

## 2. Architecture

1. **Ingestion**
   - Client sends a concept via `POST /concepts`
   - Text is embedded using `all-MiniLM-L6-v2`
   - A Neo4j node is created (`:Concept {id, title, type, tags, content}`)
   - A vector is stored in Qdrant with payload storing the same metadata

2. **Relationships**
   - Edges between concepts created with `POST /edges`
   - Edges are typed, e.g. `HAS_CONCEPT`, `RELATED_TO`, etc.

3. **Retrieval**
   - `POST /search/vector` → cosine similarity over embeddings
   - `POST /search/graph` → neighborhood around a concept in the graph
   - `POST /search/hybrid` → combines vector score + graph boost

---

## 3. Setup

### 3.1 Requirements

- Python 3.10+  
- Neo4j Desktop or Neo4j server running locally  
- Qdrant server (local binary)

Python deps:

```bash
pip install -r requirements.txt
# or:
pip install fastapi uvicorn[standard] qdrant-client neo4j sentence-transformers
