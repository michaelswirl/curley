# Slack Formatting Guide — Curley Family Second Brain

ALL Slack output from this system MUST use Slack Block Kit for rich, beautiful formatting. Never post plain text.

## Required Block Kit Structure

Every proactive message (briefings, reviews, alerts, shopping summaries) MUST use this pattern:

```json
{
  "channel": "CHANNEL_ID",
  "text": "Fallback text for notifications",
  "blocks": [
    {"type": "header", "text": {"type": "plain_text", "text": "Title with emoji"}},
    {"type": "context", "elements": [{"type": "mrkdwn", "text": "Subtitle or date"}]},
    {"type": "divider"},
    {"type": "section", "text": {"type": "mrkdwn", "text": "Content here"}},
    {"type": "divider"},
    {"type": "section", "text": {"type": "mrkdwn", "text": "More content"}},
    {"type": "context", "elements": [{"type": "mrkdwn", "text": "Footer info"}]}
  ]
}
```

## Slack mrkdwn Rules (NOT standard markdown)

- Bold: `*text*` (single asterisk, NOT double)
- Italic: `_text_`
- Strikethrough: `~text~`
- Code: `` `text` ``
- Bullet points: `•` character (NOT `-`)
- Line breaks: `\n`
- Links: `<url|display text>`
- User mentions: `<@U12345>`
- Channel mentions: `<#C12345>`
- Blockquote: `>` at start of line

## DO NOT USE
- `**text**` (standard markdown bold — won't render)
- `# heading` (no heading support in mrkdwn)
- `[text](url)` (standard markdown links — won't render)
- `-` for bullets (use `•` instead for cleaner look)
- `---` for dividers (use a divider block instead)

## Formatting Patterns

### Section with labeled items
```
*📅 Calendar*\n\n• Ella → Aachi (Mon–Wed schedule)\n• You: School 7:00–1:50\n• Ivy: School 8:00–2:20\n• 5:30pm — OTF class
```

### Status items with checkmarks
```
*✅ Completed*\n\n• ~Call plumber~ — done\n• ~Buy dog food~ — delivered
```

### Action items
```
*📋 Tasks Due*\n\n• Schedule Buddy's vet appointment _(medium)_\n• Call roofer about laundry room leak _(high)_
```

### Alert with options
```
*🚨 Conflict Detected*\n\n[Event A] overlaps with [Event B] on Thursday.\n\n*Options:*\n1️⃣ Reschedule A to Friday\n2️⃣ Cancel B\n3️⃣ Something else?\n\n_Reply with a number._
```

### Approval request
```
*🛒 Shopping Cart Ready*\n\n*Whole Foods* (8 items):\n• Salmon filets — 2\n• Rice — 1 bag\n• Spinach — organic\n\n*Total:* ~$85\n\n_Reply "go" to submit or tell me changes._
```

## Thread Responses (inbox processor replies)

For quick thread replies, Block Kit is optional. Use mrkdwn text:

Single item:
```
✅ Created task: *Call plumber about laundry room roof leak* _(medium priority)_
```

Multiple items:
```
Processed 3 items:\n\n• ✅ Added *paper towels* to Shopping _(household, Stop & Shop)_\n• ✅ Added *dog food* to Shopping _(household, recurring)_\n• ✅ Created task: *Schedule Buddy's vet appointment* _(medium)_
```

Follow-up question:
```
Which store do you want the dog food from? I have Stop & Shop on file but want to confirm.
```

## Channel IDs

- #michael-claude: `C0APDSZ4QSX`
- #ivy-claude: `C0APPS8KF52`
- #family: `C0APGS5QCR3`
- #curley-dev: `C0AQEGZ9ZDW`
- #claude-log: `C0AQEH0T15W`
