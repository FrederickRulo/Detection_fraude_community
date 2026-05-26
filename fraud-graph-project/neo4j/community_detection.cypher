// community_detection.cypher — Détection de communautés avec Neo4j GDS
// Nécessite : Neo4j Graph Data Science Library

// ── 1. Projeter le graphe en mémoire ─────────────────────────────────────────
CALL gds.graph.project(
    'socialGraph',
    'Person',
    {
        KNOWS: {
            orientation: 'UNDIRECTED',
            properties: 'weight'
        }
    }
);

// ── 2. Louvain — Détection de communautés ────────────────────────────────────
// Stream : lire les résultats sans modifier la base
CALL gds.louvain.stream('socialGraph', {
    relationshipWeightProperty: 'weight'
})
YIELD nodeId, communityId, intermediateCommunityIds
RETURN gds.util.asNode(nodeId).id      AS personne,
       gds.util.asNode(nodeId).suspect AS suspect,
       communityId
ORDER BY communityId, personne;

// Écrire les communautés dans les noeuds (persistant)
CALL gds.louvain.write('socialGraph', {
    relationshipWeightProperty: 'weight',
    writeProperty: 'louvainCommunity'
})
YIELD communityCount, modularity
RETURN communityCount AS nb_communautes, modularity;

// ── 3. WCC — Composantes connexes ────────────────────────────────────────────
CALL gds.wcc.stats('socialGraph')
YIELD componentCount
RETURN componentCount AS nb_composantes;

// ── 4. PageRank — Influence ──────────────────────────────────────────────────
CALL gds.pageRank.stream('socialGraph', {
    relationshipWeightProperty: 'weight',
    dampingFactor: 0.85,
    maxIterations: 20
})
YIELD nodeId, score
RETURN gds.util.asNode(nodeId).id AS personne, round(score, 4) AS pagerank
ORDER BY pagerank DESC;

// ── 5. Betweenness Centrality ─────────────────────────────────────────────────
CALL gds.betweenness.stream('socialGraph')
YIELD nodeId, score
RETURN gds.util.asNode(nodeId).id AS personne, round(score, 4) AS betweenness
ORDER BY betweenness DESC;

// ── 6. Résumé par communauté ──────────────────────────────────────────────────
MATCH (p:Person)
WITH p.louvainCommunity AS communaute,
     collect(p.id) AS membres,
     count(p) AS taille,
     sum(CASE WHEN p.suspect THEN 1 ELSE 0 END) AS nb_suspects,
     avg(p.trust) AS confiance_moy
RETURN communaute, membres, taille, nb_suspects,
       round(confiance_moy, 3) AS confiance_moy,
       CASE
           WHEN toFloat(nb_suspects)/taille >= 0.5 THEN 'CRITIQUE'
           WHEN nb_suspects > 0                    THEN 'MODERE'
           ELSE                                         'FAIBLE'
       END AS risque
ORDER BY nb_suspects DESC;

// ── 7. Nettoyage de la projection ─────────────────────────────────────────────
CALL gds.graph.drop('socialGraph') YIELD graphName
RETURN graphName + ' supprimé' AS message;
