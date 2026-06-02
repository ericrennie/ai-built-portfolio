#!/usr/bin/env bash
set -euo pipefail

# CNS-SKILLs installer (idempotent — safe to re-run)
# - Pulls latest CNS-SKILLs
# - Symlinks skill commands into ~/.claude/commands/ (upgrades stale `cp` copies)
# - Sets CNS_SKILLS_PATH in shell profile
# - If GTM-context is also cloned at ~/projects/GTM-context, refreshes its team-* symlinks too
#   (no-op if GTM-context isn't present — safe for broader teams without team-brain access)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COMMANDS_DIR="$SCRIPT_DIR/commands"
CLAUDE_COMMANDS_DIR="$HOME/.claude/commands"
GTM_CONTEXT_DIR="$HOME/projects/GTM-context"

echo "CNS-SKILLs installer"
echo "===================="
echo ""

# Pull latest before linking
if [ -d "$SCRIPT_DIR/.git" ]; then
    echo "Pulling latest CNS-SKILLs..."
    cd "$SCRIPT_DIR" && git pull --quiet || echo "  (pull failed — continuing with local version)"
    echo ""
fi

echo "Repo path: $SCRIPT_DIR"
echo "Target:    $CLAUDE_COMMANDS_DIR"
echo ""

mkdir -p "$CLAUDE_COMMANDS_DIR"

# Helper: symlink source → target, upgrade stale cp copies
link_skill() {
    local source="$1"
    local target="$2"
    local name="$(basename "$source")"

    if [ -L "$target" ]; then
        existing="$(readlink "$target")"
        if [ "$existing" = "$source" ]; then
            echo "  [skip] $name (already linked)"
            return 1
        else
            echo "  [update] $name (repointing symlink)"
            rm "$target"
        fi
    elif [ -f "$target" ]; then
        echo "  [upgrade] $name (was a regular file — replacing with symlink)"
        rm "$target"
    fi

    ln -s "$source" "$target"
    echo "  [link] $name"
    return 0
}

