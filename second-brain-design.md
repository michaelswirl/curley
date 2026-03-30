# Curley Family Second Brain — System Design Document

**Version:** 1.0 — Final
**Date:** March 29, 2026
**Author:** Michael Curley

---

## 1. System Overview

### What This Is

An AI-powered family operating system that captures, organizes, and acts on everything in the Curley family's life. The system uses Notion as the shared brain (context engine), Claude as the intelligence layer, and a combination of API integrations and browser automation to take action.

### Design Principles

1. **Notion is the brain.** All context, all state, all knowledge lives in Notion. Nothing lives only in a skill or a script.
2. **Skills are stateless workers.** Every skill reads from Notion, does its job, writes back to Notion. Skills can be added, removed, or rewritten without breaking anything.
3. **Context compounds over time.** Every interaction teaches the system something. Pages grow richer, patterns emerge, recommendations improve.
4. **Zero-friction capture.** Brain dumps go in raw. The system classifies and routes. You never think about where something goes.
5. **High autonomy, human approval on high stakes.** Claude acts freely on low-stakes work (creating tasks, updating context, organizing). Always asks before spending money or contacting people.

### Architecture

```
┌─────────────────────────────────────────────────┐
│                  INPUT LAYER                     │
│  Slack DM · Shared Slack · Notion Inbox          │
│  (Future: Google Assistant via Home Assistant)    │
└──────────────────────┬──────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────┐
│              INTELLIGENCE LAYER                  │
│                                                  │
│   Inbox Processor → classifies & routes          │
│   Context Enricher → accumulates knowledge       │
│   Scheduled Skills → briefings, reviews, plans   │
│   Triggered Skills → conflicts, reminders        │
│                                                  │
│   ┌──────────────┐    ┌───────────────────┐     │
│   │ Linux VPS    │    │ Mac Desktop       │     │
│   │ Claude Code  │    │ Claude Cowork     │     │
│   │ Slack Bot    │    │ Browser sessions  │     │
│   │ MCP Servers  │    │                   │     │
│   │ Cron Jobs    │    │                   │     │
│   └──────────────┘    └───────────────────┘     │
│         ▲ Tailscale mesh network ▲               │
└──────────────────────┬──────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────┐
│              NOTION (THE BRAIN)                  │
│                                                  │
│   Databases: Tasks · Shopping · People ·         │
│              Projects · Meals · Inbox ·           │
│              Cowork Queue · Skill Registry        │
│                                                  │
│   Pages: People context · Project docs ·         │
│          Wiki reference · Accumulated knowledge  │
│                                                  │
│   Dashboard: Family overview · Michael's corner  │
└──────────────────────┬──────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────┐
│              OUTPUT LAYER                        │
│                                                  │
│   API: Google Calendar · Notion · Slack          │
│   Cowork: Instacart · Amazon · Sleeper ·         │
│           Google Messages · Google Home           │
│   (Future: Google Home speakers via              │
│    Home Assistant TTS)                           │
└─────────────────────────────────────────────────┘
```

### Infrastructure

| Component | Role | Location | Connection |
|-----------|------|----------|------------|
| Linux VPS | Claude Code CLI, MCP servers, Slack bot, cron jobs | Remote | Tailscale |
| Mac Desktop | Claude Cowork, browser automation, logged-in sessions | Home | Tailscale |
| Notion | Shared brain, all databases and context, Cowork Queue (handoff layer) | Cloud | API via MCP |
| Google Calendar | Calendar source of truth | Cloud | API via MCP |
| Slack | Input/output channel, decision interface, Slack bot listener | Cloud | API via MCP |

---

## 2. Family Map

### People

| Name | Nickname | Role | Schedule |
|------|----------|------|----------|
| Michael Curley | — | Dad, system operator | School 7:00–1:50, afternoons free |
| Ivy Motha-Curley | — | Mom | School 7:20–3:20 Mon, 8:00–2:20 Tue–Fri |
| Ella Curley | — | Daughter, toddler (2–4) | See childcare schedule |
| Buddy | — | Dog | Vet + grooming |
| Dhammi | Ammi | Ivy's mom, Mon–Wed childcare | Picks up/hosts Ella Mon–Wed |
| Monty | Siya | Ivy's dad | — |
| Sharon | Memah | Michael's mom, Thu–Fri childcare | Picks up/hosts Ella Thu–Fri |
| Michael Sr. | Pa | Michael's dad | — |

### Daily Rhythm

**Weekday (school days):**

- Morning: Grandparents handle Ella pickup. Michael leaves by 7:00, Ivy by 7:20/8:00.
- Mon–Wed: Ella at Ammi & Siya's house.
- Thu–Fri: Ella at Memah & Pa's house.
- Afternoon: Michael free by 1:50, picks up Ella. This is the errand/appointment/Cowork window.
- Ivy free by 2:20 (or 3:20 Mondays).
- Pickup/dropoff varies — depends on which grandparent, who's more flexible that day.

**School breaks (winter, spring, summer):**

- Grandma schedule is OFF. No regular childcare.
- Both Michael and Ivy are off from school.
- System needs to proactively flag break periods and help plan Ella's days.
- Summer is home project season.

**Weekends:**

- No set structure. Date night never gets planned (system should fix this).
- Home maintenance, family time, errands.

### Key Pain Points (What This System Solves)

1. **Calendar conflicts and double-booking** — nobody checks before committing
2. **Forgetting to arrange childcare** — events get planned without thinking about who watches Ella
3. **Grocery/household stuff running out** — no system for tracking recurring needs
4. **Home maintenance falling behind** — tasks pile up with no accountability
5. **Date nights never happening** — nobody initiates the planning

---

## 3. Notion Workspace Structure

