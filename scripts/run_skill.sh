#!/bin/bash
# Run a Second Brain skill via Claude Code CLI
# Usage: run_skill.sh <skill_name>
# Example: run_skill.sh morning_briefing

SKILL_NAME="$1"
SKILL_FILE="/root/curley/skills/${SKILL_NAME}.md"
CLAUDE_CLI="/root/.local/bin/claude"
MCP_CONFIG="/root/.claude/mcp.json"
LOG_DIR="/root/curley/logs"

mkdir -p "$LOG_DIR"

if [ ! -f "$SKILL_FILE" ]; then
    echo "Skill not found: $SKILL_FILE" >&2
    exit 1
fi

TIMESTAMP=$(date '+%Y-%m-%d_%H-%M-%S')
LOG_FILE="${LOG_DIR}/${SKILL_NAME}_${TIMESTAMP}.log"

echo "[${TIMESTAMP}] Running skill: ${SKILL_NAME}" >> "$LOG_FILE"

FORMATTING="/root/curley/skills/slack_formatting.md"
{ cat "$SKILL_FILE"; echo "---"; cat "$FORMATTING"; } | "$CLAUDE_CLI" -p \
    --allowedTools "mcp__notion__*,mcp__slack__*,mcp__gws__*,Read,Grep,Glob,Bash" \
    --mcp-config "$MCP_CONFIG" \
    >> "$LOG_FILE" 2>&1

EXIT_CODE=$?
echo "[$(date '+%Y-%m-%d_%H-%M-%S')] Skill ${SKILL_NAME} finished with exit code ${EXIT_CODE}" >> "$LOG_FILE"

# Keep only last 30 days of logs
find "$LOG_DIR" -name "*.log" -mtime +30 -delete 2>/dev/null

exit $EXIT_CODE
