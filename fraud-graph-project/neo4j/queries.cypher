// =============================================================================
// queries.cypher — Requêtes Cypher pour l'analyse de fraude
// Projet : Détection de fraude et analyse de communautés
// =============================================================================


// ── 1. Création des noeuds ────────────────────────────────────────────────────

CREATE (:Person {id: 'U1',  community: 'dealer',   suspect: true,  trust: 0.2})
CREATE (:Person {id: 'U2',  community: 'dealer',   suspect: true,  trust: 0.25})
CREATE (:Person {id: 'U3',  community: 'dealer',   suspect: true,  trust: 0.22})
CREATE (:Person {id: 'U4',  community: 'consumer', suspect: false, trust: 0.5})
CREATE (:Person {id: 'U5',  community: 'normal',   suspect: false, trust: 0.75})
CREATE (:Person {id: 'U6',  community: 'supplier', suspect: true,  trust: 0.1})
CREATE (:Person {id: 'U7',  community: 'consumer', suspect: false, trust: 0.45})
CREATE (:Person {id: 'U8',  community: 'normal',   suspect: false, trust: 0.8})
CREATE (:Person {id: 'U9',  community: 'normal',   suspect: false, trust: 0.82})
CREATE (:Person {id: 'U10', community: 'normal',   suspect: false, trust: 0.78});


// ── 2. Création des relations ─────────────────────────────────────────────────

MATCH (a:Person {id:'U1'}), (b:Person {id:'U2'})  CREATE (a)-[:KNOWS {weight:0.90}]->(b), (b)-[:KNOWS {weight:0.90}]->(a);
MATCH (a:Person {id:'U2'}), (b:Person {id:'U3'})  CREATE (a)-[:KNOWS {weight:0.85}]->(b), (b)-[:KNOWS {weight:0.85}]->(a);
MATCH (a:Person {id:'U1'}), (b:Person {id:'U3'})  CREATE (a)-[:KNOWS {weight:0.88}]->(b), (b)-[:KNOWS {weight:0.88}]->(a);
MATCH (a:Person {id:'U1'}), (b:Person {id:'U4'})  CREATE (a)-[:KNOWS {weight:0.50}]->(b), (b)-[:KNOWS {weight:0.50}]->(a);
MATCH (a:Person {id:'U1'}), (b:Person {id:'U7'})  CREATE (a)-[:KNOWS {weight:0.45}]->(b), (b)-[:KNOWS {weight:0.45}]->(a);
MATCH (a:Person {id:'U6'}), (b:Person {id:'U1'})  CREATE (a)-[:KNOWS {weight:0.30}]->(b), (b)-[:KNOWS {weight:0.30}]->(a);
MATCH (a:Person {id:'U6'}), (b:Person {id:'U2'})  CREATE (a)-[:KNOWS {weight:0.30}]->(b), (b)-[:KNOWS {weight:0.30}]->(a);
MATCH (a:Person {id:'U4'}), (b:Person {id:'U5'})  CREATE (a)-[:KNOWS {weight:0.70}]->(b), (b)-[:KNOWS {weight:0.70}]->(a);
MATCH (a:Person {id:'U5'}), (b:Person {id:'U8'})  CREATE (a)-[:KNOWS {weight:0.75}]->(b), (b)-[:KNOWS {weight:0.75}]->(a);
MATCH (a:Person {id:'U8'}), (b:Person {id:'U9'})  CREATE (a)-[:KNOWS {weight:0.80}]->(b), (b)-[:KNOWS {weight:0.80}]->(a);
MATCH (a:Person {id:'U9'}), (b:Person {id:'U10'}) CREATE (a)-[:KNOWS {weight:0.82}]->(b), (b)-[:KNOWS {weight:0.82}]->(a);
MATCH (a:Person {id:'U7'}), (b:Person {id:'U10'}) CREATE (a)-[:KNOWS {weight:0.60}]->(b), (b)-[:KNOWS {weight:0.60}]->(a);


// ── 3. Requêtes d'analyse ─────────────────────────────────────────────────────

// Tous les suspects
MATCH (p:Person) WHERE p.suspect = true
RETURN p.id AS individu, p.community AS communaute, p.trust AS confiance
ORDER BY p.trust ASC;

// Triangles (cliques de taille 3) — motifs suspects
MATCH (a:Person)-[:KNOWS]-(b:Person)-[:KNOWS]-(c:Person)-[:KNOWS]-(a)
WHERE id(a) < id(b) AND id(b) < id(c)
RETURN a.id AS A, b.id AS B, c.id AS C;

// Chemin de confiance entre U6 et U5
MATCH path = shortestPath((a:Person {id:'U6'})-[:KNOWS*]-(b:Person {id:'U5'}))
RETURN [n IN nodes(path) | n.id] AS chemin, length(path) AS sauts;

// Distribution des degrés
MATCH (p:Person)-[:KNOWS]->(n)
WITH p, count(n) AS degree
RETURN p.id, degree
ORDER BY degree DESC;

// Individus connectés à un suspect (1 saut)
MATCH (s:Person {suspect:true})-[:KNOWS]-(v:Person)
WHERE v.suspect = false
RETURN DISTINCT v.id AS voisin_suspect, count(s) AS nb_suspects_connexes
ORDER BY nb_suspects_connexes DESC;


// ── 4. Projection GDS + Louvain ───────────────────────────────────────────────

// Projection du graphe (GDS)
CALL gds.graph.project(
    'socialGraph',
    'Person',
    { KNOWS: { orientation: 'UNDIRECTED', properties: 'weight' } }
);

// Détection de communautés Louvain
CALL gds.louvain.stream('socialGraph', {
    relationshipWeightProperty: 'weight'
})
YIELD nodeId, communityId
RETURN gds.util.asNode(nodeId).id AS personne, communityId
ORDER BY communityId, personne;

// PageRank (influence)
CALL gds.pageRank.stream('socialGraph', {
    relationshipWeightProperty: 'weight',
    dampingFactor: 0.85,
    maxIterations: 20
})
YIELD nodeId, score
RETURN gds.util.asNode(nodeId).id AS personne, score
ORDER BY score DESC;

// Betweenness Centrality
CALL gds.betweenness.stream('socialGraph')
YIELD nodeId, score
RETURN gds.util.asNode(nodeId).id AS personne, score
ORDER BY score DESC;
