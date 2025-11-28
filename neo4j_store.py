# neo4j_store.py

from typing import Any, Dict, List

from neo4j import GraphDatabase

# ⚠ CHANGE THIS PASSWORD TO YOUR REAL NEO4J PASSWORD
NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "neo4j123"  # <<< change this


driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))


def create_concept_node(
    concept_id: str,
    title: str,
    content: str,
    type_: str,
    tags: List[str],
) -> None:
    """
    Create or update a Concept node in Neo4j.
    """
    with driver.session() as session:
        session.run(
            """
            MERGE (c:Concept {id: $id})
            SET c.title = $title,
                c.content = $content,
                c.type = $type,
                c.tags = $tags
            """,
            id=concept_id,
            title=title,
            content=content,
            type=type_,
            tags=tags,
        )


def create_relation(edge_id: str, source: str, target: str, type_: str, weight: float):
    """Create an edge (relationship) in Neo4j."""
    with driver.session() as session:
        query = """
        MATCH (a {id: $source}), (b {id: $target})
        MERGE (a)-[r:RELATION {
            id: $edge_id,
            type: $type,
            weight: $weight
        }]->(b)
        RETURN r
        """
        result = session.run(query, {
            "edge_id": edge_id,
            "source": source,
            "target": target,
            "type": type_,
            "weight": weight
        })
        return result.single() is not None    
    with driver.session() as session:
        session.run(
            """
            MATCH (a:Concept {id: $source_id})
            MATCH (b:Concept {id: $target_id})
            MERGE (a)-[r:RELATION {type: $type}]->(b)
            SET r.weight = $weight
            """,
            source_id=source_id,
            target_id=target_id,
            type=relation_type,
            weight=weight,
        )



    with driver.session() as session:
        records = session.run(
            """
            MATCH (start:Concept {id: $start_id})
            MATCH path = (start)-[:RELATION*1..$depth]-(n:Concept)
            WHERE start <> n
            WITH n, min(length(path)) AS hop
            RETURN n.id AS id, hop
            ORDER BY hop ASC, id ASC
            """,
            start_id=start_id,
            depth=depth,
        )

        results: List[Dict[str, Any]] = []
        for record in records:
            results.append(
                {
                    "id": record["id"],
                    "hop": int(record["hop"]),
                }
            )
        return results
def get_neighbors(start_id: str, depth: int = 2):
    """
    Graph traversal: return neighbors of a node up to depth hops.
    We build the depth range (1..depth) into the Cypher string because
    Neo4j doesn't allow using a parameter inside the variable-length
    pattern (*1..$depth).
    """
    # Clamp depth to a reasonable range
    max_depth = max(1, min(depth, 5))

    with driver.session() as session:
        query = f"""
        MATCH (start:Concept {{id: $start_id}})
        MATCH path = (start)-[:RELATION*1..{max_depth}]-(n:Concept)
        WITH n, min(length(path)) AS hops, relationships(path) AS rels
        RETURN
            n.id               AS id,
            hops               AS hop,
            // first relationship on the path (edge closest to start)
            rels[0].type       AS edge,
            rels[0].weight     AS weight
        ORDER BY hop, id
        """
        result = session.run(query, start_id=start_id)

        neighbors = []
        for record in result:
            neighbors.append(
                {
                    "id": record["id"],
                    "hop": record["hop"],
                    "edge": record["edge"],
                    "weight": record["weight"],
                }
            )
        return neighbors