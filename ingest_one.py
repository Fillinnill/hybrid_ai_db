from qdrant_store import init_collection, upsert_concept, vector_search
from neo4j_store import create_concept_node, create_relation, get_neighbors, close_driver
from embeddings import embed_text


def main():
    # Our first concept
    concept_id = "python_oop"
    title = "Python Object Oriented Programming"
    content = "Python supports classes, objects, inheritance, encapsulation and polymorphism."
    type_ = "topic"
    tags = ["python", "oop", "classes"]

    # 1) create node in Neo4j (graph)
    create_concept_node(concept_id, title, type_, tags)

    # 2) store vector in Qdrant (vector DB)
    vec_size = len(embed_text(f"{title}. {content}"))
    init_collection(vec_size)   # ensure collection exists
    upsert_concept(concept_id, title, content, type_, tags)

    # 3) another concept + graph relation
    concept_id2 = "inheritance"
    title2 = "Inheritance in OOP"
    content2 = "Inheritance lets a class derive properties and methods from another class."
    tags2 = ["oop", "inheritance"]

    create_concept_node(concept_id2, title2, "topic", tags2)
    upsert_concept(concept_id2, title2, content2, "topic", tags2)
    create_relation("python_oop", "inheritance", "HAS_CONCEPT")

    # ---------- VECTOR-ONLY SEARCH ----------
    print("\n=== VECTOR-ONLY SEARCH ===")
    query = "how do classes work in python"
    results = vector_search(query, k=5)
    for r in results:
        print(r)

    # ---------- GRAPH-ONLY SEARCH ----------
    print("\n=== GRAPH-ONLY SEARCH (neighbors of 'python_oop') ===")
    neighbors = get_neighbors("python_oop")
    for n in neighbors:
        print(n)

    # ---------- HYBRID SEARCH (vector + graph) ----------
    print("\n=== HYBRID SEARCH (vector score + graph boost) ===")
    neighbor_ids = {n["id"] for n in neighbors}  # concept_ids of graph neighbors

    hybrid_results = []
    for r in results:
        boost = 0.3 if r["concept_id"] in neighbor_ids else 0.0
        hybrid_results.append(
            {
                **r,
                "hybrid_score": r["score"] + boost,
            }
        )

    # sort by hybrid_score desc
    hybrid_results.sort(key=lambda x: x["hybrid_score"], reverse=True)

    for h in hybrid_results:
        print(h)

    close_driver()


if __name__ == "__main__":
    main()
