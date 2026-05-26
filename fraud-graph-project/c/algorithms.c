/* =============================================================================
 * algorithms.c — DFS, BFS, détection de cycles, connexité, cliques
 * ============================================================================= */

#include "graph.h"

/* ─────────────────────────────────────────────────────────────────
 * DFS — Parcours en profondeur
 * ───────────────────────────────────────────────────────────────── */
void graph_dfs(const Graph *g, int start, bool visited[]) {
    visited[start] = true;
    printf("  DFS visite : %s\n", g->vertices[start].name);

    AdjNode *cur = g->vertices[start].adj_list;
    while (cur) {
        if (!visited[cur->dest])
            graph_dfs(g, cur->dest, visited);
        cur = cur->next;
    }
}

/* ─────────────────────────────────────────────────────────────────
 * BFS — Parcours en largeur
 * File simple implémentée avec un tableau circulaire
 * ───────────────────────────────────────────────────────────────── */
void graph_bfs(const Graph *g, int start, int dist[]) {
    bool visited[MAX_VERTICES] = {false};
    int queue[MAX_VERTICES];
    int head = 0, tail = 0;

    for (int i = 0; i < g->num_vertices; i++) dist[i] = INF;

    dist[start] = 0;
    visited[start] = true;
    queue[tail++] = start;

    while (head < tail) {
        int u = queue[head++];
        printf("  BFS visite : %s (dist=%d)\n", g->vertices[u].name, dist[u]);

        AdjNode *cur = g->vertices[u].adj_list;
        while (cur) {
            if (!visited[cur->dest]) {
                visited[cur->dest] = true;
                dist[cur->dest] = dist[u] + 1;
                queue[tail++] = cur->dest;
            }
            cur = cur->next;
        }
    }
}

/* ─────────────────────────────────────────────────────────────────
 * CONNEXITÉ
 * ───────────────────────────────────────────────────────────────── */
bool graph_is_connected(const Graph *g) {
    if (g->num_vertices == 0) return true;
    bool visited[MAX_VERTICES] = {false};
    graph_dfs(g, 0, visited);
    for (int i = 0; i < g->num_vertices; i++)
        if (!visited[i]) return false;
    return true;
}

int graph_count_components(const Graph *g) {
    bool visited[MAX_VERTICES] = {false};
    int count = 0;
    for (int i = 0; i < g->num_vertices; i++) {
        if (!visited[i]) {
            graph_dfs(g, i, visited);
            count++;
        }
    }
    return count;
}

/* ─────────────────────────────────────────────────────────────────
 * DÉTECTION DE CYCLES (DFS avec parent)
 * ───────────────────────────────────────────────────────────────── */
static bool dfs_cycle(const Graph *g, int u, int parent, bool visited[]) {
    visited[u] = true;
    AdjNode *cur = g->vertices[u].adj_list;
    while (cur) {
        int v = cur->dest;
        if (!visited[v]) {
            if (dfs_cycle(g, v, u, visited)) return true;
        } else if (v != parent) {
            printf("  ⚠ Cycle détecté : %s — %s\n",
                   g->vertices[u].name, g->vertices[v].name);
            return true;
        }
        cur = cur->next;
    }
    return false;
}

bool graph_has_cycle(const Graph *g) {
    bool visited[MAX_VERTICES] = {false};
    for (int i = 0; i < g->num_vertices; i++)
        if (!visited[i])
            if (dfs_cycle(g, i, -1, visited)) return true;
    return false;
}

/* ─────────────────────────────────────────────────────────────────
 * DÉTECTION DE CLIQUES (Bron–Kerbosch)
 * Détecte toutes les cliques maximales (sous-graphes complets)
 * ───────────────────────────────────────────────────────────────── */
static int max_clique_size = 0;

static bool is_neighbor(const Graph *g, int u, int v) {
    return graph_has_edge(g, u, v);
}

static void bron_kerbosch(const Graph *g,
                          int R[], int r_size,
                          int P[], int p_size,
                          int X[], int x_size) {
    if (p_size == 0 && x_size == 0) {
        /* Clique maximale trouvée */
        if (r_size > max_clique_size) max_clique_size = r_size;
        printf("  🔴 Clique maximale (%d) : ", r_size);
        for (int i = 0; i < r_size; i++)
            printf("%s ", g->vertices[R[i]].name);
        printf("\n");
        return;
    }

    for (int i = 0; i < p_size; i++) {
        int v = P[i];
        int new_R[MAX_VERTICES], new_P[MAX_VERTICES], new_X[MAX_VERTICES];
        int nr = 0, np = 0, nx = 0;

        /* new_R = R ∪ {v} */
        for (int j = 0; j < r_size; j++) new_R[nr++] = R[j];
        new_R[nr++] = v;

        /* new_P = P ∩ N(v) */
        for (int j = 0; j < p_size; j++)
            if (is_neighbor(g, v, P[j])) new_P[np++] = P[j];

        /* new_X = X ∩ N(v) */
        for (int j = 0; j < x_size; j++)
            if (is_neighbor(g, v, X[j])) new_X[nx++] = X[j];

        bron_kerbosch(g, new_R, nr, new_P, np, new_X, nx);

        /* Déplacer v de P vers X */
        X[x_size++] = v;
        /* Supprimer v de P */
        for (int j = i; j < p_size - 1; j++) P[j] = P[j+1];
        p_size--;
        i--;
    }
}

int graph_find_cliques(const Graph *g) {
    max_clique_size = 0;
    int R[MAX_VERTICES], P[MAX_VERTICES], X[MAX_VERTICES];
    int r = 0, p = 0, x = 0;

    for (int i = 0; i < g->num_vertices; i++) P[p++] = i;

    printf("\n=== Recherche de cliques (Bron–Kerbosch) ===\n");
    bron_kerbosch(g, R, r, P, p, X, x);
    printf("  Taille de la plus grande clique : %d\n", max_clique_size);
    return max_clique_size;
}

/* ─────────────────────────────────────────────────────────────────
 * STATISTIQUES GLOBALES
 * ───────────────────────────────────────────────────────────────── */
void graph_compute_stats(const Graph *g, GraphStats *stats) {
    stats->is_connected   = graph_is_connected(g);
    stats->num_components = graph_count_components(g);
    stats->num_cycles     = graph_has_cycle(g) ? 1 : 0;
    stats->max_clique_size = graph_find_cliques(g);

    /* Densité = 2E / (V*(V-1)) pour graphe non orienté */
    int V = g->num_vertices, E = g->num_edges;
    stats->density = (V > 1) ? (2.0 * E) / ((double)V * (V - 1)) : 0.0;

    /* Score de confiance moyen */
    double sum = 0;
    for (int i = 0; i < V; i++) sum += g->vertices[i].trust_score;
    stats->avg_trust = (V > 0) ? sum / V : 0.0;

    printf("\n=== Statistiques du graphe ===\n");
    printf("  Connexe        : %s\n", stats->is_connected ? "OUI" : "NON");
    printf("  Composantes    : %d\n", stats->num_components);
    printf("  Cycles         : %s\n", stats->num_cycles ? "OUI" : "NON");
    printf("  Densité        : %.4f\n", stats->density);
    printf("  Confiance moy. : %.2f\n", stats->avg_trust);
}