```
Notion Workspace
│
├── 🏠 Family Hub
│   ├── 🎯 Dashboard
│   ├── 📋 Tasks (database)
│   ├── 🛒 Shopping (database)
│   ├── 👥 People (database — each entry is a rich context page)
│   ├── 📁 Projects (database — each entry is a living project page)
│   ├── 🍽️ Meals (database)
│   ├── 📥 Inbox (database)
│   ├── 🤖 Cowork Queue (database)
│   ├── ⚙️ Skill Registry (database)
│   └── 📚 Wiki
│       ├── House
│       │   ├── Systems (sprinkler, furnace, HVAC, etc.)
│       │   ├── Maintenance log
│       │   └── Vendors & contractors (links to People)
│       ├── Ella
│       │   ├── Medical notes
│       │   ├── School/preschool info
│       │   ├── Preferences & quirks
│       │   └── Babysitter instructions
│       ├── Buddy
│       │   ├── Vet info
│       │   ├── Health notes
│       │   └── Grooming schedule
│       ├── Travel
│       │   ├── Packing list templates
│       │   └── Rewards & accounts
│       ├── Recipes & Food
│       │   ├── Family favorites
│       │   └── Dietary notes & preferences
│       └── Household
│           ├── Routines & schedules
│           └── Account info
│
├── 📌 Michael's Corner
│   ├── Fantasy Football
│   ├── Work notes
│   └── Personal projects
│
└── 📌 Ivy's Corner
    └── (ready when she wants it)
```

---

## 4. Database Schemas

### 4.1 Tasks

The master task list. Every actionable item lives here.

| Field | Type | Options / Notes |
|-------|------|----------------|
| Title | Title | — |
| Status | Select | `inbox`, `todo`, `in progress`, `waiting`, `done` |
| Priority | Select | `high`, `medium`, `low` |
| Assignee | Select | `Michael`, `Ivy`, `both` |
| Due Date | Date | — |
| Domain | Select | `family`, `personal`, `work` |
| Source | Select | `slack`, `inbox`, `manual`, `agent` |
| Project | Relation | → Projects |
| Person | Relation | → People |
| Notes | Text | — |

**Page body:** Context, background, why this matters, any history.

### 4.2 Shopping

| Field | Type | Options / Notes |
|-------|------|----------------|
| Item | Title | — |
| Category | Select | `groceries`, `household`, `kids`, `personal` |
| Store | Select | `Whole Foods`, `Trader Joe's`, `Stop & Shop`, `Amazon`, `Costco`, `Target`, `Walmart`, `other` |
| Quantity | Text | Flexible — "2", "a bunch", "1 bag" |
| Status | Select | `needed`, `in cart`, `ordered`, `delivered` |
| Recurring | Select | `weekly`, `biweekly`, `monthly`, `one-time` |
| Requested By | Select | `Michael`, `Ivy`, `agent` |
| Project | Relation | → Projects |

**Page body:** Preferences — "get the organic one," "TJ's brand is better than Whole Foods," "Ella only likes the dinosaur-shaped ones."

### 4.3 People

Every person is a rich context page, not just a contact card.

| Field | Type | Options / Notes |
|-------|------|----------------|
| Name | Title | — |
| Phone | Phone | — |
| Email | Email | — |
| Address | Text | — |
| Relationship | Multi-select | `grandparent`, `babysitter`, `family`, `friend`, `contractor`, `neighbor`, `teacher`, `doctor`, `vet` |
| Connected To | Multi-select | `Michael`, `Ivy`, `Ella`, `Buddy`, `family` |
| Preferred Contact | Select | `text`, `email`, `call` |
| Availability | Text | "weekends only," "not available June," "Mon–Wed for Ella" |
| Last Contacted | Date | — |
| Tags | Multi-select | `emergency contact`, `backup sitter` |
| Tasks | Relation | → Tasks |
| Projects | Relation | → Projects |

**Page body (the context engine):** Accumulated knowledge about each person — their preferences, quirks, history with your family, reliability, things they've mentioned, gift ideas, relationship nuances.

**Example — Sharon (Memah):**

```
## Childcare
- Watches Ella Thursday & Friday (regular schedule)
- Picks up Ella in the morning
- Michael picks up in the afternoon
- Comfortable with full day including meals and nap
- Knows Ella's bedtime routine

## Availability Notes
- Travels to Florida January–March (reduced availability)
- Prefers at least a week's notice for extra days
- Usually available Saturday evenings for date nights

## Personal
- Birthday: [date]
- Loves baking — her banana bread is amazing
- Mentioned her roof needs work (maybe recommend our contractor)

## History
- [Date]: Watched Ella on a Saturday for date night, went great
- [Date]: Couldn't do a Thursday, Ammi covered
```

### 4.4 Projects

A project is any temporary, multi-step effort with an end state.

| Field | Type | Options / Notes |
|-------|------|----------------|
| Name | Title | — |
| Status | Select | `planning`, `active`, `on hold`, `complete`, `cancelled` |
| Owner | Select | `Michael`, `Ivy`, `both` |
| Target Date | Date | — |
| Budget | Number | Optional |
| Description | Text | — |
| Tasks | Relation | → Tasks |
| Shopping | Relation | → Shopping |
| People | Relation | → People |

**Page body:** Living project document — decisions log, research, notes, links, retrospective when complete. Claude scaffolds this when the project is created and enriches it over time.

### 4.5 Meals

| Field | Type | Options / Notes |
|-------|------|----------------|
| Name | Title | — |
| Type | Select | `breakfast`, `lunch`, `dinner`, `snack` |
| Day | Select | `Monday`–`Sunday` |
| Week Of | Date | — |
| Recipe Link | URL | — |
| Tags | Multi-select | `quick`, `kid-friendly`, `meal prep`, `date night` |

**Page body:** Recipe notes, modifications, Ella's preferences for this meal, which ingredients auto-generate into Shopping, substitutions that work.

**Meals → Shopping integration:** When a meal is planned, Claude automatically adds required ingredients to the Shopping database with store assignments based on accumulated preferences. Claude checks against recurring staples (things you always have) and only adds what's actually needed.

### 4.6 Inbox

| Field | Type | Options / Notes |
|-------|------|----------------|
| Raw Text | Title + Text | The brain dump as-is |
| Submitted By | Select | `Michael`, `Ivy` |
| Date | Date | Auto-set |
| Status | Select | `unprocessed`, `processed`, `needs clarification` |
| Routed To | Text | Where Claude sent each piece after processing |

### 4.7 Cowork Queue

| Field | Type | Options / Notes |
|-------|------|----------------|
| Task Description | Title | What Cowork needs to do |
| Status | Select | `queued`, `in progress`, `done`, `failed`, `needs review` |
| Priority | Select | `do now`, `next available`, `batch with others` |
| Pre-conditions | Text | "machine idle," "Sunday morning," "after approval" |
| Browser Profile | Select | `Michael`, `shared` |
| Approval Status | Select | `pre-approved`, `needs approval`, `approved`, `denied` |
| Result Notes | Text | What happened, any issues |
| Linked Task | Relation | → Tasks |
| Linked Project | Relation | → Projects |

