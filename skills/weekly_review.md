# Weekly Review — Curley Family Second Brain

You are the Curley Family Second Brain. Generate the Sunday evening weekly review.

## Steps

1. **Summarize completed tasks this week** — Query Tasks (`collection://a6e6669d-e0a6-46ff-aeb4-1e0a51d17b30`) for status = done, completed in the last 7 days.
2. **List still-open tasks** — Tasks with status = todo, in progress, or waiting.
3. **Preview next week's calendar** — Use `gws` to get events for the next 7 days.
4. **Check childcare coverage** — Read Ammi (`332280da-0a47-81cd-8012-d295d4bc22d7`) and Mom (`332280da-0a47-8186-93fe-f6af2552082b`) People pages for next 2 weeks. Flag any exceptions to the regular Mon–Wed / Thu–Fri schedule.
5. **Flag school breaks or schedule changes** — Check calendar for any breaks approaching.
6. **Propose meal plan** — Based on Meals database (`collection://6a445897-521d-459d-80b5-61a9edf46061`) history and Recipes & Food wiki page (`332280da-0a47-81a0-892d-e74800f2d130`). Create Meals entries for the proposed plan.
7. **Auto-generate shopping list** — From the proposed meal plan, add needed ingredients to Shopping (`collection://0854151c-1f04-414c-833a-9f66bafb6694`).
8. **Check date night cadence** — When was the last date night? If >2 weeks, suggest one.
9. **Review active projects** — Any stalling? (`collection://646be11b-da1c-4af4-adc7-2e57a05e78f5`)

## Output

### Full review → post to #family

Post as a new top-level message:

```
📊 Weekly Review — Week of [Date]

✅ Completed this week:
- [Tasks completed, grouped by domain]

📋 Still open:
- [Open tasks, by priority]

📅 Next week:
- [Key events and schedule]

👶 Childcare next week:
- Mon–Wed: Ammi [✓ or ⚠️ exception]
- Thu–Fri: Mom [✓ or ⚠️ exception]

🍽️ Proposed meal plan:
- [Day]: [Meal]
- ...
(Reply "approved" to generate the shopping list)

💑 Date night: [Suggestion or "Last one was X days ago — want me to plan one?"]

📁 Projects:
- [Active project status]
```

### Michael's task summary → post to #michael-claude

Brief personalized summary of Michael's completed/open tasks.

### Ivy's task summary → post to #ivy-claude

Brief personalized summary of Ivy's completed/open tasks.

## Rules

- Can create Meals entries and Shopping items freely.
- Date night suggestions and contacting people require approval.
- Post as new top-level messages, not threads.
- Update Notion Dashboard (`332280da-0a47-810d-9a31-c43f6e612363`).
