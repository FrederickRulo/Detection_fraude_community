/* =============================================================================
 * main.c — Programme principal : démonstration sur un graphe social suspect
 * Compile : gcc -Wall -o fraud_graph main.c graph.c algorithms.c -lm
 * ============================================================================= */

#include "graph.h"

/* Prototype de la fonction de détection de cliques définie dans algorithms.c */
int graph_find_cliques(const Graph *g);

int main(void) {
    printf("╔══════════════════════════════════════════════════════╗\n");
    printf("║   Détection de fraude — Analyse de graphe social     ║\n");
    printf("╚══════════════════════════════════════════════════════╝\n\n");

    /* ── Création du graphe non orienté ─── */
    Graph *g = graph_create(false);

    /* Ajout des individus */
    int u1  = graph_add_vertex(g, "U1");   /* dealer présumé */
    int u2  = graph_add_vertex(g, "U2");
    int u3  = graph_add_vertex(g, "U3");
    int u4  = graph_add_vertex(g, "U4");   /* consommateur */
    int u5  = graph_add_vertex(g, "U5");
    int u6  = graph_add_vertex(g, "U6");   /* fournisseur */
    int u7  = graph_add_vertex(g, "U7");
    int u8  = graph_add_vertex(g, "U8");
    int u9  = graph_add_vertex(g, "U9");
    int u10 = graph_add_vertex(g, "U10");

    /* Labels de communauté */
    g->vertices[u1].community  = COMMUNITY_DEALER;    g->vertices[u1].suspect = true;
    g->vertices[u6].community  = COMMUNITY_SUPPLIER;  g->vertices[u6].suspect = true;
    g->vertices[u4].community  = COMMUNITY_CONSUMER;
    g->vertices[u7].community  = COMMUNITY_CONSUMER;
    g->vertices[u2].community  = COMMUNITY_NORMAL;
    g->vertices[u3].community  = COMMUNITY_NORMAL;

    /* Scores de confiance initiaux */
    g->vertices[u1].trust_score = 0.2;
    g->vertices[u6].trust_score = 0.1;
    g->vertices[u4].trust_score = 0.4;

    /* ── Arêtes (poids = degré de confiance) ─── */
    /* Clique suspecte : U1-U2-U3 (réseau fermé → alerte) */
    graph_add_edge(g, u1, u2, 0.9);
    graph_add_edge(g, u2, u3, 0.85);
    graph_add_edge(g, u1, u3, 0.88);  /* forme un triangle */

    /* Liens dealer → consommateurs */
    graph_add_edge(g, u1, u4, 0.5);
    graph_add_edge(g, u1, u7, 0.45);

    /* Liens fournisseur */
    graph_add_edge(g, u6, u1, 0.3);
    graph_add_edge(g, u6, u2, 0.3);

    /* Réseau "normal" */
    graph_add_edge(g, u4, u5, 0.7);
    graph_add_edge(g, u5, u8, 0.75);
    graph_add_edge(g, u8, u9, 0.8);
    graph_add_edge(g, u9, u10, 0.82);
    graph_add_edge(g, u7, u10, 0.6);

    /* ── Affichage du graphe ─── */
    graph_print(g);

    /* ── DFS depuis U1 ─── */
    printf("\n=== DFS depuis U1 ===\n");
    bool visited[MAX_VERTICES] = {false};
    graph_dfs(g, u1, visited);

    /* ── BFS depuis U6 ─── */
    printf("\n=== BFS depuis U6 ===\n");
    int dist[MAX_VERTICES];
    graph_bfs(g, u6, dist);

    /* ── Détection de cycles ─── */
    printf("\n=== Détection de cycles ===\n");
    bool cycle = graph_has_cycle(g);
    printf("  Cycle présent : %s\n", cycle ? "OUI ⚠" : "NON");

    /* ── Cliques (sous-graphes complets suspects) ─── */
    graph_find_cliques(g);

    /* ── Statistiques ─── */
    GraphStats stats;
    graph_compute_stats(g, &stats);

    /* ── Rapport de suspicion ─── */
    printf("\n=== Rapport de suspicion ===\n");
    for (int i = 0; i < g->num_vertices; i++) {
        if (g->vertices[i].suspect) {
            printf("  ⛔ %s marqué SUSPECT (communauté=%d, confiance=%.2f)\n",
                   g->vertices[i].name,
                   g->vertices[i].community,
                   g->vertices[i].trust_score);
        }
    }

    graph_destroy(g);
    printf("\n✅ Analyse terminée.\n");
    return 0;
}
