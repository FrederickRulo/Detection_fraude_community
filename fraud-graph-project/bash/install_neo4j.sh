#!/bin/bash
# =============================================================================
# install_neo4j.sh — Installation automatique de Neo4j sur Ubuntu/Debian
# Projet : Détection de fraude et analyse de communautés
# =============================================================================

set -e

NEO4J_VERSION="5.18.0"
NEO4J_PASSWORD="fraudgraph2024"
LOG_FILE="/var/log/neo4j_install.log"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log() { echo -e "${GREEN}[✔]${NC} $1" | tee -a "$LOG_FILE"; }
warn() { echo -e "${YELLOW}[⚠]${NC} $1" | tee -a "$LOG_FILE"; }
error() { echo -e "${RED}[✘]${NC} $1" | tee -a "$LOG_FILE"; exit 1; }
info() { echo -e "${BLUE}[i]${NC} $1" | tee -a "$LOG_FILE"; }

echo "=============================================="
echo "  Neo4j Installation — Fraud Graph Project"
echo "=============================================="
echo ""

# Vérification des droits root
if [[ $EUID -ne 0 ]]; then
   error "Ce script doit être exécuté en tant que root (sudo)."
fi

# Vérification de l'OS
if ! grep -qEi "debian|ubuntu" /etc/os-release 2>/dev/null; then
    warn "OS non détecté comme Debian/Ubuntu. Continuez avec précaution."
fi

# 1. Mise à jour du système
info "Mise à jour des paquets système..."
apt-get update -qq >> "$LOG_FILE" 2>&1
apt-get install -y wget curl gnupg apt-transport-https lsb-release >> "$LOG_FILE" 2>&1
log "Paquets système mis à jour."

# 2. Vérification / installation de Java 17
info "Vérification de Java..."
if java -version 2>&1 | grep -q "17\|21"; then
    log "Java déjà installé."
else
    info "Installation d'OpenJDK 17..."
    apt-get install -y openjdk-17-jdk >> "$LOG_FILE" 2>&1
    log "Java 17 installé."
fi

# 3. Ajout du dépôt Neo4j
info "Ajout du dépôt Neo4j..."
wget -qO - https://debian.neo4j.com/neotechnology.gpg.key | \
    gpg --dearmor -o /etc/apt/trusted.gpg.d/neotechnology.gpg 2>/dev/null || \
    warn "Impossible de récupérer la clé GPG (mode hors-ligne ?) — continuez manuellement."

echo "deb https://debian.neo4j.com stable latest" > /etc/apt/sources.list.d/neo4j.list
apt-get update -qq >> "$LOG_FILE" 2>&1
log "Dépôt Neo4j ajouté."

# 4. Installation de Neo4j
info "Installation de Neo4j Community Edition..."
apt-get install -y neo4j >> "$LOG_FILE" 2>&1
log "Neo4j installé."

# 5. Configuration
info "Configuration de Neo4j..."
NEO4J_CONF="/etc/neo4j/neo4j.conf"

# Activer l'accès distant
sed -i 's/#server.default_listen_address=0.0.0.0/server.default_listen_address=0.0.0.0/' "$NEO4J_CONF" 2>/dev/null || true
sed -i 's/#dbms.default_listen_address=0.0.0.0/dbms.default_listen_address=0.0.0.0/' "$NEO4J_CONF" 2>/dev/null || true

# Augmenter la mémoire heap pour les grands graphes
cat >> "$NEO4J_CONF" << 'EOF'

# Fraud Graph Project — Custom settings
server.memory.heap.initial_size=512m
server.memory.heap.max_size=2g
server.memory.pagecache.size=512m
EOF
log "Neo4j configuré."

# 6. Définir le mot de passe admin
info "Définition du mot de passe Neo4j..."
neo4j-admin dbms set-initial-password "$NEO4J_PASSWORD" >> "$LOG_FILE" 2>&1 || \
    warn "Mot de passe déjà défini ou neo4j-admin non disponible."

# 7. Démarrage du service
info "Démarrage du service Neo4j..."
systemctl enable neo4j >> "$LOG_FILE" 2>&1
systemctl start neo4j >> "$LOG_FILE" 2>&1

# Attente du démarrage
info "Attente du démarrage de Neo4j (30s)..."
sleep 10
for i in {1..4}; do
    if systemctl is-active --quiet neo4j; then
        log "Neo4j est actif !"
        break
    fi
    info "Tentative $i/4..."
    sleep 5
done

# 8. Vérification finale
echo ""
echo "=============================================="
if systemctl is-active --quiet neo4j; then
    log "✅ Installation réussie !"
    echo ""
    echo "  Browser : http://localhost:7474"
    echo "  Bolt    : bolt://localhost:7687"
    echo "  Login   : neo4j / $NEO4J_PASSWORD"
else
    error "Neo4j ne semble pas démarré. Vérifiez : journalctl -u neo4j"
fi
echo "=============================================="
