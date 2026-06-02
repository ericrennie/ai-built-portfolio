#!/bin/zsh
# Wrapper for launchd: load env vars, activate venv, run report.
set -euo pipefail

WORKSPACE="/path/to/workspace"
LOG_DIR="$WORKSPACE/logs"
mkdir -p "$LOG_DIR"

# Load secrets (ANTHROPIC_API_KEY, SMTP_*) from a file outside the workspace
# so they never get committed. Create ~/.config/weekly_gbu.env with:
#   export ANTHROPIC_API_KEY=...
#   export SMTP_HOST=smtp.office365.com
#   export SMTP_PORT=587
#   export SMTP_USER=user@example.com
#   export SMTP_PASSWORD=...
#   export SMTP_FROM=user@example.com
#
# Optional OneNote/Graph overrides (defaults shown):
#   export GBU_ONENOTE_SECTION="TME Team Space Check In"
#   export GRAPH_TENANT="organizations"      # or your Cisco tenant ID
#   export GRAPH_CLIENT_ID="14d82eec-204b-4c2f-b7e8-296a70dab67e"  # MS Graph PowerShell
#
# First-time setup for OneNote: run once interactively to cache the refresh token:
#   python3 /path/to/workspace/onenote_fetch.py --login
# The scheduled job runs non-interactively; it uses the cached refresh token.
# If the token expires (~90 days), re-run --login.
ENV_FILE="$HOME/.config/weekly_gbu.env"
if [[ -f "$ENV_FILE" ]]; then
  set -a
  source "$ENV_FILE"
  set +a
else
  echo "Missing $ENV_FILE" >&2
  exit 2
fi

source "$WORKSPACE/.venv/bin/activate"
cd "$WORKSPACE"

# Graph/OneNote auth is blocked by Cisco Conditional Access on this device.
# Skip the Graph attempt and use the paste-into-file workflow.
# To re-enable later (after IT unblocks): comment out the next line.
export GBU_DISABLE_ONENOTE=1

exec python3 generate_good_bad_ugly.py