# --- CNS-SKILLs ---
echo "Shared skills (CNS-SKILLs):"
linked=0
skipped=0
for skill in "$COMMANDS_DIR"/*.md; do
    [ -f "$skill" ] || continue
    target="$CLAUDE_COMMANDS_DIR/$(basename "$skill")"
    if link_skill "$skill" "$target"; then
        linked=$((linked + 1))
    else
        skipped=$((skipped + 1))
    fi
done
echo "  Linked: $linked  Skipped: $skipped"
echo ""

# --- GTM-context (optional) ---
if [ -d "$GTM_CONTEXT_DIR/skills" ]; then
    echo "GTM-context detected — refreshing team-* skills:"
    cd "$GTM_CONTEXT_DIR" && git pull --quiet || echo "  (GTM-context pull failed — continuing)"

    gtm_linked=0
    gtm_skipped=0
    for skill in "$GTM_CONTEXT_DIR/skills"/*.md; do
        [ -f "$skill" ] || continue
        target="$CLAUDE_COMMANDS_DIR/$(basename "$skill")"
        if link_skill "$skill" "$target"; then
            gtm_linked=$((gtm_linked + 1))
        else
            gtm_skipped=$((gtm_skipped + 1))
        fi
    done
    echo "  Linked: $gtm_linked  Skipped: $gtm_skipped"
    echo ""
else
    echo "GTM-context not cloned at $GTM_CONTEXT_DIR — skipping team-* skills"
    echo "  (If you have team-brain access, clone: git clone git@github.com:cisco-sbg-emu/GTM-context.git $GTM_CONTEXT_DIR)"
    echo ""
fi

# --- Environment variable ---
SHELL_RC=""
if [ -f "$HOME/.zshrc" ]; then
    SHELL_RC="$HOME/.zshrc"
elif [ -f "$HOME/.bashrc" ]; then
    SHELL_RC="$HOME/.bashrc"
fi

ENV_LINE="export CNS_SKILLS_PATH=\"$SCRIPT_DIR\""

if [ -n "$SHELL_RC" ]; then
    if grep -qF "CNS_SKILLS_PATH" "$SHELL_RC" 2>/dev/null; then
        current="$(grep 'CNS_SKILLS_PATH' "$SHELL_RC" | head -1)"
        if [ "$current" != "$ENV_LINE" ]; then
            echo "CNS_SKILLS_PATH in $SHELL_RC points somewhere else — review manually:"
            echo "  Current: $current"
            echo "  Expected: $ENV_LINE"
        fi
    else
        echo "" >> "$SHELL_RC"
        echo "# CNS-SKILLs: Claude Code shared skills" >> "$SHELL_RC"
        echo "$ENV_LINE" >> "$SHELL_RC"
        echo "Added CNS_SKILLS_PATH to $SHELL_RC"
        echo "  Run: source $SHELL_RC  (or open a new terminal)"
    fi
else
    echo "Could not detect shell RC file. Add this to your shell profile manually:"
    echo "  $ENV_LINE"
fi

# --- Auto-invoke routing: add skills.md reference to ~/.claude/CLAUDE.md ---
CLAUDE_MD="$HOME/.claude/CLAUDE.md"
ROUTING_MARKER="CNS-SKILLs Auto-Invocation"

if grep -qF "$ROUTING_MARKER" "$CLAUDE_MD" 2>/dev/null; then
    echo ""
    echo "Auto-invoke routing already configured in $CLAUDE_MD"
else
    echo ""
    echo "Auto-invoke routing: to let Claude automatically pick up the right skill"
    echo "based on what you're asking for (instead of typing /skill-name every time),"
    echo "add the routing block to $CLAUDE_MD?"
    echo ""
    echo "  [y] yes, append to CLAUDE.md"
    echo "  [n] no, skip (skills still work via explicit slash command)"
    echo ""
    read -p "  Choice [y/N]: " answer </dev/tty || answer="n"

    if [ "$answer" = "y" ] || [ "$answer" = "Y" ]; then
        mkdir -p "$(dirname "$CLAUDE_MD")"
        [ -f "$CLAUDE_MD" ] || touch "$CLAUDE_MD"
        cat >> "$CLAUDE_MD" << EOF

## $ROUTING_MARKER

Routing manifest: \`~/projects/CNS-SKILLs/skills.md\`

Before responding to any user request, scan it against the triggers in \`skills.md\`. On a match:

1. **Scan for ALL matches before announcing** — don't stop at the first hit. Stacking is the default; single-skill is the exception.
2. **Announce the full stack in one line** — "Applying \`/<skill-a>\` + \`/<skill-b>\` for this." (one line, no preamble). The announcement is the user's interrupt point; if you only surface one skill of a stack, the user can't correct you.
3. **Invoke via the Skill tool** — before writing any other response content. Invoke in **data → format → style** order (e.g. \`/bookings-context\` → \`/cisco-html\` → \`/smart-brevity\`).
4. **Honor anti-triggers** — skip a skill if its anti-triggers also match.

**Format-skill stacking rule (important):** Whenever you invoke a **format** skill (\`cisco-html\`, \`cisco-slides\`) to produce an artifact another human will consume as a briefing, summary, update, or catch-up, also stack \`/smart-brevity\` by default. The format skill builds the container; \`/smart-brevity\` disciplines the content inside. This applies regardless of audience seniority — a catch-up for a peer gets the same discipline as a WGBU for leadership. The only exceptions are raw data dashboards (no narrative content) and explicit user instruction to skip polish.

**"Make it more comprehensive" does NOT mean "make it verbose."** If the user asks for more depth on a briefing, that means more sections or more data-backed bullets — each section still gets Smart Brevity discipline. Length is fear; disciplined expansion is confidence.

Do NOT silently load. Do NOT skip the announcement. The announcement is the user's chance to say "skip it" if the intent is misread.

Re-invoke only when the topic shifts into a new skill's domain — not on every message within the same topic.

When the user types the slash command explicitly (\`/cisco-html\`), follow the explicit command — but still auto-stack companion skills (e.g. \`/smart-brevity\`) unless the user says otherwise. Explicit invocation tells you the format; it doesn't disable the stacking rule.
EOF
        echo "  Added auto-invoke routing block to $CLAUDE_MD"
        echo "  Restart Claude Code for it to take effect."
    else
        echo "  Skipped. To enable later: see skills.md in this repo for the block to add."
    fi
fi

echo ""
echo "Done. Available skills:"
for skill in "$COMMANDS_DIR"/*.md; do
    [ -f "$skill" ] || continue
    echo "  /$(basename "$skill" .md)"
done
if [ -d "$GTM_CONTEXT_DIR/skills" ]; then
    for skill in "$GTM_CONTEXT_DIR/skills"/*.md; do
        [ -f "$skill" ] || continue
        echo "  /$(basename "$skill" .md)"
    done
fi
echo ""
echo "To refresh later, re-run this installer: cd ~/projects/CNS-SKILLs && ./install.sh"
echo "Restart Claude Code to pick up any new/updated skill descriptions."
