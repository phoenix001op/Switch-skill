# Switch-skill

A Claude skill that saves your task progress, so another chat or account can
continue where you stopped.

**[Download switch-skill.zip](https://github.com/phoenix001op/Switch-skill/raw/main/switch-skill.zip)**

## About
When a usage limit interrupts a long task, it is easy to lose track of what was
done. This skill writes a checkpoint after each finished step: the task, what is
done, what is pending and where the files are.

It does **not** switch accounts or get around limits. You sign in yourself.

## Install
1. Download the zip.
2. In Claude, turn on **Code execution and file creation**.
3. Go to **Customize > Skills** and upload the zip. Do this on each account.

## Use
- Start: "Use switch-skill and save progress after every step."
- Continue: "Use switch-skill, continue where I left off."

## How progress is shared
- **Claude Code on one computer:** through a local file.
- **Claude app:** through the same Google Drive connected to both accounts, if
  the connector can create files. Otherwise, copy the checkpoint text across.

## Note
Using more than one account to get past usage limits may break Anthropic's
[Consumer Terms](https://www.anthropic.com/legal/consumer-terms). Check them
first.
