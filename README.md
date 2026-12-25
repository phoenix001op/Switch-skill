# Switch-skill

Keeps your place in a task when Claude hits a usage limit, so you can carry on
after the reset or after signing in with another account yourself.

**It does not switch accounts.** A skill or hook has no supported way to do that.

| Automatic (with the optional hook) | You do it |
| --- | --- |
| Record the session, folder and limit message when a limit ends a turn | Sign out and in (`/logout`, `/login`) |
| Keep the steps the skill had already saved | Reopen with `claude --resume` |
| | Confirm before work continues |

## Two accounts
Install the skill on both. Claude Code on one computer shares the checkpoint
automatically. In the Claude app, connect the same Google Drive to both, or
copy the checkpoint text across.

## Limitations
- The hook is Claude Code only. Elsewhere, ask the skill to save as you go.
- Step-by-step progress exists only if Claude saved it during the task.
- Limit detection matches known message wording. New wording is treated as
  unknown; use `limit "..." --confirmed`.
- The active account is whatever you report; it is not verified.
- Tested with unit tests and simulated hook input, not against a real usage limit.

## Account rules
Anthropic's [Consumer Terms](https://www.anthropic.com/legal/consumer-terms) ban
sharing an account and bypassing protective measures. They may treat rotating
accounts to get past limits as the latter. Read them first. Waiting for the reset
or buying extra usage avoids that risk, and saving and resuming works for both.

## Use
See [docs/SETUP.md](docs/SETUP.md).

    python3 -m switcher save --task "Build X" --pending "tests"
    python3 -m switcher done "tests"
    python3 -m switcher resume
    python3 -m switcher limit "You've hit your session limit" --active Primary
