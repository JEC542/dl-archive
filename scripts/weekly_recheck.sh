#!/bin/bash
# DataLounge CDX weekly re-check — runs via cron, notifies only on meaningful change.
# Notification channel: macOS desktop notification + append to RESCRAPE_ALERTS.md
# Thresholds: new_ids >= 2000 OR any pre-2015 snapshot appears OR job errors.

set -euo pipefail

# Script lives in scripts/; REPO_DIR must be the repo ROOT regardless of invocation cwd.
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
LOG_FILE="$REPO_DIR/logs/recheck.log"
ALERT_FILE="$REPO_DIR/RESCRAPE_ALERTS.md"
PYTHON="python3"

mkdir -p "$REPO_DIR/logs"

TIMESTAMP="$(date '+%Y-%m-%d %H:%M:%S')"
echo "" >> "$LOG_FILE"
echo "========================================" >> "$LOG_FILE"
echo "Re-check run: $TIMESTAMP" >> "$LOG_FILE"

# Run recheck_cdx.py, capture output
cd "$REPO_DIR"
set +e
OUTPUT=$($PYTHON "$SCRIPT_DIR/recheck_cdx.py" 2>> "$LOG_FILE")
EXIT_CODE=$?
set -e

echo "$OUTPUT" >> "$LOG_FILE"

# ── Parse results ─────────────────────────────────────────────────────────────

if [ $EXIT_CODE -ne 0 ]; then
    MSG="Re-check ERRORED (exit $EXIT_CODE). Check $LOG_FILE."
    echo "ERROR: $MSG" >> "$LOG_FILE"

    osascript -e "display notification \"$MSG\" with title \"DataLounge Archive ⚠️\" sound name \"Basso\""

    echo "" >> "$ALERT_FILE"
    echo "## $TIMESTAMP — ERROR" >> "$ALERT_FILE"
    echo "$MSG" >> "$ALERT_FILE"
    exit 1
fi

# Extract new IDs count from output line: "NEW IDs available for scraping     : N"
NEW_IDS=$(echo "$OUTPUT" | grep -i "NEW IDs available" | grep -oE '[0-9,]+' | tail -1 | tr -d ',' || echo "0")
NEW_IDS="${NEW_IDS:-0}"

# Detect pre-2015 flag: output contains "PRE-2015 SNAPSHOTS DETECTED"
PRE2015=""
if echo "$OUTPUT" | grep -q "PRE-2015 SNAPSHOTS DETECTED"; then
    PRE2015="YES"
fi

echo "Parsed: new_ids=$NEW_IDS pre2015=${PRE2015:-no}" >> "$LOG_FILE"

# ── Threshold check ───────────────────────────────────────────────────────────

SHOULD_NOTIFY=0
REASONS=""

if [ -n "$PRE2015" ]; then
    SHOULD_NOTIFY=1
    REASONS="🚨 PRE-2015 HISTORY DETECTED. "
fi

if [ "$NEW_IDS" -ge 2000 ] 2>/dev/null; then
    SHOULD_NOTIFY=1
    REASONS="${REASONS}${NEW_IDS} new thread IDs available."
fi

if [ $SHOULD_NOTIFY -eq 0 ]; then
    echo "No-op: new_ids=$NEW_IDS < 2000, no pre-2015. Silent." >> "$LOG_FILE"
    exit 0
fi

# ── Notify ────────────────────────────────────────────────────────────────────

SCRAPE_CMD="cd $REPO_DIR && nohup python3 scripts/phase1b_scrape.py >> logs/scrape.log 2>&1 &"

NOTIF_BODY="${REASONS} To scrape: run scripts/phase1b_scrape.py in dl-archive/"
osascript -e "display notification \"$NOTIF_BODY\" with title \"DataLounge Archive — Re-scrape Ready\" sound name \"Glass\""

# Append to RESCRAPE_ALERTS.md
echo "" >> "$ALERT_FILE"
echo "## $TIMESTAMP" >> "$ALERT_FILE"
echo "" >> "$ALERT_FILE"
echo "**${REASONS}**" >> "$ALERT_FILE"
echo "" >> "$ALERT_FILE"
echo "New IDs available: $NEW_IDS" >> "$ALERT_FILE"
if [ -n "$PRE2015" ]; then
    echo "**Pre-2015 snapshots detected — see recheck.log for thread IDs.**" >> "$ALERT_FILE"
fi
echo "" >> "$ALERT_FILE"
echo "To scrape the delta:" >> "$ALERT_FILE"
echo '```' >> "$ALERT_FILE"
echo "$SCRAPE_CMD" >> "$ALERT_FILE"
echo '```' >> "$ALERT_FILE"

echo "Notified: $REASONS" >> "$LOG_FILE"
