"""
neo4j_driver.py — Interface Python pour Neo4j
Gestion du graphe social dans la base de données orientée graphe
"""

from neo4j import GraphDatabase
import networkx as nx
from typing import Optional


class FraudGraphDB:
    """Pilote Neo4j pour le projet de détection de fraude."""

    def __init__(self, uri="bolt://localhost:7687",
                 user="neo4j", password="fraudgraph2024"):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        print(f"✅ Connecté à Neo4j : {uri}")

    def close(self):
        self.driver.close()

    # ── Import depuis NetworkX ─────────────────────────────────────

    def import_from_networkx(self, G: nx.Graph):
        """Importe un graphe NetworkX dans Neo4j."""
        with self.driver.session() as session:
            # Nettoyage
            session.run("MATCH (n) DETACH DELETE n")

            # Création des noeuds
            for node, attrs in G.nodes(data=True):
                session.run(
                    """
                    CREATE (p:Person {
                        id: $id,
                        community: $community,
                        suspect: $suspect,
                        trust: $trust
                    })
                    """,
                    id=node,
                    community=attrs.get("community", "unknown"),
                    suspect=attrs.get("suspect", False),
                    trust=attrs.get("trust", 0.5)
                )

            # Création des relations
            for u, v, data in G.edges(data=True):
                session.run(
                    """
                    MATCH (a:Person {id: $u}), (b:Person {id: $v})
                    CREATE (a)-[:KNOWS {weight: $weight}]->(b)
                    CREATE (b)-[:KNOWS {weight: $weight}]->(a)
                    """,
                    u=u, v=v, weight=data.get("weight", 0.5)
                )
        print(f"✅ Graphe importé : {G.number_of_nodes()} noeuds, {G.number_of_edges()} arêtes")

    # ── Requêtes d'analyse ─────────────────────────────────────────

    def find_suspects(self):
        """Retourne tous les individus marqués suspects."""
        with self.driver.session() as session:
            result = session.run(
                "MATCH (p:Person) WHERE p.suspect = true RETURN p.id AS id, p.community AS community"
            )
            suspects = [{"id": r["id"], "community": r["community"]} for r in result]
        print(f"\n⛔ Suspects trouvés : {len(suspects)}")
        for s in suspects:
            print(f"   {s['id']} ({s['community']})")
        return suspects

    def find_triangles(self):
        """Détecte les triangles (cycles de longueur 3) — cliques suspectes."""
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (a:Person)-[:KNOWS]-(b:Person)-[:KNOWS]-(c:Person)-[:KNOWS]-(a)
                WHERE id(a) < id(b) AND id(b) < id(c)
                RETURN a.id AS a, b.id AS b, c.id AS c
                """
            )
            triangles = [{"a": r["a"], "b": r["b"], "c": r["c"]} for r in result]
        print(f"\n🔺 Triangles (cliques 3) : {len(triangles)}")
        for t in triangles:
            print(f"   {t['a']} — {t['b']} — {t['c']}")
        return triangles

    def community_detection_louvain(self):
        """Lance la détection de communautés via GDS Louvain."""
        with self.driver.session() as session:
            # Projection du graphe
            try:
                session.run(
                    """
                    CALL gds.graph.project(
                        'socialGraph',
                        'Person',
                        { KNOWS: { properties: 'weight' } }
                    )
                    """
                )
            except Exception:
                pass  # Graphe déjà projeté

            # Louvain
            result = session.run(
                """
                CALL gds.louvain.stream('socialGraph', { relationshipWeightProperty: 'weight' })
                YIELD nodeId, communityId
                RETURN gds.util.asNode(nodeId).id AS person, communityId
                ORDER BY communityId
                """
            )
            communities = defaultdict(list)
            for r in result:
                communities[r["communityId"]].append(r["person"])

        print(f"\n🏘 Communautés détectées (Louvain) : {len(communities)}")
        for cid, members in communities.items():
            print(f"   Communauté {cid} : {members}")
        return dict(communities)

    def get_trust_path(self, from_id: str, to_id: str):
        """Chemin de confiance entre deux individus (Dijkstra pondéré)."""
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH path = shortestPath(
                    (a:Person {id: $from})-[:KNOWS*]-(b:Person {id: $to})
                )
                RETURN [n IN nodes(path) | n.id] AS path_nodes,
                       length(path) AS hops
                """,
                **{"from": from_id, "to": to_id}
            )
            record = result.single()
            if record:
                print(f"\n🔐 Chemin de confiance {from_id}→{to_id}: {record['path_nodes']} ({record['hops']} sauts)")
                return record["path_nodes"]
            return None

    def get_degree_distribution(self):
        """Distribution des degrés dans le graphe."""
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (p:Person)-[:KNOWS]->(n)
                WITH p, count(n) AS degree
                RETURN p.id AS id, degree
                ORDER BY degree DESC
                """
            )
            distribution = {r["id"]: r["degree"] for r in result}
        return distribution


# ── Point d'entrée ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    from collections import defaultdict
    from main_analysis import build_social_graph

    db = FraudGraphDB()
    G = build_social_graph()

    db.import_from_networkx(G)
    db.find_suspects()
    db.find_triangles()
    db.get_trust_path("U6", "U5")

    try:
        db.community_detection_louvain()
    except Exception as e:
        print(f"⚠ GDS non disponible : {e}")

    db.close()
