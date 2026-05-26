/* =============================================================================
 * graph.c — Implémentation des structures et opérations sur le graphe
 * ============================================================================= */

#include "graph.h"

/* ── Création / Destruction ──────────────────────────────────────── */

Graph* graph_create(bool directed) {
    Graph *g = (Graph*)calloc(1, sizeof(Graph));
    if (!g) { perror("graph_create: allocation"); return NULL; }
    g->directed = directed;
    g->num_vertices = 0;
    g->num_edges = 0;
    return g;
}

void graph_destroy(Graph *g) {
    if (!g) return;
    for (int i = 0; i < g->num_vertices; i++) {
        AdjNode *cur = g->vertices[i].adj_list;
        while (cur) {
            AdjNode *tmp = cur->next;
            free(cur);
            cur = tmp;
        }
    }
    free(g);
}

/* ── Ajout d'un sommet ───────────────────────────────────────────── */

int graph_add_vertex(Graph *g, const char *name) {
    if (g->num_vertices >= MAX_VERTICES) return -1;
    int id = g->num_vertices;
    g->vertices[id].id = id;
    strncpy(g->vertices[id].name, name, MAX_NAME_LEN - 1);
    g->vertices[id].community = COMMUNITY_UNKNOWN;
    g->vertices[id].suspect = false;
    g->vertices[id].degree = 0;
    g->vertices[id].trust_score = 0.5;
    g->vertices[id].adj_list = NULL;
    g->num_vertices++;
    return id;
}

/* ── Ajout d'une arête ───────────────────────────────────────────── */

static AdjNode* make_adj_node(int dest, double weight) {
    AdjNode *node = (AdjNode*)malloc(sizeof(AdjNode));
    if (!node) { perror("make_adj_node"); return NULL; }
    node->dest = dest;
    node->weight = weight;
    node->next = NULL;
    return node;
}

bool graph_add_edge(Graph *g, int u, int v, double weight) {
    if (u < 0 || v < 0 || u >= g->num_vertices || v >= g->num_vertices) return false;
    if (u == v) return false;  /* pas de boucle */
    if (graph_has_edge(g, u, v)) return false;  /* pas de doublon */

    /* Ajoute u → v */
    AdjNode *node = make_adj_node(v, weight);
    if (!node) return false;
    node->next = g->vertices[u].adj_list;
    g->vertices[u].adj_list = node;
    g->vertices[u].degree++;

    /* Pour graphe non orienté : ajoute v → u */
    if (!g->directed) {
        AdjNode *rev = make_adj_node(u, weight);
        if (!rev) return false;
        rev->next = g->vertices[v].adj_list;
        g->vertices[v].adj_list = rev;
        g->vertices[v].degree++;
    }

    g->num_edges++;
    return true;
}

/* ── Vérification d'arête ────────────────────────────────────────── */

bool graph_has_edge(const Graph *g, int u, int v) {
    AdjNode *cur = g->vertices[u].adj_list;
    while (cur) {
        if (cur->dest == v) return true;
        cur = cur->next;
    }
    return false;
}

double graph_get_weight(const Graph *g, int u, int v) {
    AdjNode *cur = g->vertices[u].adj_list;
    while (cur) {
        if (cur->dest == v) return cur->weight;
        cur = cur->next;
    }
    return -1.0;
}

int graph_find_vertex(const Graph *g, const char *name) {
    for (int i = 0; i < g->num_vertices; i++)
        if (strcmp(g->vertices[i].name, name) == 0) return i;
    return -1;
}

/* ── Affichage ───────────────────────────────────────────────────── */

void graph_print(const Graph *g) {
    printf("\n=== Graphe Social (%d sommets, %d arêtes) ===\n",
           g->num_vertices, g->num_edges);
    for (int i = 0; i < g->num_vertices; i++) {
        printf("  %s (degré=%d, confiance=%.2f) → ",
               g->vertices[i].name,
               g->vertices[i].degree,
               g->vertices[i].trust_score);
        AdjNode *cur = g->vertices[i].adj_list;
        while (cur) {
            printf("%s(%.2f) ", g->vertices[cur->dest].name, cur->weight);
            cur = cur->next;
        }
        printf("\n");
    }
}
