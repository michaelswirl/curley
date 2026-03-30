# Curley Family Second Brain

AI-powered family operating system. Design doc: `second-brain-design.md`

## Architecture

- **Notion** = the brain (all state, all context)
- **Claude Code on this VPS** = intelligence layer
- **Slack** = input/output (5 channels)
- **Cowork on Mac** = browser automation (future)

## MCP Servers

Configured in `~/.claude/mcp.json`:
- `notion` — Notion API (read/write all databases and pages)
- `slack` — Slack API (read/send messages)
- `gws` — Google Workspace (Calendar, Gmail, Drive, etc.)

## Notion Databases (Family Hub)

| Database | Data Source ID |
|----------|---------------|
| Tasks | `collection://a6e6669d-e0a6-46ff-aeb4-1e0a51d17b30` |
| Shopping | `collection://0854151c-1f04-414c-833a-9f66bafb6694` |
| People | `collection://f933eaa7-08cb-4cc7-8177-b2df17f69690` |
| Projects | `collection://646be11b-da1c-4af4-adc7-2e57a05e78f5` |
| Meals | `collection://6a445897-521d-459d-80b5-61a9edf46061` |
| Inbox | `collection://6208e8b1-0ffe-449f-bd3b-17783163f5fe` |
| Cowork Queue | `collection://4665110e-6348-442c-aa37-dc1d90873c55` |
| Skill Registry | `collection://01a0e442-13cd-4de3-a30a-e913fc8c5f75` |

## Notion Key Pages

| Page | ID |
|------|----|
| Family Hub | `332280da-0a47-8161-a460-c26e3c9e4656` |
| Dashboard | `332280da-0a47-810d-9a31-c43f6e612363` |
| Wiki | `332280da-0a47-811f-85c9-d9c9459c2b26` |
| Wiki > House | `332280da-0a47-8157-b161-fa14a68a1ceb` |
| Wiki > Recipes & Food | `332280da-0a47-81a0-892d-e74800f2d130` |
| Wiki > Household | `332280da-0a47-8156-aa7a-d69118a86711` |
| Michael's Corner | `332280da-0a47-810b-bfbd-c76db5126622` |
| Ivy's Corner | `332280da-0a47-8154-8c4f-fe2c23ade4da` |

## Slack Channels

| Channel | Env Var | Purpose |
|---------|---------|---------|
| #michael-claude | `SLACK_MICHAEL_CHANNEL` | Michael's personal line to Claude |
| #ivy-claude | `SLACK_IVY_CHANNEL` | Ivy's personal line to Claude |
| #family | `SLACK_FAMILY_CHANNEL` | Shared family channel |
| #curley-dev | `SLACK_DEV_CHANNEL` | System admin / dev mode |
| #claude-log | `SLACK_LOG_CHANNEL` | Audit trail (bot only) |

## Slack Bot

- Lives in `bot/slack_bot.py`, runs as `systemd` service `curley-bot`
- Restart: `systemctl restart curley-bot`
- Logs: `journalctl -u curley-bot -f`
- Routes messages by channel → invokes Claude CLI with skill prompts

## Skills

Skill prompt files live in `skills/`. The bot loads them and passes to Claude CLI.

- `skills/inbox_processor.md` — Core skill: parse, classify, route brain dumps
- `skills/morning_briefing.md` — 6am daily personalized briefings
- `skills/weekly_review.md` — Sunday 7pm week summary + meal plan
- `skills/conflict_resolver.md` — Calendar conflict detection and resolution
- `skills/shopping_manager.md` — Wednesday shopping list aggregation
- `skills/childcare_monitor.md` — 2-week childcare coverage lookahead

## Cron Jobs

Scheduled skills run via cron invoking Claude CLI. See `crontab -l`.

## Google Calendars

| Calendar | ID | Purpose |
|----------|----|---------|
| Family | `jae0iggsn5aempsgiqlfhlk9k0@group.calendar.google.com` | Shared family calendar — post events here |
| DOE | `6501951972dc9f1a8fc8fe11fa5b56c86340936f9790d65bd427a2c14170d7ca@group.calendar.google.com` | NYCDOE 2025-26 school year calendar (read-only reference) |
| Michael | `michaelcurley521@gmail.com` | Michael's personal calendar |

When creating events, post to the **Family** calendar by default. Check DOE calendar for school closures/breaks when doing childcare and scheduling checks.

## Environment

- All secrets in `.env` (never commit)
- Python venv at `venv/` with `slack-bolt`, `python-dotenv`
- Google Workspace CLI (`gws`) authenticated as `michaelcurley521@gmail.com`

## Rules

- Notion is the source of truth. All state lives there.
- Skills are stateless — read from Notion, act, write back.
- Low stakes = act freely. High stakes (money, contacting people) = ask first.
- Responses to Slack messages go in threads. Proactive messages are top-level.
