#!/usr/bin/env python3
"""
Curley Family Second Brain — Slack Bot

Listens for messages via Socket Mode, routes by channel:
- #michael-claude / #ivy-claude → Inbox Processor with user context
- #family → Inbox Processor with sender identification
- #curley-dev → Dev mode (full system access)
- #claude-log → No processing (write-only audit trail)

Responses are threaded. Proactive messages are top-level posts.
"""

import os
import sys
import json
import logging
import subprocess
import threading
from pathlib import Path

from dotenv import load_dotenv
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

# Load environment
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger("curley-bot")

# Config
BOT_TOKEN = os.environ["SLACK_BOT_TOKEN"]
APP_TOKEN = os.environ["SLACK_APP_TOKEN"]
BOT_USER_ID = os.environ["SLACK_BOT_USER_ID"]

CHANNELS = {
    "michael": os.environ["SLACK_MICHAEL_CHANNEL"],
    "ivy": os.environ["SLACK_IVY_CHANNEL"],
    "family": os.environ["SLACK_FAMILY_CHANNEL"],
    "dev": os.environ["SLACK_DEV_CHANNEL"],
    "log": os.environ["SLACK_LOG_CHANNEL"],
}

# Reverse lookup: channel_id → channel name
CHANNEL_MAP = {v: k for k, v in CHANNELS.items()}

# Claude Code CLI path
CLAUDE_CLI = os.environ.get("CLAUDE_CLI", "/root/.local/bin/claude")

# Skill prompts
SKILLS_DIR = Path(__file__).resolve().parent.parent / "skills"
INBOX_PROCESSOR_PROMPT = (SKILLS_DIR / "inbox_processor.md").read_text()
SLACK_FORMATTING_GUIDE = (SKILLS_DIR / "slack_formatting.md").read_text()

app = App(token=BOT_TOKEN)


def audit_log(action: str, detail: str = ""):
    """Post to #claude-log for audit trail."""
    try:
        text = f"*{action}*"
        if detail:
            text += f"\n{detail}"
        app.client.chat_postMessage(channel=CHANNELS["log"], text=text)
    except Exception as e:
        log.error(f"Failed to post audit log: {e}")


def invoke_claude(prompt: str, working_dir: str = "/root/curley") -> str:
    """Invoke Claude Code CLI and return the response."""
    try:
        cmd = [
            CLAUDE_CLI, "-p",
            "--allowedTools", "mcp__notion__*,mcp__slack__*,mcp__gws__*,Read,Grep,Glob,Bash",
            "--mcp-config", "/root/.claude/mcp.json",
        ]
        result = subprocess.run(
            cmd,
            input=prompt,
            capture_output=True,
            text=True,
            timeout=300,  # 5 min timeout
            cwd=working_dir,
        )
        if result.returncode != 0:
            log.error(f"Claude CLI error: {result.stderr}")
            return f"Error running Claude: {result.stderr[:500]}"
        return result.stdout.strip()
    except subprocess.TimeoutExpired:
        return "Claude timed out after 5 minutes."
    except Exception as e:
        log.error(f"Failed to invoke Claude: {e}")
        return f"Error: {e}"


def get_user_name(user_id: str) -> str:
    """Resolve Slack user ID to display name."""
    try:
        resp = app.client.users_info(user=user_id)
        profile = resp["user"]["profile"]
        return profile.get("display_name") or profile.get("real_name") or "Unknown"
    except Exception:
        return "Unknown"


def get_thread_history(channel_id: str, thread_ts: str, limit: int = 20) -> str:
    """Fetch thread history and format as conversation context."""
    try:
        resp = app.client.conversations_replies(
            channel=channel_id,
            ts=thread_ts,
            limit=limit,
        )
        messages = resp.get("messages", [])
        if len(messages) <= 1:
            return ""

        history_lines = []
        for msg in messages[:-1]:  # Exclude the current message (last one)
            uid = msg.get("user", "")
            text = msg.get("text", "")
            if uid == BOT_USER_ID:
                history_lines.append(f"Claude: {text}")
            else:
                name = get_user_name(uid)
                history_lines.append(f"{name}: {text}")

        return "\n".join(history_lines)
    except Exception as e:
        log.error(f"Failed to fetch thread history: {e}")
        return ""


