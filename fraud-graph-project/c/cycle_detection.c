/* =============================================================================
 * cycle_detection.c — Détection de cycles dans un graphe non orienté
 *
 * Méthodes implémentées :
 *   1. DFS avec suivi du parent (graphe non orienté)
 *   2. Union-Find (Kruskal) pour détecter les cycles lors de l'ajout d'arêtes
 * ============================================================================= */

#include "graph.h"

/* ─────────────────────────────────────────────────────────────────────────────
 * MÉTHODE 1 : DFS avec parent
 * ───────────────────────────────────────────────────────────────────────────── */

static bool dfs_cycle_helper(const Graph *g, int u, int parent,
                              bool visited[], int cycle_path[], int *path_len) {
    visited[u] = true;
    cycle_path[(*path_len)++] = u;

    AdjNode *cur = g->vertices[u].adj_list;
    while (cur) {
        int v = cur->dest;
        if (!visited[v]) {
            if (dfs_cycle_helper(g, v, u, visited, cycle_path, path_len))
                return true;
        } else if (v != parent) {
            /* Cycle détecté : afficher le cycle */
            cycle_path[(*path_len)++] = v;
            printf("  ⚠ Cycle détecté : ");
            int start = 0;
            while (start < *path_len && cycle_path[start] != v) start++;
            for (int i = start; i < *path_len; i++)
                printf("%s%s", g->vertices[cycle_path[i]].name,
                       i < *path_len - 1 ? " → " : "\n");
            return true;
        }
        cur = cur->next;
    }
    (*path_len)--;
    return false;
}

bool cycle_detect_dfs(const Graph *g) {
    bool visited[MAX_VERTICES] = {false};
    int cycle_path[MAX_VERTICES];
    int path_len = 0;
    bool found = false;

    printf("\n=== Détection de cycles (DFS) ===\n");
    for (int i = 0; i < g->num_vertices; i++) {
        if (!visited[i]) {
            path_len = 0;
            if (dfs_cycle_helper(g, i, -1, visited, cycle_path, &path_len)) {
                found = true;
            }
        }
    }
    if (!found) printf("  Aucun cycle détecté.\n");
    return found;
}

/* ─────────────────────────────────────────────────────────────────────────────
 * MÉTHODE 2 : Union-Find (structure disjointe)
 * Utilisé pour détecter un cycle lors de la construction du graphe
 * ───────────────────────────────────────────────────────────────────────────── */

typedef struct {
    int parent[MAX_VERTICES];
    int rank[MAX_VERTICES];
} UnionFind;

static void uf_init(UnionFind *uf, int n) {
    for (int i = 0; i < n; i++) {
        uf->parent[i] = i;
        uf->rank[i] = 0;
    }
}

static int uf_find(UnionFind *uf, int x) {
    if (uf->parent[x] != x)
        uf->parent[x] = uf_find(uf, uf->parent[x]); /* compression */
    return uf->parent[x];
}

static bool uf_union(UnionFind *uf, int x, int y) {
    int rx = uf_find(uf, x);
    int ry = uf_find(uf, y);
    if (rx == ry) return false; /* même composante = cycle */
    if (uf->rank[rx] < uf->rank[ry]) { int tmp = rx; rx = ry; ry = tmp; }
    uf->parent[ry] = rx;
    if (uf->rank[rx] == uf->rank[ry]) uf->rank[rx]++;
    return true;
}

bool cycle_detect_union_find(const Graph *g) {
    UnionFind uf;
    uf_init(&uf, g->num_vertices);
    bool found = false;

    printf("\n=== Détection de cycles (Union-Find) ===\n");
    for (int u = 0; u < g->num_vertices; u++) {
        AdjNode *cur = g->vertices[u].adj_list;
        while (cur) {
            int v = cur->dest;
            if (u < v) { /* éviter de traiter chaque arête 2 fois */
                if (!uf_union(&uf, u, v)) {
                    printf("  ⚠ Cycle entre %s et %s\n",
                           g->vertices[u].name, g->vertices[v].name);
                    found = true;
                }
            }
            cur = cur->next;
        }
    }
    if (!found) printf("  Aucun cycle détecté.\n");
    return found;
}

/* ─────────────────────────────────────────────────────────────────────────────
 * COMPTAGE DE TRIANGLES (cycles de longueur 3)
 * ───────────────────────────────────────────────────────────────────────────── */

int count_triangles(const Graph *g) {
    int count = 0;
    printf("\n=== Triangles (cliques de taille 3) ===\n");

    for (int u = 0; u < g->num_vertices; u++) {
        for (AdjNode *pv = g->vertices[u].adj_list; pv; pv = pv->next) {
            int v = pv->dest;
            if (v <= u) continue;
            for (AdjNode *pw = g->vertices[u].adj_list; pw; pw = pw->next) {
                int w = pw->dest;
                if (w <= v) continue;
                if (graph_has_edge(g, v, w)) {
                    count++;
                    printf("  △ %s — %s — %s",
                           g->vertices[u].name,
                           g->vertices[v].name,
                           g->vertices[w].name);
                    /* Vérifier si tous les sommets sont suspects */
                    int suspects = g->vertices[u].suspect
                                 + g->vertices[v].suspect
                                 + g->vertices[w].suspect;
                    if (suspects >= 2)
                        printf("  ← \033[1;31mALERTE FRAUDE\033[0m");
                    printf("\n");
                }
            }
        }
    }
    printf("  Total : %d triangle(s)\n", count);
    return count;
}
