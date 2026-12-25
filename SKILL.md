---
name: switch-skill
description: Save task progress so another chat or account can continue it. Use when the user mentions hitting a usage limit, asks to save progress or a checkpoint, asks to resume or continue where they left off, or starts a long multi-step task they want protected.
---

# Switch Skill

This skill cannot detect limits, sign in, sign out or change accounts. The user
does all sign-ins. Never ask for passwords, cookies, tokens or recovery codes,
and never help get around a limit, verification step or security check.

## Where the checkpoint lives
Pick the first that applies and tell the user which one you are using.

1. **Claude Code on the user's computer.** Run from the project folder:
   `PYTHONPATH="<this skill's folder>" python3 -m switcher <command>`.
   The file is in `~/.switch-skill/`, so any account on this computer sees it.
2. **Google Drive connector that can create files.** Save each checkpoint as a
   new file named `switch-checkpoint YYYY-MM-DD HH-MM`. To resume, search for
   `switch-checkpoint` and read the newest. Both accounts must connect the same
   Drive.
3. **Neither.** Reply with the checkpoint in a code block for the user to paste
   into the other account. Never claim the other account can see it on its own.

A sandbox or chat workspace is not shared between accounts, so never use it.

## Checkpoint format (options 2 and 3)
    SWITCH CHECKPOINT
    Saved: <date and time>
    Task: <goal and the user's instructions>
    Done: <verified steps>
    Current: <step in progress>
    Pending: <remaining steps>
    Files and links: <where the work is; say if a file must be re-attached>
    Context: <decisions needed to continue>

## While working
A usage limit stops you without warning, so save after every finished step, not
at the end. In Claude Code use `save --task "..." --pending "..."`,
`save --current "..."` and `done "..."`. Each list flag replaces that list.
Save no passwords, tokens or chat history.

## When the user reports a limit
If you can still reply, save the checkpoint. In Claude Code, run
`limit "<exact error text>" --active <label>` and relay the output.

## When resuming
1. Load the newest checkpoint (`resume`, or `ready <label>` in Claude Code). If
   there is none, say so and do not guess.
2. Summarize progress and check that the files match it.
3. Ask before any consequential action, then continue without redoing work.
