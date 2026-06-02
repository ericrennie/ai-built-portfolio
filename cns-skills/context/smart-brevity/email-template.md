# Email/Memo Template

Use for internal communications, stakeholder updates, and action requests.

## Template

```
Subject: [Action verb + specific outcome] — [timeframe if relevant]

[HOOK: One sentence stating the key point or request]

**THE ASK:** [What you need from the reader, in one line]

**CONTEXT:** [1-2 sentences of essential background only]

**NEXT STEPS:**
- [Person]: [Action] by [date]
- [Person]: [Action] by [date]
```

## Example: Decision Request

```
Subject: Approve Q2 budget reallocation — decision needed by Friday

We need to shift $200K from paid acquisition to product development to hit the June launch deadline.

**THE ASK:** Approve the budget transfer by end of week.

**CONTEXT:** Engineering discovered a critical integration gap requiring 6 additional developer-weeks. Current paid acquisition is delivering diminishing returns (CAC up 34% QoQ).

**NEXT STEPS:**
- Sarah (you): Approve or flag concerns by Friday 5pm
- Finance (cc'd): Process transfer Monday if approved
- Product: Begin sprint planning Monday AM
```

## Example: Status Update

```
Subject: Project Atlas on track — 3 blockers need attention

Atlas hits 80% completion this week. Three issues could derail the April 15 deadline if unresolved.

**THE ASK:** Review blockers and assign owners in tomorrow's standup.

**CONTEXT:** Integration testing starts Monday. These blockers must clear before testing begins.

**BLOCKERS:**
- **API rate limits:** Vendor hasn't confirmed increased allocation (owner: TBD)
- **Security review:** Scheduled for next week, but we need it THIS week (owner: TBD)
- **Data migration scripts:** Need QA sign-off (owner: TBD)
```

## Example: FYI/Awareness

```
Subject: Competitor X acquired Y — implications for our roadmap

Competitor X announced acquisition of Y this morning for $2.3B. This changes our competitive landscape in enterprise.

**WHY IT MATTERS:** Y's customer data platform was our key differentiator. We now compete directly with a combined entity that has 3x our engineering resources.

**IMPLICATIONS:**
- **Short-term (Q2):** No immediate impact—integration takes 12-18 months typically
- **Medium-term (Q3-Q4):** Accelerate our data platform roadmap before they integrate
- **Watch for:** Customer messaging from X and any Y customer churn we could capture
```

## Subject Line Formulas

| Type | Formula | Example |
|------|---------|---------|
| Decision | [Verb] + [What] — [Deadline] | "Approve budget shift — Friday EOD" |
| Status | [Project] + [Status] — [Key metric] | "Atlas on track — 80% complete" |
| Alert | [Issue] — [Impact level] | "API outage — customer-facing" |
| FYI | [News] — [Relevance tag] | "Competitor acquisition — roadmap impact" |

## Anti-Patterns

❌ **Vague subject:**
"Quick question" / "Following up" / "Thoughts?"

✅ **Specific subject:**
"Approve vendor contract — saves $50K if signed by Friday"

❌ **Buried ask:**
Three paragraphs of context before revealing what you need

✅ **Leading ask:**
First sentence states the request; context follows

❌ **No clear owner:**
"Someone should look into this"

✅ **Named accountability:**
"Sarah: Review and approve by Friday"
