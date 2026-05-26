// create_edges.cypher — Création des relations (arêtes du graphe social)
// Chaque KNOWS est créé dans les deux sens (graphe non orienté)

MATCH (a:Person {id:'U1'}), (b:Person {id:'U2'})
CREATE (a)-[:KNOWS {weight:0.90, interaction:'frequent'}]->(b),
       (b)-[:KNOWS {weight:0.90, interaction:'frequent'}]->(a);

MATCH (a:Person {id:'U2'}), (b:Person {id:'U3'})
CREATE (a)-[:KNOWS {weight:0.85, interaction:'frequent'}]->(b),
       (b)-[:KNOWS {weight:0.85, interaction:'frequent'}]->(a);

MATCH (a:Person {id:'U1'}), (b:Person {id:'U3'})
CREATE (a)-[:KNOWS {weight:0.88, interaction:'frequent'}]->(b),
       (b)-[:KNOWS {weight:0.88, interaction:'frequent'}]->(a);

MATCH (a:Person {id:'U1'}), (b:Person {id:'U4'})
CREATE (a)-[:KNOWS {weight:0.50, interaction:'occasional'}]->(b),
       (b)-[:KNOWS {weight:0.50, interaction:'occasional'}]->(a);

MATCH (a:Person {id:'U1'}), (b:Person {id:'U7'})
CREATE (a)-[:KNOWS {weight:0.45, interaction:'occasional'}]->(b),
       (b)-[:KNOWS {weight:0.45, interaction:'occasional'}]->(a);

MATCH (a:Person {id:'U6'}), (b:Person {id:'U1'})
CREATE (a)-[:KNOWS {weight:0.30, interaction:'rare'}]->(b),
       (b)-[:KNOWS {weight:0.30, interaction:'rare'}]->(a);

MATCH (a:Person {id:'U6'}), (b:Person {id:'U2'})
CREATE (a)-[:KNOWS {weight:0.30, interaction:'rare'}]->(b),
       (b)-[:KNOWS {weight:0.30, interaction:'rare'}]->(a);

MATCH (a:Person {id:'U4'}), (b:Person {id:'U5'})
CREATE (a)-[:KNOWS {weight:0.70, interaction:'regular'}]->(b),
       (b)-[:KNOWS {weight:0.70, interaction:'regular'}]->(a);

MATCH (a:Person {id:'U5'}), (b:Person {id:'U8'})
CREATE (a)-[:KNOWS {weight:0.75, interaction:'regular'}]->(b),
       (b)-[:KNOWS {weight:0.75, interaction:'regular'}]->(a);

MATCH (a:Person {id:'U8'}), (b:Person {id:'U9'})
CREATE (a)-[:KNOWS {weight:0.80, interaction:'regular'}]->(b),
       (b)-[:KNOWS {weight:0.80, interaction:'regular'}]->(a);

MATCH (a:Person {id:'U9'}), (b:Person {id:'U10'})
CREATE (a)-[:KNOWS {weight:0.82, interaction:'regular'}]->(b),
       (b)-[:KNOWS {weight:0.82, interaction:'regular'}]->(a);

MATCH (a:Person {id:'U7'}), (b:Person {id:'U10'})
CREATE (a)-[:KNOWS {weight:0.60, interaction:'occasional'}]->(b),
       (b)-[:KNOWS {weight:0.60, interaction:'occasional'}]->(a);
