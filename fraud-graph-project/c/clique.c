/* =============================================================================
 * clique.c — Recherche de cliques maximales (Bron–Kerbosch)
 *
 * Une clique K ⊆ V est un sous-graphe complet :
 *   ∀ u,v ∈ K, (u,v) ∈ E
 *
 * En détection de fraude :
 *   - clique ≥ 3 membres tous suspects → réseau criminel organisé
 *   - clique dense autour d'un pont → coordinateur central
 * ============================================================================= */

#include "graph.h"

/* ─────────────────────────────────────────────────────────────────────────────
 * Structures internes
 * ───────────────────────────────────────────────────────────────────────────── */

typedef struct {
    int *nodes;      /* liste de sommets */
    int size;
    int capacity;
} NodeSet;

static NodeSet* set_create(int capacity) {
    NodeSet *s = malloc(sizeof(NodeSet));
    s->nodes    = malloc(capacity * sizeof(int));
    s->size     = 0;
    s->capacity = capacity;
    return s;
}

static void set_free(NodeSet *s) {
    free(s->nodes);
    free(s);
}

static NodeSet* set_copy(const NodeSet *s) {
    NodeSet *copy = set_create(s->capacity);
    copy->size = s->size;
    memcpy(copy->nodes, s->nodes, s->size * sizeof(int));
    return copy;
}

static void set_add(NodeSet *s, int v) {
    if (s->size < s->capacity)
        s->nodes[s->size++] = v;
}

static bool set_contains(const NodeSet *s, int v) {
    for (int i = 0; i < s->size; i++)
        if (s->nodes[i] == v) return true;
    return false;
}

/* Retourne l'intersection de s avec les voisins de v */
static NodeSet* set_intersect_neighbors(const Graph *g, const NodeSet *s, int v) {
    NodeSet *result = set_create(s->size);
    for (int i = 0; i < s->size; i++)
        if (graph_has_edge(g, v, s->nodes[i]))
            set_add(result, s->nodes[i]);
    return result;
}

/* ─────────────────────────────────────────────────────────────────────────────
 * Résultats globaux
 * ───────────────────────────────────────────────────────────────────────────── */

static int g_clique_count     = 0;
static int g_max_clique_size  = 0;
static int g_suspect_cliques  = 0;

static void print_clique(const Graph *g, const NodeSet *R) {
    g_clique_count++;
    if (R->size > g_max_clique_size) g_max_clique_size = R->size;

    /* Compter les suspects dans la clique */
    int suspects = 0;
    for (int i = 0; i < R->size; i++)
        if (g->vertices[R->nodes[i]].suspect) suspects++;

    printf("  Clique #%d (%d membres) : {", g_clique_count, R->size);
    for (int i = 0; i < R->size; i++) {
        printf("%s%s", g->vertices[R->nodes[i]].name,
               i < R->size - 1 ? ", " : "");
    }
    printf("}");

    if (suspects >= 2) {
        g_suspect_cliques++;
        printf("  \033[1;31m← ALERTE : %d suspects\033[0m", suspects);
    } else if (suspects == 1) {
        printf("  \033[1;33m← 1 suspect\033[0m");
    }
    printf("\n");
}

/* ─────────────────────────────────────────────────────────────────────────────
 * Algorithme de Bron–Kerbosch
 *
 *   R = clique courante (candidats déjà inclus)
 *   P = candidats à ajouter
 *   X = déjà traités (exclus)
 * ───────────────────────────────────────────────────────────────────────────── */

static void bron_kerbosch(const Graph *g,
                          NodeSet *R, NodeSet *P, NodeSet *X) {
    if (P->size == 0 && X->size == 0) {
        if (R->size >= 2) /* on s'intéresse aux cliques d'au moins 2 */
            print_clique(g, R);
        return;
    }

    /* Copie de P pour itérer (P est modifié pendant la boucle) */
    NodeSet *P_copy = set_copy(P);

    for (int i = 0; i < P_copy->size; i++) {
        int v = P_copy->nodes[i];

        /* new_R = R ∪ {v} */
        NodeSet *new_R = set_copy(R);
        set_add(new_R, v);

        /* new_P = P ∩ N(v) */
        NodeSet *new_P = set_intersect_neighbors(g, P, v);

        /* new_X = X ∩ N(v) */
        NodeSet *new_X = set_intersect_neighbors(g, X, v);

        bron_kerbosch(g, new_R, new_P, new_X);

        set_free(new_R);
        set_free(new_P);
        set_free(new_X);

        /* Déplacer v de P vers X */
        for (int j = 0; j < P->size; j++) {
            if (P->nodes[j] == v) {
                for (int k = j; k < P->size - 1; k++)
                    P->nodes[k] = P->nodes[k+1];
                P->size--;
                break;
            }
        }
        set_add(X, v);
    }

    set_free(P_copy);
}

/* ─────────────────────────────────────────────────────────────────────────────
 * Point d'entrée public
 * ───────────────────────────────────────────────────────────────────────────── */

int clique_find_all(const Graph *g) {
    g_clique_count    = 0;
    g_max_clique_size = 0;
    g_suspect_cliques = 0;

    NodeSet *R = set_create(g->num_vertices);
    NodeSet *P = set_create(g->num_vertices);
    NodeSet *X = set_create(g->num_vertices);

    /* P = tous les sommets */
    for (int i = 0; i < g->num_vertices; i++)
        set_add(P, i);

    printf("\n=== Recherche de cliques maximales (Bron-Kerbosch) ===\n");
    bron_kerbosch(g, R, P, X);

    printf("\n  Résumé :\n");
    printf("    Cliques trouvées       : %d\n", g_clique_count);
    printf("    Plus grande clique     : %d membres\n", g_max_clique_size);
    printf("    Cliques suspectes (≥2) : %d\n", g_suspect_cliques);

    set_free(R);
    set_free(P);
    set_free(X);

    return g_max_clique_size;
}

/* ─────────────────────────────────────────────────────────────────────────────
 * Vérifier si un ensemble de sommets forme une clique
 * ───────────────────────────────────────────────────────────────────────────── */

bool is_clique(const Graph *g, int vertices[], int n) {
    for (int i = 0; i < n; i++)
        for (int j = i + 1; j < n; j++)
            if (!graph_has_edge(g, vertices[i], vertices[j]))
                return false;
    return true;
}
