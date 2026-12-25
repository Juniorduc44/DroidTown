#!/usr/bin/env bash
# =============================================================================
#  start.sh — Start VSCode in Docker
#
#  Usage:
#    ./start.sh                    # Uses current directory as project folder
#    ./start.sh /path/to/project   # Mounts a specific folder
#    ./start.sh ~/my-project       # ~ expansion works too
# =============================================================================

set -e

IMAGE_NAME="vscode-docker-custom"
CONTAINER_NAME="vscode-docker"
VOLUME_NAME="vscode-docker-data"
PORT=8080
PASSWORD_FILE="$HOME/.vscode-docker-password"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
RED='\033[0;31m'
NC='\033[0m'

# ── Resolve the project folder ──────────────────────────────────────────────
if [ -n "$1" ]; then
    PROJECT_FOLDER="$(realpath "$1")"
else
    PROJECT_FOLDER="$(pwd)"
fi

if [ ! -d "$PROJECT_FOLDER" ]; then
    echo -e "${RED}Error: '$PROJECT_FOLDER' is not a valid directory.${NC}"
    exit 1
fi

echo -e "${CYAN}"
echo "╔══════════════════════════════════════════╗"
echo "║     VSCode-in-Docker  —  Starting        ║"
echo "╚══════════════════════════════════════════╝"
echo -e "${NC}"
echo -e "  📁 Project folder: ${YELLOW}$PROJECT_FOLDER${NC}"

# ── Check image exists ──────────────────────────────────────────────────────
if ! docker image inspect "$IMAGE_NAME" &>/dev/null; then
    echo -e "${RED}Image '$IMAGE_NAME' not found. Run ./setup.sh first.${NC}"
    exit 1
fi

# ── Handle already-running container ───────────────────────────────────────
if docker ps -q -f "name=^${CONTAINER_NAME}$" | grep -q .; then
    RUNNING_FOLDER=$(docker inspect "$CONTAINER_NAME" \
        --format '{{ range .Mounts }}{{ if eq .Destination "/home/coder/project" }}{{ .Source }}{{ end }}{{ end }}')

    if [ "$RUNNING_FOLDER" = "$PROJECT_FOLDER" ]; then
        echo -e "${GREEN}✔ VSCode is already running with this folder!${NC}"
    else
        echo -e "${YELLOW}VSCode is running with a different folder: $RUNNING_FOLDER${NC}"
        echo -e "${YELLOW}Stopping it and restarting with: $PROJECT_FOLDER${NC}"
        docker stop "$CONTAINER_NAME" &>/dev/null || true
        sleep 1
    fi
fi

# ── If stopped container exists, remove it ─────────────────────────────────
if docker ps -aq -f "name=^${CONTAINER_NAME}$" | grep -q .; then
    docker rm -f "$CONTAINER_NAME" &>/dev/null || true
fi

# ── Read password ───────────────────────────────────────────────────────────
if [ ! -f "$PASSWORD_FILE" ]; then
    echo -e "${RED}Password file not found. Run ./setup.sh first.${NC}"
    exit 1
fi
PASSWORD=$(cat "$PASSWORD_FILE")

# ── Start the container ─────────────────────────────────────────────────────
echo -e "  🐳 Starting container..."

docker run -d \
    --name "$CONTAINER_NAME" \
    -p "$PORT:8080" \
    -v "$PROJECT_FOLDER:/home/coder/project" \
    -v "$VOLUME_NAME:/home/coder/.local/share/code-server" \
    -e "PASSWORD=$PASSWORD" \
    -e "DOCKER_USER=$USER" \
    -u "$(id -u):$(id -g)" \
    --restart unless-stopped \
    "$IMAGE_NAME" \
    --bind-addr 0.0.0.0:8080 \
    /home/coder/project \
    > /dev/null

# ── Wait for it to be ready ─────────────────────────────────────────────────
echo -ne "  ⏳ Waiting for VSCode to be ready"
for i in {1..20}; do
    if curl -s "http://localhost:$PORT" &>/dev/null; then
        break
    fi
    echo -n "."
    sleep 1
done
echo ""

# ── Open browser ────────────────────────────────────────────────────────────
sleep 1
xdg-open "http://localhost:$PORT" 2>/dev/null || true

# ── Done ───────────────────────────────────────────────────────────────────
echo ""
echo -e "${GREEN}╔══════════════════════════════════════════╗"
echo -e "║           VSCode is running! ✅           ║"
echo -e "╚══════════════════════════════════════════╝${NC}"
echo ""
echo -e "  🌐 URL:      ${CYAN}http://localhost:$PORT${NC}"
echo -e "  🔑 Password: ${YELLOW}$PASSWORD${NC}"
echo -e "  📁 Folder:   ${YELLOW}$PROJECT_FOLDER${NC}"
echo -e "     (mounted as /home/coder/project inside VSCode)"
echo ""
echo -e "  ${CYAN}The terminal inside VSCode sees the Docker filesystem.${NC}"
echo -e "  ${CYAN}Your project files are at ~/project inside the container.${NC}"
echo ""
echo -e "  Stop with: ${YELLOW}./stop.sh${NC}"
echo ""
