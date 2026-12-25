---
name: switch-skill
description: Checkpoint a task so it survives a Claude usage limit, and resume it afterwards. Use when the user mentions hitting a usage limit, asks to save progress or a checkpoint, asks to resume, or starts a long multi-step task they want protected.
---

# Switch Skill

This skill cannot detect limits, sign in, sign out or change accounts. The user
does all sign-ins. Never ask for passwords, cookies, tokens or recovery codes,
and never help get around a limit, verification step or security check.

Run commands from the user's project folder, so the checkpoint records it:
`PYTHONPATH="<this skill's folder>" python3 -m switcher <command>`

## While working
1. At the start of a long task: `save --task "..." --pending "step 1" --pending "step 2"`.
2. Before a step: `save --current "step 1"`. After verifying it: `done "step 1"`.
3. Record needed paths with `--file` and short notes with `--context`. Each list
   flag replaces that list, so pass every item. No secrets or chat history.

## When the user reports a limit
Run `limit "<exact error text>" --active <label>`. Add `--confirmed` only if the
user says it is a usage cap. Relay the output. If it is not a usage cap, do not
suggest another account.

## When resuming
1. Run `resume` (or `ready <label>` if the user says they switched).
2. Summarize progress and check the files really match the checkpoint.
3. Ask before any consequential action, then continue from the last verified
   step without redoing completed work.
