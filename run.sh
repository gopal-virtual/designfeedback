#!/bin/bash
# run.sh — Run the design feedback pipeline operations
#
# Usage:
#   ./run.sh setup              Pre-flight checks, create .env if missing
#   ./run.sh pull               Pull fresh PostHog metrics
#   ./run.sh pull --dry-run     Validate credentials without writing
#   ./run.sh audit <label>      Scaffold a new audit version
#   ./run.sh audit <label> --capture                Auto-screenshot (needs Playwright)
#   ./run.sh audit <label> --capture --url-base URL  Screenshot from custom URL
#   ./run.sh status             Show current pipeline state
#   ./run.sh help               Show this help

set -e

# Change to the project directory
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# ---------------------------------------------------------------------------
# Colors (disabled if not a terminal)
# ---------------------------------------------------------------------------
if [ -t 1 ]; then
  RED='\033[0;31m'
  GREEN='\033[0;32m'
  YELLOW='\033[0;33m'
  BLUE='\033[0;34m'
  BOLD='\033[1m'
  NC='\033[0m'
else
  RED='' GREEN='' YELLOW='' BLUE='' BOLD='' NC=''
fi

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
check_python3() {
  if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ python3 not found.${NC}"
    echo "   Fix: Install Python 3.8+ from https://python.org/downloads/"
    exit 1
  fi
}

ensure_executable() {
  if [ ! -x "$SCRIPT_DIR/run.sh" ]; then
    chmod +x "$SCRIPT_DIR/run.sh"
  fi
}

# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
show_help() {
  echo ""
  echo -e "${BOLD}Design Feedback Pipeline${NC}"
  echo ""
  echo -e "Usage: ${BLUE}./run.sh${NC} [command] [options]"
  echo ""
  echo "Commands:"
  echo -e "  ${GREEN}setup${NC}               Validate your environment and create .env if needed"
  echo -e "  ${GREEN}pull${NC}                Pull fresh usage data from PostHog"
  echo -e "  ${GREEN}pull --dry-run${NC}       Validate credentials without writing to file"
  echo -e "  ${GREEN}audit <label>${NC}        Create a new versioned design audit directory"
  echo -e "  ${GREEN}audit <label> --capture${NC}"
  echo "                      Auto-capture screenshots using Playwright"
  echo -e "  ${GREEN}audit <label> --capture --url-base <url>${NC}"
  echo "                      Screenshot from a custom URL (e.g., localhost)"
  echo -e "  ${GREEN}status${NC}              Show current pipeline state"
  echo -e "  ${GREEN}help${NC}                Show this help menu"
  echo ""
  echo "Examples:"
  echo "  ./run.sh setup"
  echo "  ./run.sh pull"
  echo "  ./run.sh pull --dry-run"
  echo "  ./run.sh audit \"dashboard-redesign\""
  echo "  ./run.sh audit \"baseline\" --capture"
  echo "  ./run.sh audit \"local-test\" --capture --url-base http://localhost:3000"
  echo ""
}

cmd_setup() {
  echo ""
  echo -e "${BOLD}  🔧 Running setup checks...${NC}"
  echo ""

  check_python3
  ensure_executable

  # Create .env from template if missing
  if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
      echo -e "${YELLOW}⚠️  .env file not found — creating from .env.example...${NC}"
      cp .env.example .env
      echo -e "${GREEN}✅ Created .env${NC}"
      echo ""
      echo -e "${BOLD}  ⚡ Next: open .env and fill in your PostHog credentials.${NC}"
      echo ""
      echo "     POSTHOG_API_KEY     → PostHog → Settings → Personal API keys"
      echo "     POSTHOG_PROJECT_ID  → PostHog → Settings → Project → Project ID"
      echo "     POSTHOG_HOST        → Usually https://us.posthog.com (default)"
      echo ""
      echo "  Then re-run: ./run.sh setup"
      echo ""
      exit 0
    else
      echo -e "${RED}❌ Neither .env nor .env.example found.${NC}"
      echo "   Create a .env file with POSTHOG_API_KEY, POSTHOG_PROJECT_ID, POSTHOG_HOST."
      exit 1
    fi
  fi

  # Run full preflight checks
  python3 scripts/preflight.py
}

cmd_pull() {
  check_python3

  echo ""
  echo -e "${BOLD}  🤖 Pulling analytics from PostHog...${NC}"
  echo ""

  # Pass through all arguments (e.g., --dry-run)
  python3 scripts/posthog_pull.py "$@"
}

cmd_audit() {
  check_python3

  local label="$1"
  if [ -z "$label" ]; then
    echo -e "${RED}❌ Error: Please provide a label for the audit.${NC}"
    echo ""
    echo "  Usage:"
    echo "    ./run.sh audit \"your-redesign-label\""
    echo "    ./run.sh audit \"your-label\" --capture"
    echo "    ./run.sh audit \"your-label\" --capture --url-base http://localhost:3000"
    echo ""
    exit 1
  fi

  shift  # Remove the label from args
  echo ""
  echo -e "${BOLD}  📸 Creating new audit version...${NC}"

  python3 scripts/audit_capture.py --label "$label" "$@"
}

cmd_status() {
  check_python3

  echo ""
  echo -e "${BOLD}  📊 Pipeline Status${NC}"
  echo ""

  python3 scripts/preflight.py --quick 2>/dev/null || true

  echo ""
  echo -e "${BOLD}  Pipeline State:${NC}"
  echo ""

  # Last pull date
  if [ -f "facts/usage-insights.md" ]; then
    last_pull=$(grep "^## Pull:" facts/usage-insights.md | tail -1 | sed 's/## Pull: //' | sed 's/ —.*//')
    if [ -n "$last_pull" ]; then
      echo -e "  Last PostHog pull:  ${GREEN}${last_pull}${NC}"
    else
      echo -e "  Last PostHog pull:  ${YELLOW}never${NC}"
    fi
  else
    echo -e "  Last PostHog pull:  ${RED}never (file missing)${NC}"
  fi

  # Audit versions
  if [ -d "audits" ]; then
    audit_count=$(find audits -maxdepth 1 -type d -name 'v*' | wc -l | tr -d ' ')
    if [ "$audit_count" -gt 0 ]; then
      echo -e "  Audit versions:     ${GREEN}${audit_count}${NC}"
      for d in audits/v*/; do
        [ -d "$d" ] && echo "    - $(basename "$d")"
      done
    else
      echo -e "  Audit versions:     ${YELLOW}none${NC}"
    fi
  else
    echo -e "  Audit versions:     ${RED}none (directory missing)${NC}"
  fi

  # Playwright
  if python3 -c "import playwright" 2>/dev/null; then
    echo -e "  Auto-screenshots:   ${GREEN}available (Playwright installed)${NC}"
  else
    echo -e "  Auto-screenshots:   ${YELLOW}unavailable (pip install playwright)${NC}"
  fi

  echo ""
}

# ---------------------------------------------------------------------------
# Main dispatch
# ---------------------------------------------------------------------------
case "$1" in
  setup)
    cmd_setup
    ;;
  pull)
    shift
    cmd_pull "$@"
    ;;
  audit)
    shift
    cmd_audit "$@"
    ;;
  status)
    cmd_status
    ;;
  help)
    show_help
    ;;
  "")
    show_help
    ;;
  *)
    echo -e "${RED}❌ Unknown command: $1${NC}"
    echo ""
    show_help
    exit 1
    ;;
esac
