/* =============================================================================
 * graph.h — Structures de données pour le graphe social
 * Projet : Détection de fraude et analyse de communautés
 * ============================================================================= */

#ifndef GRAPH_H
#define GRAPH_H

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

#define MAX_VERTICES 1000
#define MAX_NAME_LEN 20
#define INF 999999

/* ── Types de communauté ─────────────────────────────────────────── */
typedef enum {
    COMMUNITY_UNKNOWN    = 0,
    COMMUNITY_DEALER     = 1,
    COMMUNITY_CONSUMER   = 2,
    COMMUNITY_SUPPLIER   = 3,
    COMMUNITY_SUSPECT    = 4,
    COMMUNITY_NORMAL     = 5
} CommunityType;

/* ── Nœud de la liste d'adjacence ────────────────────────────────── */
typedef struct AdjNode {
    int dest;
    double weight;          /* confiance [0.0, 1.0] */
    struct AdjNode *next;
} AdjNode;

/* ── Sommet (individu) ───────────────────────────────────────────── */
typedef struct {
    int id;
    char name[MAX_NAME_LEN];
    CommunityType community;
    bool suspect;
    int degree;
    double trust_score;     /* score de confiance agrégé */
    AdjNode *adj_list;      /* liste d'adjacence */
} Vertex;

/* ── Graphe principal ────────────────────────────────────────────── */
typedef struct {
    int num_vertices;
    int num_edges;
    Vertex vertices[MAX_VERTICES];
    bool directed;
} Graph;

/* ── Résultat d'analyse ──────────────────────────────────────────── */
typedef struct {
    bool is_connected;
    int num_components;
    int num_cycles;
    int max_clique_size;
    double density;
    double avg_trust;
} GraphStats;

/* ── Prototypes ──────────────────────────────────────────────────── */

/* Création / destruction */
Graph* graph_create(bool directed);
void   graph_destroy(Graph *g);
int    graph_add_vertex(Graph *g, const char *name);
bool   graph_add_edge(Graph *g, int u, int v, double weight);
bool   graph_remove_edge(Graph *g, int u, int v);
void   graph_print(const Graph *g);

/* Utilitaires */
int    graph_find_vertex(const Graph *g, const char *name);
bool   graph_has_edge(const Graph *g, int u, int v);
double graph_get_weight(const Graph *g, int u, int v);

/* Algorithmes */
void   graph_dfs(const Graph *g, int start, bool visited[]);
void   graph_bfs(const Graph *g, int start, int dist[]);
bool   graph_is_connected(const Graph *g);
bool   graph_has_cycle(const Graph *g);
int    graph_count_components(const Graph *g);
void   graph_compute_stats(const Graph *g, GraphStats *stats);

#endif /* GRAPH_H */
