#!/bin/bash
# run.sh — Run the design feedback pipeline operations

set -e

# Change to the project directory
cd "$(dirname "$0")"

show_help() {
  echo "Usage: ./run.sh [command] [options]"
  echo ""
  echo "Commands:"
  echo "  pull            Pull fresh usage data from PostHog and append to usage-insights.md"
  echo "  audit <label>   Create a new versioned design audit directory under audits/"
  echo "  help            Show this help menu"
  echo ""
  echo "Examples:"
  echo "  ./run.sh pull"
  echo "  ./run.sh audit \"dashboard-redesign\""
}

case "$1" in
  pull)
    echo "🤖 Pulling analytics from PostHog..."
    python3 scripts/posthog_pull.py
    ;;
  audit)
    if [ -z "$2" ]; then
      echo "❌ Error: Please provide a label for the audit."
      echo "Usage: ./run.sh audit \"your-redesign-label\""
      exit 1
    fi
    echo "📸 Creating new audit version..."
    python3 scripts/audit_capture.py --label "$2"
    ;;
  help|*)
    show_help
    ;;
esac