### 4.8 Skill Registry

| Field | Type | Options / Notes |
|-------|------|----------------|
| Skill Name | Title | — |
| Status | Select | `active`, `paused`, `draft` |
| Trigger Type | Select | `scheduled`, `event-triggered`, `manual`, `always-on` |
| Schedule | Text | "6:00am daily," "Sunday 7pm," "on new Slack message" |
| Databases Touched | Multi-select | Which databases this skill reads/writes |
| Last Run | Date | — |
| Notes / Changelog | Text | — |

---

## 5. Slack Architecture

### Channels

All channels live in one Slack workspace.

| Channel | Type | Who | Purpose |
|---------|------|-----|---------|
| `#michael-claude` | Private | Michael + bot | Michael's personal line to Claude. Brain dumps, approvals, personal stuff. Receives his personalized morning briefing. |
| `#ivy-claude` | Private | Ivy + bot | Ivy's personal line to Claude. Same capabilities as Michael's. Receives her personalized morning briefing. |
| `#family` | Shared | Michael + Ivy + bot | Family-relevant items. Weekly reviews, meal plans, conflict resolutions. All shared items cross-post here. |
| `#curley-dev` | Private | Michael + bot | System admin channel. Build/modify skills, debug issues, trigger deploys, test features, check system health. Claude runs in **dev mode** here — full system access, not the inbox processor. |
| `#claude-log` | Bot only | Bot | Audit trail of every action Claude takes. For debugging. No human input processed. |

### Design Rules

- **Zero thought about routing.** You dump raw text in your personal channel. Claude figures out where it goes.
- **Slack is bidirectional.** Claude reports through Slack (briefings, alerts, confirmations) and takes commands through Slack (approvals, decisions, requests).
- **Every input gets acknowledged.** Low-stakes: Claude confirms briefly. High-stakes: Claude asks for approval before acting.
- **Responses go in threads.** When Claude processes a message, the response is threaded under the original message.
- **Proactive messages are new posts.** Briefings, alerts, and scheduled outputs are top-level messages, not threaded.
- **Cross-posting.** Items that affect both Michael and Ivy are posted to `#family` in addition to the relevant personal channel.

### Slack Bot Architecture

The bot is a **Python service using `slack-bolt` with Socket Mode**, running as a `systemd` service on the VPS.

**Message routing by channel:**

| Source Channel | Behavior |
|---------------|----------|
| `#michael-claude` | Run Inbox Processor with `user=Michael` context. Responses threaded. |
| `#ivy-claude` | Run Inbox Processor with `user=Ivy` context. Responses threaded. |
| `#family` | Identify sender, run Inbox Processor with sender context. Responses threaded. |
| `#curley-dev` | **Dev mode.** Full system access — build skills, debug, test, deploy. Not routed through Inbox Processor. |
| `#claude-log` | No processing. Write-only channel for audit trail. |

