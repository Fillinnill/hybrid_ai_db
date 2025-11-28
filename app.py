from qdrant_client import QdrantClient
from neo4j import GraphDatabase

print("Python + Qdrant + Neo4j environment is working 🚀")
from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
USER = "neo4j"   # your username
PASSWORD = "neo4j123"   # whatever password you set

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

with driver.session() as session:
    result = session.run('RETURN "Neo4j works 🚀" AS msg')
    print(result.single()["msg"])

driver.close()
