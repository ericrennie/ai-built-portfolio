# CNS-SKILLs

Shared [Claude Code](https://claude.ai/claude-code) skills for the CNS team. Each skill is a slash command that loads domain-specific context into Claude Code so the AI produces accurate, on-brand output without you pasting reference docs every time.

## Available Skills

| Skill | Command | What It Does |
|---|---|---|
| Bookings Context | `/bookings-context` | Loads the firewall bookings data dictionary (JasonIQ) — product families, PID rules, subscription structure, T&C reporting, common pitfalls. Use before any bookings/IB/renewal analysis. |
| Cisco HTML | `/cisco-html` | Loads Cisco brand HTML generation guide — colors, typography, component catalog, page archetypes (dashboards, narratives, seller tools), presentation mode spec. Use before generating single-file HTML pages. |
| Cisco Slides | `/cisco-slides` | Loads Cisco brand and presentation guidelines — colors, fonts, layouts, python-pptx patterns. Use before generating or modifying PowerPoint decks. |
| Smart Brevity | `/smart-brevity` | Transforms verbose content into high-impact executive briefings. Includes templates for briefings, emails, and status updates. Use when writing anything leadership will read. |
| Bedrock Doctor | `/bedrock-doctor` | Runs `~/.bedrock/bedrock_doctor.py` to diagnose Claude Code + AWS Bedrock config issues (env vars, credentials, STS/Bedrock 403s). Pass `--fix` to auto-fix safe issues. Requires the Bedrock toolkit installed at `~/.bedrock/`. |
| Bedrock Usage | `/bedrock-usage` | Runs `~/.bedrock/bedrock_usage_check.py` to show personal AWS Bedrock usage, cost, and token breakdown. Defaults to last 24h; pass `-d 7` or `-d 30` for longer windows. Requires the Bedrock toolkit installed at `~/.bedrock/`. |

See `skills.md` for auto-invocation routing — which skill gets picked up by Claude automatically based on what you're asking for.

## Setup (One-Time)

### Prerequisites

- [Claude Code](https://claude.ai/claude-code) installed (CLI, desktop app, or IDE extension)
- Git access to this repo

### Install

```bash
# 1. Clone the repo
git clone https://github.com/cisco-sbg-emu/CNS-SKILLs.git ~/projects/CNS-SKILLs

# 2. Run the installer
cd ~/projects/CNS-SKILLs
./install.sh
```

The installer:
- **Pulls the latest** CNS-SKILLs (safe to re-run anytime)
- Symlinks each skill into `~/.claude/commands/` (making them available as slash commands)
- **Upgrades any stale file copies** to symlinks so `git pull` propagates future updates
- Sets `CNS_SKILLS_PATH` in your shell profile so skills can locate their context files
- **Prompts you to add the auto-invoke routing block** to `~/.claude/CLAUDE.md` — this is what makes Claude pick up the right skill based on what you're asking (without typing the slash command). Optional; skills work either way.
- **If you also have `~/projects/GTM-context` cloned** (PEPI team brain), it refreshes those `team-*` skills too. No-op if GTM-context isn't present.

**After install**, open a new terminal (or `source ~/.zshrc`), then restart Claude Code so new skill descriptions load.

### Update

```bash
cd ~/projects/CNS-SKILLs && ./install.sh
```

Idempotent — safe to re-run whenever you hear "skills got updated." It pulls, re-symlinks any new skills, and repairs stale copies.

## Usage

In any Claude Code session, type the slash command before your request:

```
/bookings-context
> Analyze FY25 Q3 FPR3100 series bookings by geo and compare to FY24 Q3
```

```
/cisco-slides
> Build a 5-slide deck summarizing our FY26 Q2 firewall bookings performance
```

The skill loads the full reference context, then Claude applies those rules to your task. You don't need to explain PID naming conventions, encoding quirks, or brand colors — the skill handles it.

### Tips

- **Use skills at the start of a session** or when switching topics. The context stays loaded for the rest of the conversation.
- **Combine skills** if needed: run `/bookings-context` first, do your analysis, then `/cisco-slides` to build the deck.
- **Skills read context files from this repo** via `$CNS_SKILLS_PATH`. If you move the repo, re-run `./install.sh`.

## Contributing

We want everyone's tribal knowledge captured here, not locked in one person's head.

### Adding a New Skill

1. **Branch from main:**
   ```bash
   git checkout -b add-skill-my-topic
   ```

2. **Create the context file** in `context/`:
   ```
   context/my-topic.md
   ```
   This is the reference document — the domain knowledge. Write it for an AI reader: be explicit about rules, exceptions, and common mistakes. Use tables for lookup data, include "why" explanations, and call out pitfalls.

3. **Create the skill command** in `commands/`:
   ```
   commands/my-topic.md
   ```
   Skill files use this format:
   ```markdown
   ---
   description: One-line description shown in Claude Code's skill list
   ---

   You are about to assist with [domain]. Read the full guide before proceeding:

   $CNS_SKILLS_PATH/context/my-topic.md

   After reading, apply all rules to the user's request. Key reminders:
   - [Most important rule]
   - [Second most important rule]
   - [Common mistake to avoid]
   ```

4. **Test it locally:**
   ```bash
   ./install.sh          # links the new skill
   # Open Claude Code, type /my-topic, verify it loads correctly
   ```

5. **Open a PR** with a clear description of what domain knowledge the skill captures and who the subject matter expert is.

### Improving an Existing Skill

1. Branch from main
2. Edit the context file (`context/*.md`) and/or the skill command (`commands/*.md`)
3. Test locally — run the skill and verify the AI applies the updated rules correctly
4. Open a PR describing what changed and why (e.g., "Added CSF2300 planned platform to JasonIQ — Holborn program announced at partner summit")

### Guidelines for Context Files

- **Be explicit.** AI doesn't infer unstated rules. If there's an exception, document it.
- **Include the "why."** Rules without reasons get misapplied in edge cases.
- **Use tables for structured data** (platform mappings, PID patterns, encoding specs).
- **Document pitfalls.** A "Common Pitfalls" section prevents repeated mistakes across the team.
- **Keep it current.** If a product family changes or a new data source appears, update the context file and open a PR.
- **One context file per domain.** Don't split bookings rules across three files — consolidate.

### What Makes a Good Skill Candidate

A skill is worth creating when:
- You find yourself re-explaining the same domain rules to AI across multiple sessions
- The knowledge is tribal (not in official docs) and easy to get wrong
- Multiple people on the team work with the same data or tools
- The rules have exceptions and pitfalls that trip up AI consistently

Examples of potential future skills:
- ISE bookings analysis rules
- Customer health scoring methodology
- Salesforce data extraction patterns

## Repo Structure

```
CNS-SKILLs/
├── commands/              # Skill prompt files (symlinked to ~/.claude/commands/)
│   ├── bookings-context.md
│   ├── cisco-html.md
│   ├── cisco-slides.md
│   └── smart-brevity.md
├── context/               # Reference documents loaded by skills
│   ├── JasonIQ.md         # Firewall bookings data dictionary
│   ├── ciscobrand.md      # Cisco brand & presentation guidelines
│   ├── ciscohtml.md       # Cisco brand HTML generation guide
│   └── smart-brevity/     # Smart Brevity methodology & templates
├── install.sh             # One-time setup script
└── README.md              # This file
```

## Troubleshooting

| Problem | Fix |
|---|---|
| Skill not showing in Claude Code | Re-run `./install.sh` and restart Claude Code |
| "file not found" when skill runs | Check `echo $CNS_SKILLS_PATH` — should point to this repo. Re-run installer if blank. |
| Context file seems outdated | `git pull` to get latest |
| Skill exists but loads wrong content | Check symlink: `ls -la ~/.claude/commands/bookings-context.md` — should point into this repo |
| Permission denied on install.sh | `chmod +x install.sh` |
