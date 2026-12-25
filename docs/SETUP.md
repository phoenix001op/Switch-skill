# Setup

Needs Python 3.9+ and Claude Code. No other packages.

## 1. Install the skill
    git clone https://github.com/phoenix001op/Switch-skill ~/.claude/skills/switch-skill

## 2. Configure accounts
    cd ~/.claude/skills/switch-skill
    python3 -m switcher init

Edit `~/.switch-skill/accounts.json` (see `config/accounts.example.json`). Set
`"authorized": true` only for accounts that are yours and that you may use.

## 3. Optional: save automatically when a limit hits
Add to `~/.claude/settings.json` (merge with any hooks you already have):

```json
{
  "hooks": {
    "StopFailure": [
      {
        "matcher": "rate_limit",
        "hooks": [
          {
            "type": "command",
            "command": "cd \"$HOME/.claude/skills/switch-skill\" && python3 -m switcher hook"
          }
        ]
      }
    ]
  }
}
```

On Windows use `python` and `%USERPROFILE%` if your hook shell is not Bash.

## 4. After a limit
1. `python3 -m switcher resume` shows what was saved.
2. Wait for the reset, or in Claude Code run `/logout` then `/login` yourself.
3. `claude --resume` in the project folder to reopen the session.
4. `python3 -m switcher ready <label>` records which account you are using.

## Your data
Everything is in `~/.switch-skill/` (change it with `SWITCH_SKILL_HOME`):
`accounts.json`, `checkpoint.json`, and `checkpoint.previous.json` when a limit
hits in a different project. The files are plain text, so don't write secrets in
them. `python3 -m switcher delete` removes the current checkpoint; delete the
folder to remove everything.

## Tests
    python3 -m unittest discover -s tests -v
