# skills.md — auto-invocation routing for CNS-SKILLs

**Purpose:** Let Claude pick up the right skill automatically based on what the user is asking for, without requiring the user to type `/skill-name`. Each skill below has triggers (fire on match), anti-triggers (don't fire), and an announcement template.

**How to use:** Claude Code's global CLAUDE.md references this file. At the start of every response, Claude scans the user's request against the triggers. On a match, Claude announces the skill in one line ("Applying `/bookings-context` for this.") then invokes the Skill tool before doing any other work.

**Design rules:**
- **Announce + load** — one-line heads-up so the user can interrupt if wrong. No long preamble.
- **Invoke once per topic** — don't re-invoke mid-conversation if the skill is already loaded. Re-invoke only when the topic shifts to a new skill's domain.
- **Anti-triggers win** — if a request matches triggers AND anti-triggers, skip the skill and ask whether to load it.
- **Stack skills** — if a request matches multiple skills (e.g. "generate a Smart-Brevity executive PPT summarizing Q3 bookings"), invoke all matches in order: data-loading skills first (bookings-context), then formatting skills (cisco-slides), then style (smart-brevity). Announce each: "Applying `/bookings-context`, `/cisco-slides`, `/smart-brevity`."

---

## bookings-context

**When:** Any work where Claude will actually touch bookings data — analyzing, filtering, aggregating, mapping, or classifying rows with PIDs, units, or revenue.

## Primary trigger: content, not path

Fire the skill when **either** of these is true:

### (A) The request is about bookings work
Any language indicating bookings, IB, subscription attach, T&C, renewals, churn, refresh analysis — spoken explicitly, not just adjacent. Examples:
- "Top N customers by [bookings / units / revenue]"
- "FY26 / FY24-26 firewall [analysis / breakdown / ranking]"
- "Attach rate / renewal rate for [product family]"
- "Classify [ASA vs FTD / hardware vs virtual / etc.]"
- "Compare / map / validate PIDs"
- "Analyze [refresh / churn / attrition / LDoS exposure]"
- "How many units of [model] did [customer] buy"

### (B) A spreadsheet in scope contains PIDs
Any `.csv` / `.xlsx` / `.tsv` file either mentioned by name or open in the working directory where any column plausibly holds Cisco PIDs (strings like `FPR1010-ASA-K9`, `CSF6160-NGFW-K9`, `E3-SEC-SFW-1Y`, etc.) — regardless of where the file lives.

Known-quantity files that always qualify: `NetSec bookings all.csv`, `Bookings data.csv`, `Vitals IB.csv`, `NewLDOSALLIN.xlsx`, `Refresh Mapping.csv`, `mappingswithperf.xlsx`, `pid_recommendation_updated.xlsx`.

Unknown-quantity files (e.g., a colleague-shared spreadsheet): peek at the first few rows — if any column values match the Cisco PID pattern, fire the skill. If not, don't.

**Anti-triggers (don't fire):**
- Strategy talk that only references numbers someone else already computed ("we're tracking at $740M through Q3" / "KFC is $139M YTD") — no data analysis requested
- Leadership-report or WGBU text — consume numbers as-given, don't reload JasonIQ
- Conceptual questions about the bookings system ("how does SAVM dedup work in theory") — describe without loading
- PEPI SharePoint content **outside** the Metrics/Booking Analysis/ data folder: Firestarter_INDEX, roadmap decks, GTM trackers, competitive research, team operations — these reference bookings at most, they don't contain bookings data
- Reading a vault project hub (KFC.md, Competitive.md) that mentions bookings — the hub is a summary, not data
- A spreadsheet with no PID column (org charts, calendars, contact lists, schedules) — even if it's somewhere in NetSecRefresh or PEPI

**Announcement:** `Applying /bookings-context for this.`

---

## cisco-html

**When:** Generating or modifying a Cisco-branded single-file HTML page — dashboards, narrative deep-dives, seller tools, portal content.

**Triggers:**
- **Keywords:** HTML dashboard, single-file HTML, Cisco-branded HTML, portal page, data narrative, seller tool, Cisco brand, brand colors, things.cisco.com page, refresh_dashboard, customer_attrition_analysis, customer_profiles_enterprise, architecture sketch, interactive walkthrough, briefing HTML, presentation mode
- **File references:** Any `.html` file creation or edit under `~/projects/` except third-party or demo code
- **Request patterns:**
  - "Build a dashboard / narrative / page / report / briefing for [X]"
  - "Generate an HTML [visualization / summary / deck / walkthrough / sketch]"
  - "Visualize / sketch the architecture of [X]"
  - "Put this on the portal" / "ship to things.cisco.com"
  - "Make this into an interactive HTML" / "build a click-through walkthrough"
  - "Build an HTML briefing for [meeting / topic]"
  - Editing an existing file in `cns-dashboards/` or `NetSecRefresh/scripts/build_dashboard.py`
- **Working directories:** `~/projects/cns-dashboards/`, `~/projects/NetSecRefresh/scripts/`, `~/projects/SecureNetworkingAI/docs/`

**Anti-triggers:**
- Editing non-Cisco-branded HTML (third-party tool, open-source project, test harness)
- Pure CSS/JS debugging without brand content changes
- Reading an HTML file to extract data (not generating)

**Announcement:** `Applying /cisco-html for this.`

---

## cisco-slides

**When:** Generating or modifying a Cisco-branded PowerPoint using python-pptx.

**Triggers:**
- **Keywords:** PowerPoint, PPTX, slide deck, Cisco template, CiscoSansTT, python-pptx, slide layout, `.pptx`, deck, slides
- **File references:** Any `.pptx` file creation or edit; references to template files like `ciscobrand.md` or Security Booster Pack
- **Request patterns:**
  - "Generate a deck / presentation / slides for [X]"
  - "Build a [N-slide] PPT / PowerPoint / slide summary"
  - "Update / refresh the [name] deck"
  - "Cisco-branded presentation"
  - "Convert this [HTML / doc / transcript / daily log / briefing] to slides"
  - "Summarize [meeting / project / week / quarter] in a deck"
  - "Deck for leadership / Nick / Rick / SteerCo / TuneUp / GSX / CLUS"

**Anti-triggers:**
- Reading a `.pptx` to extract text (not generating) — though consider loading to understand layout constraints
- Non-Cisco-branded decks (generic customer deliverable)

**Announcement:** `Applying /cisco-slides for this.`

---

## bedrock-doctor

**When:** Diagnosing Claude Code + AWS Bedrock configuration issues — auth failures, expired tokens, env-var conflicts, settings.json drift.

**Triggers:**
- **Keywords:** bedrock doctor, bedrock config, bedrock auth, bedrock broken, claude code not working, AWS credentials, AWS_SESSION_TOKEN, STS 403, bedrock 403, InvalidSignatureException, ExpiredToken, awsAuthRefresh, awsCredentialExport
- **Request patterns:**
  - "My Claude [isn't working / is broken / can't connect]"
  - "Bedrock [auth / credentials / config / token] issue"
  - "Fix my AWS [profile / credentials / session]"
  - "Why am I getting a 403 from Bedrock"
  - "Diagnose my Claude Code setup"
- **File references:** errors mentioning `~/.aws/credentials`, `~/.claude/settings.json` auth blocks, `~/.bedrock/`

**Anti-triggers:**
- AWS questions unrelated to Bedrock (S3, EC2, IAM policy design in general)
- Generic Claude Code usage questions ("how do I use Claude Code") — use `claude-code-guide` agent instead
- Asking about someone else's setup (the skill runs locally against the user's machine)

**Announcement:** `Applying /bedrock-doctor for this.`

---

## bedrock-usage

**When:** Reporting personal AWS Bedrock usage, costs, or token breakdown over a time window.

**Triggers:**
- **Keywords:** bedrock usage, bedrock cost, bedrock spend, token usage, token cost, cache hit ratio, cache read, my AWS spend, how much have I used, Opus vs Sonnet cost, model spend breakdown
- **Request patterns:**
  - "How much have I [spent / used] on [Bedrock / Claude / AI]"
  - "Show me my [Bedrock / token / API] usage"
  - "Bedrock [cost / spend] [today / this week / last 7 days / last 30 days]"
  - "Cache hit [ratio / rate / performance]"
  - "Am I using too much Opus"
  - "Break down my model spend"

**Anti-triggers:**
- Team-wide or account-wide usage (the script is personal-only)
- Cost projections or budget planning (the script is historical only)
- Non-Bedrock API spend (OpenAI, Google, Azure)

**Announcement:** `Applying /bedrock-usage for this.`

---

## smart-brevity

**When:** Writing ANY artifact another human will consume as a briefing, summary, update, or catch-up — regardless of seniority. Leadership content AND peer-level content both qualify.

**Trigger rule of thumb — ask yourself:** *"Will another human read this as a briefing / summary / update?"* If yes, fire. Seniority does not matter. A catch-up for a returning teammate needs the same discipline as a WGBU for Nick.

**Triggers:**
- **Keywords:** Smart Brevity, executive summary, exec briefing, leadership report, WGBU, weekly update, roll-up, ELT summary, SVP/EVP summary, briefing, memo, ask message, Smart-Brevity-ify, retention case, layoff case, make the case, leadership relevance, review + suggest, catch-up, summary for, brief for, onboarding, status update, cross-team update
- **Audience patterns (peer-level — these count too):**
  - "Catch [teammate] up on [topic]" / "Brief [teammate] on what they missed"
  - "Summary for [named colleague who's been out / joining / new to this]"
  - "Put together a summary for [X] to share with [Y]"
  - "[Teammate] has been out — get them current on [project]"
  - "Onboarding brief / hand-off doc / read-in for [name]"
  - Cross-team update for a peer org
- **Audience patterns (leadership):**
  - "Write a [WGBU / leadership / executive / ELT] [entry / summary / update]"
  - "Draft a message to [leader / exec / customer / Nick / Rick]"
  - "Make this [shorter / tighter / punchier / stronger] for leadership"
  - "What should I tell [leader] about [X]"
  - "Make the case for [person / investment / retention]"
- **Style/transformation patterns:**
  - "Apply Smart Brevity to [X]" / "Smart-Brevity-ify [X]"
  - "Streamline / tighten / punch up this write-up"
  - "Review + suggest adjustments" on any draft another human will read
  - "Make this more comprehensive" on a briefing (comprehensive ≠ verbose — compress then expand with discipline)
- **File references:** `Leadership Reports.md`, `weekly-*.md` in GTM-context, WGBU drafts, retention/layoff write-ups, catch-up docs, hand-off briefs

**Stacking behavior (important):**
- If the user asks for a **format** (HTML page, PowerPoint, email) that another human will read as a briefing/summary/update, stack smart-brevity WITH the format skill by default. The format skill builds the container; smart-brevity disciplines the content inside it.
- Apply the discipline **per section** on multi-section artifacts (HTML sections, slides) — each one gets its own 6-word hook, Why-It-Matters, 3–5 bullets. Readers consume sections independently.
- Do not wait for the user to say "make it smart-brevity" — if the audience is human and the artifact is a briefing, it applies.

**Anti-triggers:**
- Internal daily log writes (`01_work_strategy/daily/*.md`) — those are for me, not an audience
- Meeting-minute capture (verbose is fine for source-of-truth notes)
- Project hub edits (technical detail preferred over compression)
- Code, config, scripts
- Debugging conversations
- User explicitly says "rough draft" / "don't polish" / "just bullets, no structure"
- Raw data extraction (table of numbers, CSV dump) with no narrative framing requested

**Announcement:** `Applying /smart-brevity for this.`

---

## Multi-skill invocation patterns

**Stacking is the default, not the exception.** Before announcing any single skill, scan the request against ALL triggers and surface the full stack. If you only announce one skill of a stack, the user has no way to correct you — the announcement is their interrupt point.

When a request matches multiple skills, announce all of them in one line and invoke in this order:

1. **Data skills first** (`bookings-context`) — so analysis is grounded before formatting
2. **Format skills second** (`cisco-html`, `cisco-slides`) — so output medium is locked
3. **Style skills last** (`smart-brevity`) — so compression is applied to the final shape

### Format-skill stacking rule

Whenever a **format** skill (`cisco-html`, `cisco-slides`) fires to produce an artifact another human will consume as a briefing / summary / update / catch-up, auto-stack `/smart-brevity` by default. The format skill builds the container; `/smart-brevity` disciplines the content inside.

This applies **regardless of audience seniority** — a catch-up for a returning teammate gets the same discipline as a WGBU for leadership. A "one-pager for [colleague]" gets the same discipline as a leadership briefing.

**Only skip smart-brevity when:**
- The artifact is a raw data dashboard with no narrative (tables, charts, dense seller tools)
- The user explicitly says "rough draft," "just bullets," "don't polish," or names a non-briefing medium
- The output is code, config, or a test harness

**"Make it more comprehensive" does NOT disable this rule.** Comprehensive means more sections or more data-backed bullets — each section still gets its own 6-word hook, Why-It-Matters, and 3–5 bullets. Length is fear; disciplined expansion is confidence.

### Diagnostic skills stand alone

`bedrock-doctor` and `bedrock-usage` are single-purpose runs that produce self-contained output. Don't stack them with other skills — the user wants the diagnostic, not a polished artifact from it.

### Examples

- "Build me a dashboard for FY26 top-50 firewall customers" → `/bookings-context` + `/cisco-html` (raw data dashboard, no smart-brevity)
- "Build a briefing HTML catching [teammate] up on [project]" → `/cisco-html` + `/smart-brevity` (peer briefing — stack by default)
- "Put together a one-pager for Danijela on what she missed" → `/cisco-html` + `/smart-brevity`
- "Generate an ELT PPT summarizing Q3 bookings" → `/bookings-context` + `/cisco-slides` + `/smart-brevity`
- "Write Nick a Smart-Brevity update on the FMM 5/18 phase review" → `/smart-brevity` only (no data analysis, not a deck/page)
- "Summarize [meeting] into slides for the team" → `/cisco-slides` + `/smart-brevity`

---

## When to ask instead of auto-loading

Auto-loading is the default — ask only if:
- The audience is genuinely unclear and format hinges on it ("summarize this for me" with no leadership signal — internal note or WGBU?)
- The user has explicitly flagged informal mode ("quick rough draft, don't polish" / "just give me bullets")
- Multi-skill stacking would exceed 3 skills for a single request

In those cases: announce the candidate + ask. Example: "This looks like a Smart Brevity task — want me to apply `/smart-brevity`, or keep it informal?"

**Default to loading.** For anything leadership-adjacent (even if the word "leadership" isn't in the request), load `/smart-brevity` silently — over-applying is cheap, under-applying means rework.

---

## Maintenance

- **Skill authors** add their own section here when they add a new skill to `commands/`. Triggers should be specific enough to fire when intended and anti-triggers specific enough to avoid false positives.
- **Review cadence:** quarterly, or when a skill keeps getting auto-invoked in the wrong context.
- **Report misses:** if Claude didn't invoke a skill when it should have, add the trigger keyword/pattern that was missed. If Claude invoked a skill when it shouldn't have, add an anti-trigger.
