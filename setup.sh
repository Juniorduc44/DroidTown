#!/usr/bin/env bash
# =============================================================================
#  setup.sh — One-click DroidTown setup
#
#  Makes every root-folder command work "off the rip":
#    ./cli       — CLI agent (filesystem/shell)
#    ./scan      — security scan agent
#    ./browser   — browser automation agent
#    cli         — globally (after ~/.local/bin is on your PATH)
#
#  Usage:
#    cd /home/coder/DroidTown
#    ./setup.sh          # full setup: venv, deps, global installs
#    ./setup.sh --deps   # only (re)install Python dependencies
# =============================================================================
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
RED='\033[0;31m'
NC='\033[0m'

VENV_PYTHON="$ROOT/agents/venv/bin/python"
REQUIREMENTS="$ROOT/agents/requirements.txt"

echo -e "${CYAN}"
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║            DroidTown — one-click setup (setup.sh)            ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo -e "${NC}"
echo "  Project root: $ROOT"

DEPS_ONLY=0
if [ "${1:-}" = "--deps" ]; then
    DEPS_ONLY=1
fi

# ── 1. Python ────────────────────────────────────────────────────────────────
if ! command -v python3 >/dev/null 2>&1; then
    echo -e "${RED}❌ python3 is not installed. Install it first, then re-run setup.sh.${NC}"
    exit 1
fi
echo -e "${GREEN}✔${NC} python3: $(python3 --version)"

# ── 2. Virtual environment ───────────────────────────────────────────────────
if [ ! -x "$VENV_PYTHON" ]; then
    echo -e "${CYAN}📦 Creating venv at agents/venv ...${NC}"
    python3 -m venv "$ROOT/agents/venv"
fi
echo -e "${GREEN}✔${NC} venv ready at $VENV_PYTHON"

# ── 3. Dependencies ──────────────────────────────────────────────────────────
if [ ! -f "$REQUIREMENTS" ]; then
    echo -e "${RED}❌ requirements.txt not found at $REQUIREMENTS${NC}"
    exit 1
fi
echo -e "${CYAN}📦 Installing/upgrading dependencies (this may take a minute) ...${NC}"
"$VENV_PYTHON" -m pip install --upgrade pip >/dev/null 2>&1
"$VENV_PYTHON" -m pip install -U -r "$REQUIREMENTS" >/dev/null 2>&1
echo -e "${GREEN}✔${NC} dependencies installed"

# ── 4. Smoke test: import what agents need ───────────────────────────────────
echo -e "${CYAN}🧪 Smoke-testing agent imports ...${NC}"
"$VENV_PYTHON" -c "
import langchain, langchain_anthropic, langchain_openai, langchain_ollama
import rich, httpx, dotenv
print('  all agent imports OK')
" >/dev/null 2>&1
echo -e "${GREEN}✔${NC} agent imports OK"

# ── 5. Global installs (cli + browser → ~/.local/bin) ────────────────────────
if [ "$DEPS_ONLY" -eq 0 ]; then
    echo -e "${CYAN}🔗 Installing cli and browser globally (→ ~/.local/bin) ...${NC}"
    "$ROOT/cli" --install >/dev/null 2>&1 || true
    "$ROOT/browser" --install >/dev/null 2>&1 || true

    if [ -L "$HOME/.local/bin/cli" ]; then
        echo -e "${GREEN}✔${NC} cli installed globally: $HOME/.local/bin/cli"
    else
        echo -e "${YELLOW}⚠${NC} cli global install skipped (symlink not created)"
    fi
    if [ -L "$HOME/.local/bin/browser" ]; then
        echo -e "${GREEN}✔${NC} browser installed globally: $HOME/.local/bin/browser"
    else
        echo -e "${YELLOW}⚠${NC} browser global install skipped (symlink not created)"
    fi

    # ── 6. PATH check ────────────────────────────────────────────────────────
    if ! echo "$PATH" | tr ':' '\n' | grep -qx "$HOME/.local/bin"; then
        echo ""
        echo -e "${YELLOW}⚠  ~/.local/bin is NOT in your PATH.${NC}"
        echo -e "   Add this to your ~/.bashrc or ~/.zshrc, then reload your shell:"
        echo -e "   ${CYAN}export PATH=\"\$HOME/.local/bin:\$PATH\"${NC}"
        echo -e "   After that you can type ${GREEN}cli${NC} or ${GREEN}browser${NC} from any folder."
    else
        echo -e "${GREEN}✔${NC} ~/.local/bin is in your PATH — cli/browser work from anywhere."
    fi
fi

# ── 7. Entrypoint checks ─────────────────────────────────────────────────────
echo ""
echo -e "${CYAN}🔎 Entrypoint status:${NC}"
for entry in cli scan browser; do
    if [ -x "$ROOT/$entry" ]; then
        echo -e "  ${GREEN}✔${NC} ./$entry  (executable)"
    else
        echo -e "  ${RED}✘${NC} ./$entry  (not executable — run: chmod +x $entry)"
    fi
done

# ── 8. Ollama info (informational, never fatal) ──────────────────────────────
if command -v ollama >/dev/null 2>&1 && curl -s -m 3 http://localhost:11434/api/tags >/dev/null 2>&1; then
    echo -e "${GREEN}✔${NC} Ollama reachable at http://localhost:11434"
else
    echo -e "${YELLOW}ℹ${NC} Ollama not reachable at localhost:11434 (optional — set CLAUDE_API_KEY or OPENAI_BASE_URL instead)"
fi

# ── 9. Summary ───────────────────────────────────────────────────────────────
echo ""
echo -e "${GREEN}"
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║             DroidTown setup complete ✅                      ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo -e "${NC}"
echo -e "  From this folder (${YELLOW}$ROOT${NC}):"
echo -e "    ${CYAN}./cli \"your task\"${NC}        — run a CLI agent task"
echo -e "    ${CYAN}./scan <file|folder>${NC}     — run a security scan"
echo -e "    ${CYAN}./browser \"your task\"${NC}    — run a browser agent task"
echo ""
if echo "$PATH" | tr ':' '\n' | grep -qx "$HOME/.local/bin"; then
    echo -e "  From anywhere (global install active):"
    echo -e "    ${CYAN}cli \"your task\"${NC}          — run a CLI agent task"
    echo -e "    ${CYAN}browser \"your task\"${NC}      — run a browser agent task"
fi
echo ""
echo -e "  Re-run anytime: ${CYAN}./setup.sh${NC}"
echo -e "  Deps only:      ${CYAN}./setup.sh --deps${NC}"