def build_inbox_prompt(user: str, message: str, thread_context: str = "") -> str:
    """Build the Inbox Processor prompt for a user message."""
    context_block = ""
    if thread_context:
        context_block = f"""
## Thread Context (previous messages in this conversation)

{thread_context}

---
"""

    return f"""{INBOX_PROCESSOR_PROMPT}

---

{SLACK_FORMATTING_GUIDE}

---
{context_block}
## Current Message

**User:** {user}
**Message:** {message}

Process this message now. If this is a reply in a thread, use the thread context above to understand what's being discussed. If the user is answering a question you asked, use their answer to take the appropriate action.

Take action using the Notion MCP tools, then respond concisely. If you need more information to complete an action, ask a follow-up question."""


def build_dev_prompt(message: str, thread_context: str = "") -> str:
    """Build the dev mode prompt."""
    context_block = ""
    if thread_context:
        context_block = f"""
## Thread Context (previous messages in this conversation)

{thread_context}

---
"""

    return f"""{INBOX_PROCESSOR_PROMPT}

---
{context_block}
## DEV MODE

You are in dev mode. The operator (Michael) is sending commands via #curley-dev.
You have full system access — build/modify skills, debug issues, test features, check system health, read/write any Notion database, inspect system state.

**Command:** {message}

Do what's asked."""


def handle_message_async(channel_id: str, user_id: str, text: str, thread_ts: str, event_ts: str):
    """Process a message in a background thread."""
    channel_name = CHANNEL_MAP.get(channel_id, "unknown")

    # Fetch thread history if this is a threaded reply
    thread_context = ""
    if thread_ts:
        thread_context = get_thread_history(channel_id, thread_ts)

    # Determine user and prompt
    if channel_name == "michael":
        user = "Michael"
        prompt = build_inbox_prompt(user, text, thread_context)
    elif channel_name == "ivy":
        user = "Ivy"
        prompt = build_inbox_prompt(user, text, thread_context)
    elif channel_name == "family":
        user = get_user_name(user_id)
        prompt = build_inbox_prompt(user, text, thread_context)
    elif channel_name == "dev":
        user = "Michael (dev)"
        prompt = build_dev_prompt(text, thread_context)
    else:
        return

    log.info(f"Processing message from {user} in #{channel_name}: {text[:80]}...")
    audit_log(f"Processing", f"Channel: #{channel_name}\nUser: {user}\nMessage: {text[:200]}")

    # Invoke Claude
    response = invoke_claude(prompt)

    # Reply in thread
    reply_ts = thread_ts or event_ts
    try:
        app.client.chat_postMessage(
            channel=channel_id,
            text=response,
            thread_ts=reply_ts,
        )
    except Exception as e:
        log.error(f"Failed to post response: {e}")

    audit_log(f"Responded", f"Channel: #{channel_name}\nResponse: {response[:300]}")


@app.event("message")
def handle_message(event, say):
    """Route incoming messages by channel."""
    # Ignore bot messages, message_changed, etc.
    subtype = event.get("subtype")
    if subtype is not None:
        return

    user_id = event.get("user", "")
    text = event.get("text", "").strip()
    channel_id = event.get("channel", "")
    thread_ts = event.get("thread_ts")
    event_ts = event.get("ts")

    # Ignore own messages
    if user_id == BOT_USER_ID:
        return

    # Ignore empty messages
    if not text:
        return

    # Ignore #claude-log
    if channel_id == CHANNELS["log"]:
        return

    # Ignore unknown channels
    if channel_id not in CHANNEL_MAP:
        return

    # Process in background thread so we don't block the socket
    t = threading.Thread(
        target=handle_message_async,
        args=(channel_id, user_id, text, thread_ts, event_ts),
        daemon=True,
    )
    t.start()


def main():
    log.info("Starting Curley Second Brain Slack bot...")
    log.info(f"Channels: {json.dumps({k: v for k, v in CHANNELS.items()}, indent=2)}")
    audit_log("Bot started", "Curley Second Brain bot is online.")

    handler = SocketModeHandler(app, APP_TOKEN)
    handler.start()


if __name__ == "__main__":
    main()