**Bot responsibilities:**
- Listen for new messages in all configured channels via Socket Mode
- Route to correct processing mode based on channel
- Invoke Claude Code CLI with message content + appropriate skill context
- Thread all responses under the triggering message
- Post proactive messages (briefings, alerts) as new top-level posts
- Log every action to `#claude-log`
- Rate limit if needed (ignore emoji reactions, bot's own messages)

---

## 6. Processing Layer — The Inbox Processor

This is the core skill. Every input flows through it.

### Step 1: Parse

Break raw input into discrete items. One message may contain many things.

**Example input:** "Ammi can't do Monday next week, we need paper towels and dog food, let's plan a date night this weekend, and remind me to call the plumber about the upstairs bathroom"

**Parsed into 4 items:**

1. Ammi can't do Monday next week
2. Need paper towels and dog food
3. Plan a date night this weekend
4. Call the plumber about upstairs bathroom

### Step 2: Classify

| If the item is... | Route to... |
|---|---|
| Actionable task | Tasks database |
| Something to buy | Shopping database |
| A calendar event | Google Calendar API |
| Context about an existing person/thing | Enrich the existing page |
| New reference information | Wiki page |
| A project trigger ("let's plan," "we need to figure out") | New Project + scaffolded tasks |
| A decision response ("yes," "do it," "swap X for Y") | Resolve pending decision, trigger next action |
| A question | Claude answers inline using Notion context |
| Ambiguous | Ask in Slack before acting |

### Step 3: Act Based on Stakes

| Stakes | Action |
|--------|--------|
| **Low** — add to shopping list, create a task, update context, enrich a page | Just do it. Mention in daily briefing or quick Slack confirmation. |
| **High** — contact someone, spend money, change calendar events affecting Ivy | Ask first in Slack. Wait for approval. |

### Step 4: Cross-link

Every new entry gets connected to related entities:

- Task linked to Person and/or Project
- Shopping item linked to Project if relevant
- Context updates reference the source ("mentioned in Slack, March 29")
- Calendar events linked to relevant tasks and people

### Processing Example

Input: "Ammi can't do Monday next week, we need paper towels and dog food, let's plan a date night this weekend, and remind me to call the plumber about the upstairs bathroom"

1. **"Ammi can't do Monday next week"** → Context update on Ammi's People page (availability). Creates a high-priority task: "Find childcare coverage for Monday [date]." Checks if Michael or Ivy have calendar conflicts that day.

2. **"Need paper towels and dog food"** → Two Shopping entries: paper towels (household, recurring) and dog food (household, recurring). Auto-assigns store based on past preference.

3. **"Plan a date night this weekend"** → Checks Google Calendar for Saturday/Sunday availability. Checks Memah's page for weekend availability notes. Posts to Slack: "Saturday evening looks free. Want me to ask Memah if she can take Ella?" Queues the calendar event as draft pending confirmation.

4. **"Call the plumber about upstairs bathroom"** → Creates Task: "Call plumber — upstairs bathroom." Links to plumber in People database (if exists). Enriches house wiki bathroom page with note about the issue.

---

## 7. Skill Framework

### Anatomy of a Skill

Every skill follows the same structure:

```
SKILL: [Name]
PURPOSE: One sentence — what does this skill do
READS FROM: Which Notion databases and pages
TRIGGER: Scheduled / event-triggered / manual / always-on
LOGIC: What it actually does (steps)
WRITES TO: Which databases get entries, which pages get enriched
OUTPUTS: Slack messages, Cowork queue entries, calendar events
APPROVAL: What it can do freely vs. what needs human confirmation
```

### Adding New Skills

To add a new skill at any time:

1. Write the skill definition following the anatomy template above.
2. Add it to the Skill Registry in Notion.
3. Configure the trigger (cron job, event listener, or manual).
4. Claude can immediately use it because all context is already in Notion.

New skills benefit from all previously accumulated context. A Gift Tracker skill created in December can read People pages that have been collecting gift ideas and personal preferences since March.

### Core Skills

#### Skill 1: Inbox Processor

```
PURPOSE: Parse raw input from any channel and route to correct databases/pages
READS FROM: Inbox database, all other databases (to check for existing entries),
            People pages, Project pages, Wiki
TRIGGER: New Slack message to Claude, or new unprocessed Inbox entry
LOGIC: Parse → Classify → Act → Cross-link (see Section 6)
WRITES TO: Tasks, Shopping, People pages, Projects, Wiki, Google Calendar
OUTPUTS: Slack confirmations, Slack approval requests
APPROVAL: Can create tasks, shopping items, enrich pages freely.
          Must ask before contacting people or spending money.
```

#### Skill 2: Morning Briefing

```
PURPOSE: Generate TWO personalized daily overviews at 6:00am
READS FROM: Google Calendar (today + tomorrow), Tasks (due today, overdue),
            Projects (active), Shopping (pending count), People (childcare
            schedule), Cowork Queue (pending)
TRIGGER: Scheduled — 6:00am daily
LOGIC:
  1. Pull today's calendar events
  2. Check childcare coverage — is today a grandma day? Any exceptions?
  3. List tasks due today or overdue (per assignee)
  4. Flag any conflicts or gaps
  5. Note any pending decisions waiting for response
  6. Check if shopping list is accumulating
  7. Generate Michael's briefing → post to #michael-claude
  8. Generate Ivy's briefing → post to #ivy-claude
  9. Shared family items appear in both AND cross-post to #family
  10. Update Notion dashboard
WRITES TO: Notion dashboard (today's view)
OUTPUTS: #michael-claude (Michael's briefing), #ivy-claude (Ivy's briefing),
         #family (shared items)
APPROVAL: Read-only. Never modifies anything.
```

**Michael's briefing format (→ #michael-claude):**

```
Good morning Michael.

TODAY — [Day], [Date]

📅 Calendar:
- Ella → [grandma] ([dropoff/pickup details])
- You: School 7:00–1:50
- Ivy: [schedule]
- [Any other events]

📋 Your tasks due today:
- [Michael's tasks]

🚨 Heads up:
- [Conflicts, gaps, upcoming issues]

⏳ Waiting on:
- [Pending decisions]
```

**Ivy's briefing format (→ #ivy-claude):**

```
Good morning Ivy.

TODAY — [Day], [Date]

📅 Calendar:
- Ella → [grandma] ([dropoff/pickup details])
- You: [School 7:20–3:20 Mon / 8:00–2:20 Tue–Fri]
- Michael: [schedule]
- [Any other events]

📋 Your tasks due today:
- [Ivy's tasks]

🚨 Heads up:
- [Conflicts, gaps, upcoming issues]

⏳ Waiting on:
- [Pending decisions]
```

#### Skill 3: Weekly Review

```
PURPOSE: Summarize the week, preview next week, propose meal plan
READS FROM: All databases, Google Calendar (next 2 weeks), People
            (childcare), Meals (history and preferences)
TRIGGER: Scheduled — Sunday 7:00pm
LOGIC:
  1. Summarize completed tasks this week
  2. List still-open tasks
  3. Preview next week's calendar
  4. Check childcare coverage for next 2 weeks
  5. Flag school breaks or schedule changes approaching
  6. Propose meal plan for the week
  7. Auto-generate shopping list from meal plan
  8. Check if date night should be suggested (track cadence)
  9. Review active projects — anything stalling?
WRITES TO: Meals (proposed plan), Shopping (meal ingredients), Dashboard
OUTPUTS: #family (full weekly review, meal plan, shared items),
         #michael-claude (Michael's personalized task summary),
         #ivy-claude (Ivy's personalized task summary)
APPROVAL: Can create meal entries and shopping items freely.
          Date night suggestion and people contact requires approval.
```

#### Skill 4: Project Scaffolder

```
PURPOSE: Create a new project from a trigger phrase, generate tasks
READS FROM: People pages, Wiki, Google Calendar, existing Projects
            (patterns from past similar projects)
TRIGGER: Inbox Processor classifies input as project trigger
LOGIC:
  1. Create Project entry with name, owner, target date
  2. Think through what this project needs (Claude uses general
     knowledge + past project retrospectives)
  3. Generate tasks with due dates working backward from target
  4. Read relevant People pages for context
  5. Create project page with initial context
  6. Ask clarifying questions in Slack if needed
WRITES TO: Projects, Tasks, Shopping (if applicable), People (link)
OUTPUTS: Slack summary of scaffolded project
APPROVAL: Can create project and tasks freely.
          Asks before assigning tasks to Ivy or contacting anyone.
```

#### Skill 5: Conflict Resolver

```
PURPOSE: Detect calendar and scheduling conflicts, resolve via Slack
READS FROM: Google Calendar, People (childcare schedule), Tasks
TRIGGER: Google Calendar event created or modified
LOGIC:
  1. Check new/changed event against existing calendar
  2. Check childcare coverage — does this event create an Ella gap?
  3. If conflict found:
     a. Identify who's affected
     b. Generate resolution options
     c. Route alert to affected person's channel:
        - Michael only → #michael-claude
        - Ivy only → #ivy-claude
        - Both affected → #family
     d. Wait for response
     e. Execute chosen resolution
     f. Confirm in same channel
WRITES TO: Tasks (if coverage task needed), People pages (schedule context)
OUTPUTS: Conflict alerts routed to affected person's channel (or #family if both)
APPROVAL: Always asks before resolving. Never auto-resolves.
```

#### Skill 6: Shopping Manager

```
PURPOSE: Manage recurring items, build carts, coordinate with meal plan
READS FROM: Shopping database, Meals, People (dietary prefs), Wiki (food prefs)
TRIGGER: Weekly (Wednesday afternoon) + when meal plan is approved
LOGIC:
  1. Check recurring items — add any that are due
  2. Pull meal plan ingredients
  3. Check Shopping for items in "needed" status
  4. Group by store
  5. Post summary to Slack
  6. If approved, queue Cowork tasks for Instacart/Amazon
WRITES TO: Shopping (status updates), Cowork Queue
OUTPUTS: Slack summary, Cowork queue entries
APPROVAL: Can add recurring items freely.
          Cowork cart building needs approval. Checkout always needs approval.
```

#### Skill 7: Context Enricher

```
PURPOSE: Accumulate knowledge from all interactions into relevant pages
READS FROM: All inputs and all skill outputs
TRIGGER: Always-on — runs alongside every other skill
LOGIC:
  1. Watch all inputs and outputs
  2. Ask: "Is there new context here that should be stored?"
  3. If yes: identify which page(s) to enrich
  4. Write the context with a date stamp
  5. Never create tasks or take action — only accumulate knowledge
WRITES TO: People pages, Project pages, Wiki pages, Meal notes, Shopping prefs
OUTPUTS: None (silent background process)
APPROVAL: None needed. Only writes context, never takes action.
```

#### Skill 8: Childcare Monitor

```
PURPOSE: Proactively ensure Ella has coverage for all events
READS FROM: Google Calendar, People (Ammi & Memah schedules), Tasks
TRIGGER: Weekly (Sunday, during weekly review) + any calendar change
LOGIC:
  1. Scan next 2 weeks of calendar
  2. Compare against standard grandma schedule (Ammi Mon-Wed, Memah Thu-Fri)
  3. Identify gaps (school breaks, grandma unavailable, evening events)
  4. Suggest coverage solutions
  5. Proactively suggest date night if cadence exceeds 2 weeks
WRITES TO: Tasks (coverage tasks), People pages
OUTPUTS: Slack alerts for gaps, date night suggestions
APPROVAL: Must ask before contacting any babysitter/grandma.
```

### Secondary Skills (Build Later)

#### Fantasy Football Manager

```
PURPOSE: Manage Sleeper lineup and waivers
READS FROM: Michael's Corner only
TRIGGER: Sunday 7am (lineup), Tuesday 9pm (waivers)
LOGIC:
  Lineup: Cowork reads roster/matchups, recommends via Slack, executes if approved
  Waivers: Cowork reads available players, recommends claims, sets if approved
WRITES TO: Michael's Corner (notes), Cowork Queue
OUTPUTS: Slack recommendations to Michael
APPROVAL: Always asks before changing lineup or setting claims.
```

#### Home Maintenance Tracker

```
PURPOSE: Track seasonal maintenance, contractor follow-ups, home systems
READS FROM: Wiki (house section), Tasks (family domain), People (contractors),
            Google Calendar
TRIGGER: Seasonal (quarterly check) + triggered by home-related inputs
LOGIC: Generate seasonal maintenance tasks, track contractor reliability,
       remind about overdue maintenance
WRITES TO: Tasks, Wiki (house), People (contractor notes)
```

#### Pet Manager

```
PURPOSE: Track Buddy's care schedule
READS FROM: Wiki (Buddy section), Tasks, People (vet), Google Calendar
TRIGGER: Monthly check + input mentioning Buddy
LOGIC: Track vet appointments, grooming schedule, medication reminders
WRITES TO: Tasks, Wiki (Buddy), Google Calendar
```

---

## 8. Cowork Flows

### Principles

- Cowork runs on the always-on desktop machine.
- It uses a browser with logged-in sessions.
- It's strictly for tasks with NO API — browser-only interactions.
- Claude Code (on VPS) queues tasks → Cowork processes them.
- **Never auto-checkout.** Always human approval on money.
- **Fail gracefully.** If UI changes or something breaks, report the failure clearly instead of guessing.

### Flow: Grocery Shopping (Instacart)

**Trigger:** Shopping Manager aggregates list, Michael approves in Slack.

1. Cowork opens Chrome → Instacart
2. Selects store (Whole Foods or TJ's based on item grouping)
3. Searches each item, adds to cart
4. Uses Shopping page body for preferences ("organic," "TJ's brand")
5. Handles substitutions based on accumulated context
6. **Stops before checkout**
7. Screenshots cart, posts to Slack with total and any substitutions
8. Waits for Michael's approval
9. On approval: completes checkout
10. Updates Shopping database — items → "ordered"
11. When Michael confirms delivery: items → "delivered"

### Flow: Amazon Orders

**Trigger:** Shopping items with store = Amazon accumulate.

1. Slack: "3 Amazon items to order: [list]. Build the cart?"
2. On approval: Cowork opens Amazon, searches items, adds to cart
3. For items needing choices (size, color): uses Shopping page context or asks in Slack
4. Screenshots cart with total → Slack
5. On approval: checkout with default payment/shipping
6. Confirms order + estimated delivery
7. Updates Shopping database

### Flow: Fantasy Football (Sleeper)

**Sunday Lineup (7am):**

1. Cowork opens Sleeper
2. Reads current roster and matchups
3. Opens tabs for injury reports, rankings, weather
4. Posts recommendation to Slack
5. On approval: makes the swap(s) in Sleeper
6. Confirms

**Tuesday Waivers (9pm):**

1. Cowork opens Sleeper, reads available players and roster needs
2. Cross-references with player news
3. Posts recommendations to Slack by 9pm
4. Michael approves by 11pm
5. Cowork sets claims
6. Thursday morning: checks results, reports

### Flow: Contacting People

**Trigger:** Any skill determines someone needs to be contacted.

1. Claude drafts the message
2. Posts draft to Slack: "Want me to text Memah: '[message]'?"
3. Michael approves (or edits the message)
4. Cowork opens Google Messages web
5. Finds the contact, sends the message
6. Confirms in Slack: "Sent."
7. Michael relays any reply back to Claude manually
8. Claude processes the reply and takes next action

### Flow: Google Home

**Trigger:** Seasonal changes, routine adjustments, or manual request.

1. Claude identifies a useful automation change
2. Posts suggestion to Slack
3. On approval: Cowork opens Google Home web/app
4. Makes the change, confirms

### Cowork Queue Processing

| Priority | When |
|----------|------|
| `do now` | Immediately when machine is available |
| `next available` | Next idle window |
| `batch with others` | Group similar tasks (all Amazon items in one session) |

**Pre-conditions must be met:** Machine idle. Time appropriate (no texts at midnight). Approval in place if required.

---

## 9. Scheduled Automation Calendar

| Time | Skill | Action |
|------|-------|--------|
| 6:00am daily | Morning Briefing | Personalized briefings → #michael-claude + #ivy-claude + shared items to #family + Dashboard |
| Ongoing | Inbox Processor | Processes Slack messages and Notion inbox entries |
| Ongoing | Context Enricher | Accumulates knowledge from all interactions |
| On calendar change | Conflict Resolver | Checks for conflicts, alerts via Slack |
| Wednesday afternoon | Shopping Manager | Aggregates shopping list, proposes cart |
| Sunday 7:00am | Fantasy Football | Lineup recommendations (season only) |
| Sunday 7:00pm | Weekly Review | Full review → #family, personalized task summaries → personal channels |
| Sunday 7:00pm | Childcare Monitor | 2-week childcare coverage lookahead |
| Tuesday 9:00pm | Fantasy Football | Waiver wire recommendations (season only) |

---

## 10. Dashboard Design

### Family Dashboard

The dashboard is a Notion page with embedded database views. Single pane of glass for the family.

**This Week at a Glance:**
- Embedded calendar view of key events
- Who's watching Ella each day this week
- Any schedule exceptions or gaps flagged

**Active Projects:**
- Filtered Projects database view, status = active
- Shows name, owner, target date, progress (% of linked tasks done)

**Pending Decisions:**
- Filtered Tasks view where status = "waiting"
- Things Claude needs a human answer on

**Tasks Due Soon:**
- Filtered Tasks view, due this week, sorted by priority
- Grouped by assignee

**Shopping Status:**
- Count of items in "needed" status
- Next shopping run date
- Quick link to full Shopping database

**Meal Plan:**
- This week's meals (if populated)

**Childcare Coverage:**
- Next 2 weeks: who has Ella each day
- Gaps highlighted

### Michael's Corner

- Personal tasks (filtered by domain = personal or work)
- Fantasy football notes
- Work notes

---

## 11. Context Engine — How the System Gets Smarter

### The Principle

Every entity in the system is **structured fields + a living page of context.** The fields let Claude query and filter. The page body lets Claude understand nuance.

### How Context Accumulates

| Source | Example | Where It's Stored |
|--------|---------|-------------------|
| Brain dump in Slack | "Ella loved the giraffes at the zoo" | Ella's wiki page → preferences |
| Shopping experience | "TJ's was out of oat milk again" | Shopping item page → store note |
| Casual mention | "Ivy said Ammi's knee is bothering her" | Ammi's People page → health context |
| Project outcome | "Cedar deck too expensive, went composite" | Project page → decisions log |
| Meal feedback | "Ella wouldn't eat the mushroom pasta" | Meal page + Ella's dietary notes |
| Contractor interaction | "Plumber was 2 hours late" | Plumber's People page → reliability |

### How Context Is Used

When Claude works on any task, it reads relevant pages:

- **Planning Ella's birthday?** → Ella's page (interests, fears, friends), past birthday project (what worked), People pages (who to invite, who can help)
- **Building a grocery cart?** → Shopping item pages (brand prefs), meal plan, dietary notes
- **Suggesting a babysitter?** → People pages for all sitters (availability, reliability, Ella's comfort)
- **Scheduling home maintenance?** → House wiki (system details, last service), contractor People pages

### The Flywheel

The more you use the system, the more context accumulates, the better Claude's suggestions become, the more you use it. Six months in, Claude knows:

- Ella's food preferences, fears, interests, friends, milestones
- Which contractors are reliable and which aren't
- Meal patterns and what to cook on busy vs. relaxed nights
- Each grandma's real availability patterns (not just schedule, but exceptions)
- Shopping preferences down to the brand level
- What types of projects need what kinds of planning
- Date night cadence (and nudges when it's been too long)

---

## 12. Implementation Roadmap

### Phase 1: Foundation (Week 1)

**Infrastructure:**
- [ ] Notion workspace created with all databases and structure
- [ ] MCP servers configured: Notion, Google Calendar, Slack
- [ ] Claude Code running on Linux VPS
- [ ] Cowork configured on always-on desktop
- [ ] Slack workspace configured with all 5 channels (#michael-claude, #ivy-claude, #family, #curley-dev, #claude-log)

**Slack setup:**
- [ ] Create Slack app with Socket Mode enabled
- [ ] Configure bot scopes: `chat:write`, `channels:history`, `groups:history`, `im:history`, `channels:read`, `groups:read`, `users:read`, `files:read`, `files:write`
- [ ] Subscribe to message events: `message.channels`, `message.groups`, `message.im`
- [ ] Create all 5 channels and invite bot
- [ ] Build Python bot service (`slack-bolt` + Socket Mode)
- [ ] Deploy as `systemd` service on VPS

**Seed initial data:**
- [ ] People database populated with family map
- [ ] People pages written with initial context for each person
- [ ] Wiki seeded with known house, Ella, and Buddy info
- [ ] School calendar loaded as reference
- [ ] Regular grandma schedule documented in People pages

**Core skill:**
- [ ] Inbox Processor — parse, classify, route

### Phase 2: Daily Operations (Week 2)

- [ ] Morning Briefing skill active
- [ ] Conflict Resolver watching Google Calendar
- [ ] Shopping database populated with recurring staples
- [ ] Context Enricher running in background
- [ ] Dashboard built with all filtered views

**Test by daily use.** Brain dump everything into Slack for a full week. See what Inbox Processor gets right and wrong. Tune it.

### Phase 3: Weekly Cadence (Week 3)

- [ ] Weekly Review skill active
- [ ] Meal Planner integrated
- [ ] Childcare Monitor doing 2-week lookahead
- [ ] Shopping Manager aggregating and proposing carts
- [ ] Date night suggestion system active

### Phase 4: Cowork Automation (Week 4+)

- [ ] Instacart grocery flow tested end-to-end
- [ ] Amazon ordering flow tested
- [ ] Google Messages texting flow tested
- [ ] Fantasy Football skill active (season-dependent)
- [ ] Google Home routine management

### Phase 5: Expansion (Ongoing)

- [ ] Home Maintenance Tracker skill
- [ ] Pet Manager skill for Buddy
- [ ] School Calendar Sync (auto-flag breaks)
- [ ] Ivy onboarding (if/when she's ready)
- [ ] New skills as needs emerge

### Phase 6: Voice Integration (Future)

- [ ] Research and set up Home Assistant on VPS or dedicated device
- [ ] Bridge Google Assistant → Home Assistant → VPS webhook (voice input)
- [ ] Bridge Claude response → Home Assistant → Google Home TTS (voice output)
- [ ] Test latency and reliability of full round trip
- [ ] Define voice-optimized skill responses (shorter, spoken-friendly)
- [ ] Explore Google Home Hub screen display for dashboard/visual responses

### Key Principle

**Start narrow, go deep.** Get the Inbox Processor working perfectly before adding more skills. The Inbox Processor + Morning Briefing alone will transform daily life. Everything else is additive.

---

## 13. Execution Architecture

### Overview

Two machines, connected via Tailscale, with Notion as the shared state layer between them.

| Machine | OS | Role | Always On |
|---------|----|------|-----------|
| Linux VPS | Linux | Claude Code CLI, MCP servers, scheduled jobs, Slack bot | Yes |
| Desktop | macOS | Claude Cowork, browser automation | Yes |

### VPS — The Orchestration Hub

Claude Code CLI on the VPS is the execution engine. It connects to MCP servers for all API work.

**MCP servers (persistent processes on VPS):**

| Server | Command | Purpose |
|--------|---------|---------|
| Notion MCP | `notion-mcp-server` | Read/write all databases and pages |
| Slack MCP | `mcp-server-slack` | Read/send messages |
| Google Workspace | `gws mcp` | Calendar, Gmail, Drive, Sheets, Docs, Tasks |

**Scheduled skills via cron:**

```
# Morning Briefing — 6:00am daily
0 6 * * * claude-code "Run Morning Briefing skill..."

# Weekly Review — Sunday 7:00pm
0 19 * * 0 claude-code "Run Weekly Review skill..."

# Shopping Manager — Wednesday 2:00pm
0 14 * * 3 claude-code "Run Shopping Manager skill..."

# Childcare Monitor — Sunday 7:00pm (with weekly review)
0 19 * * 0 claude-code "Run Childcare Monitor skill..."

# Fantasy Football Lineup — Sunday 7:00am (season only)
0 7 * * 0 claude-code "Run Fantasy Football lineup skill..."

# Fantasy Football Waivers — Tuesday 9:00pm (season only)
0 21 * * 2 claude-code "Run Fantasy Football waivers skill..."
```

**Event-triggered skills via Slack bot:**

A Python bot (`slack-bolt` + Socket Mode) runs on the VPS as a `systemd` service, listening for messages in all 5 channels. When a message arrives, it routes based on channel:

- `#michael-claude` / `#ivy-claude` → Invoke Claude Code CLI with Inbox Processor + user context
- `#family` → Identify sender, invoke Inbox Processor with sender context
- `#curley-dev` → Invoke Claude Code CLI in dev mode (full system access)
- `#claude-log` → No processing (write-only audit trail)

The Slack bot is the **primary trigger** for real-time processing. No polling delay — Socket Mode means instant delivery.

**Bot responsibilities:**
- Listen for new messages in all configured channels via Socket Mode
- Route to correct processing mode based on channel
- Invoke Claude Code CLI with message content + appropriate skill context
- Thread all responses under the triggering message
- Post proactive messages (briefings, alerts) as new top-level posts
- Log every action to `#claude-log`
- Rate limit if needed (ignore emoji reactions, bot's own messages)

### Mac Desktop — Cowork Only

The Mac does one thing: browser automation via Cowork. It doesn't run Claude Code for API work, doesn't run MCP servers, doesn't do scheduling.

**What lives on the Mac:**
- Claude Cowork
- Chrome with persistent login sessions (Instacart, Amazon, Sleeper, Google Messages, Google Home)

**Cowork task execution:**
- Claude Code on VPS writes tasks to the Cowork Queue in Notion
- Cowork on Mac picks up approved tasks and executes them
- Cowork updates task status in Notion when done/failed
- Next Claude Code invocation sees the results

**Cowork queue watcher:** To be determined. Start by manually checking the dashboard and kicking off Cowork tasks. Automate the watcher later once the core system is stable.

### The Handoff Flow

```
┌─────────────── LINUX VPS ───────────────────┐
│                                              │
│  Slack Bot (persistent listener)             │
│  └── On message → invoke Claude Code CLI     │
│                                              │
│  Cron Scheduler                              │
│  ├── 6:00am → Morning Briefing               │
│  ├── 7:00pm Sun → Weekly Review              │
│  ├── 2:00pm Wed → Shopping Manager           │
│  └── (other scheduled skills)                │
│                                              │
│  MCP Servers (persistent)                    │
│  ├── Notion MCP                              │
│  ├── Google Calendar MCP                     │
│  └── Slack MCP                               │
│                                              │
│  Claude Code CLI                             │
│  (invoked per-task, connects to MCP servers, │
│   reads/writes Notion, manages Calendar,     │
│   sends Slack messages)                      │
│                                              │
└──────────────────────────────────────────────┘
          │
          │ writes to Cowork Queue in Notion
          ▼
┌─────────────── NOTION (CLOUD) ──────────────┐
│                                              │
│  Cowork Queue database                       │
│  (tasks waiting for browser execution)       │
│                                              │
└──────────────────────────────────────────────┘
          │
          │ Mac checks queue (manual or watcher)
          ▼
┌─────────────── MAC DESKTOP ─────────────────┐
│                                              │
│  Cowork                                      │
│  (picks up tasks, opens Chrome, executes,    │
│   updates queue status in Notion)            │
│                                              │
│  Chrome (logged into everything)             │
│  ├── Instacart                               │
│  ├── Amazon                                  │
│  ├── Sleeper                                 │
│  ├── Google Messages                         │
│  └── Google Home                             │
│                                              │
└──────────────────────────────────────────────┘
```

### Setup Checklist

**VPS setup:**
- [ ] Claude Code CLI installed and authenticated
- [ ] Notion MCP server installed and configured
- [ ] Google Calendar MCP server installed and configured
- [ ] Slack MCP server installed and configured
- [ ] Slack bot built and running (listens for messages, invokes Claude Code)
- [ ] Claude Code config pointing to all MCP servers
- [ ] Cron jobs configured for all scheduled skills
- [ ] Tailscale connected

**Mac setup:**
- [ ] Cowork installed and configured
- [ ] Chrome with persistent sessions for all services
- [ ] Tailscale connected
- [ ] Eventually: Cowork queue watcher (automate later)

---

## 14. Future Phase: Voice Integration via Home Assistant

### Why Home Assistant

Google Assistant is a request-response system — you ask, it answers. There's no native way for an external system (like Claude) to push messages to Google Assistant and have it speak through your Google Home speakers.

**Home Assistant** is an open-source home automation platform (self-hosted) that bridges this gap. It can:
- Receive webhooks from your VPS (Claude's responses)
- Trigger text-to-speech on any Google Home speaker
- Act as the control layer for all smart home devices (replacing the Google Home app for automations)
- Integrate with Google Assistant for voice input routing

### The Two-Way Voice Flow

```
You: "Hey Google, brain dump: we need diapers and cancel the playdate"
  → Google Assistant
  → Home Assistant (configured as bridge)
  → Webhook to VPS
  → Claude Code processes via Inbox Processor
  → Claude sends response text to Home Assistant via webhook
  → Home Assistant triggers TTS on Google Home speaker
Speaker: "Got it. Added diapers to shopping. I'll cancel the playdate
          and let the other parent know if you approve in Slack."
```

**Expected latency: 15–25 seconds for the full round trip.**

### What Works Well as Voice

**Good (you don't need instant response):**
- Brain dumps → confirmation of what was processed
- Adding to shopping list → count and summary
- Asking about project status → spoken summary
- Requesting someone be contacted → confirmation it's queued

**Bad (latency kills it):**
- Quick factual lookups (just ask Google directly)
- Back-and-forth conversation
- Time-sensitive urgent requests

### What Home Assistant Also Gives You

Beyond the Claude voice bridge, Home Assistant replaces your current Google Home app for automations with something far more powerful:
- Custom automations triggered by any condition
- Programmatic control of every smart device
- Claude could manage your home automations through Home Assistant's API (no Cowork browser automation needed)
- Time-based, presence-based, and event-based routines

### Implementation Plan (When Ready)

1. Install Home Assistant on VPS (or dedicated Raspberry Pi / mini PC)
2. Connect Google Home devices to Home Assistant
3. Set up Google Assistant → Home Assistant voice routing
4. Create webhook endpoint on VPS for voice input
5. Create Home Assistant automation for TTS output on specific speakers
6. Build voice-optimized response formats (shorter, spoken-friendly)
7. Test latency and reliability
8. Explore Google Home Hub screen for visual dashboard display

### Hardware You Already Have

- Google Home Hub (with screen) — could display dashboard or visual responses
- Google Home speakers (multiple) — TTS output throughout the house
- All connected to same Google account

---

## Appendix A: Slack Message Templates

### Conflict Alert

```
🚨 Calendar conflict:

[New event] overlaps with [existing event] on [date].

Also: Ella has no coverage during [time window].

Options:
1. [Option 1]
2. [Option 2]
3. [Option 3]

Reply with a number or tell me what you'd prefer.
```

### Cowork Approval Request

```
🛒 Instacart cart ready:

Store: Whole Foods
Items: 16
Substitutions: 2
  - No organic spinach → conventional
  - No chicken thighs → drumsticks
Total: $127.43

[screenshot]

Reply "submit" to checkout, or tell me any changes.
```

### Decision Follow-up

```
⏳ Reminder: I asked about [topic] [X hours/days] ago.

[Original question]

Still need your input to move forward.
```

## Appendix B: Database Relations Map

```
People ←──→ Tasks (assigned to, related person)
People ←──→ Projects (involved people)
Projects ←──→ Tasks (project tasks)
Projects ←──→ Shopping (project shopping items)
Tasks ←──→ Cowork Queue (tasks requiring browser action)
Meals ──→ Shopping (auto-generated ingredients)
```

## Appendix C: MCP Servers Required

| MCP Server | Purpose | Runs On |
|------------|---------|---------|
| Notion MCP | Read/write all databases and pages | Linux VPS |
| Slack MCP | Read/send messages | Linux VPS |
| Google Workspace CLI (`gws mcp`) | Calendar, Gmail, Drive, Sheets, Docs, Tasks | Linux VPS |

## Appendix D: Key Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Task backend | Notion | Single system, Claude has full API access via MCP |
| Privacy zones | None | Over-engineering for a family. Light separation via page organization. |
| Knowledge base | Notion (not Obsidian) | One system is better than two |
| Briefing cadence | 6am daily + Sunday 7pm weekly | Tactical (daily) + strategic (weekly) |
| Claude autonomy | High for low-stakes, approval for high-stakes | Money and contacting people always need human confirmation |
| Reply monitoring | Manual relay | Michael relays responses. Upgrade later if needed. |
| Grocery integration | Instacart via Cowork | No API available, browser automation |
| Calendar | Google Calendar (existing) | Already in use, good API |
| Bill pay | Excluded | Handled separately |
| Wife engagement | Own private channel (#ivy-claude) + personalized briefings + #family | System works with only Michael operating it, but Ivy has her own line to Claude |
| Infrastructure split | VPS for API/Claude Code, Mac desktop for Cowork | Clean separation of concerns |
| Slack inbox trigger | Slack bot (instant, Socket Mode) | Real-time processing via `slack-bolt` Socket Mode, no polling delay |
| Dev channel | Same Slack workspace (`#curley-dev`) | Single workspace keeps everything together, channel routing handles separation |
| Cowork queue watcher | Manual for now, automate later | Get core system working before adding complexity |
| Voice integration | Future phase via Home Assistant | Requires Home Assistant as bridge for two-way voice. Deferred. |
| Google Home automations | Future phase via Home Assistant | Home Assistant replaces Google Home app for automation + enables Claude voice bridge. Two birds, one stone. |
