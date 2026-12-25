# Claude Auto Account Switcher — Build Prompt

Copy the prompt below into Claude Code or Claude when asking it to build this project.

---

## Project: Auto Account Switcher

Build a practical, GitHub-ready solution that helps me continue work when my current Claude account reaches its usage limit, by guiding or assisting me in moving to another Claude account that I personally own and have explicitly authorized.

### 1. First inspect feasibility

Before writing code:

1. Inspect the currently supported Claude Skills, Claude Code, browser, and authentication capabilities.
2. Determine whether a Claude Skill can detect account usage limits or change the active signed-in Claude account.
3. Do not assume a Gmail address is a Claude token. A Gmail address is only an account identifier; Claude accounts and their authentication sessions are separate.
4. Clearly separate features that can be implemented inside a Skill from features requiring a separate local application, browser extension, or supported API.
5. Never claim a feature works unless it is implemented and tested.

If automatic account switching is not supported through official interfaces, implement a safe assisted workflow instead: detect or let the user report the limit, save progress, show a clear instruction to switch accounts manually through Claude's supported sign-in flow, and resume after the user confirms the new account is ready.

### 2. Authorized account configuration

- Support a user-configured list of account labels and email addresses.
- Allow the user to set account priority (primary, secondary, etc.).
- Store only non-sensitive identifiers and preferences in configuration.
- Never ask for or store Gmail passwords, Claude passwords, browser cookies, session tokens, recovery codes, or authentication secrets.
- Use only official, supported authentication and integration methods.
- Require explicit user authorization before an account is added or used.

Provide a safe example configuration such as:

```json
{
  "accounts": [
    { "label": "Primary", "email": "first@example.com", "priority": 1 },
    { "label": "Backup", "email": "second@example.com", "priority": 2 }
  ]
}
```

The example addresses are placeholders, not real credentials.

### 3. Usage-limit handling

Handle only genuine service responses or a user-confirmed limit. Distinguish:
- usage cap reached;
- temporary rate limit;
- network or service error;
- authentication/session expired;
- account verification or security challenge.

Do not interpret every error as a usage limit. Do not repeatedly retry a blocked request. Respect provider cooldowns and usage policies.

### 4. Task checkpoint and recovery

Before stopping or asking the user to switch accounts, save a checkpoint containing:
- task description and user-approved instructions;
- current step and completed steps;
- pending steps;
- relevant file paths and output locations;
- concise context needed to resume;
- timestamp and reason for pausing.

Avoid storing unnecessary conversation history or sensitive information. Make checkpoints local by default, clearly document their location, and provide a way to inspect and delete them.

After the user has switched accounts using the official sign-in process and confirms readiness:
1. Load the latest checkpoint.
2. Present a short summary of progress.
3. Ask for confirmation before resuming any consequential action.
4. Continue from the last verified step, without repeating completed work.
5. Update the checkpoint as work progresses.

### 5. Account selection

- Suggest the next configured account according to user-defined priority.
- Do not automatically create accounts or sign up for services.
- Do not bypass usage caps, subscription limits, identity checks, CAPTCHAs, security controls, or provider restrictions.
- If all configured accounts are unavailable, preserve the checkpoint and explain that the user must wait or choose an allowed option.

### 6. User interface and notifications

Use clear status messages, for example:

- ACTIVE PROFILE: Primary (first@example.com)
- LIMIT REPORTED: Usage cap reached
- TASK PAUSED: Checkpoint saved
- NEXT PROFILE: Backup (second@example.com)
- ACTION REQUIRED: Switch accounts using the official Claude sign-in interface
- READY TO RESUME: Waiting for user confirmation

Never silently change account identity or conceal which account is active.

### 7. Repository deliverables

Create and maintain:
- `SKILL.md` — clear skill instructions and supported capabilities;
- `README.md` — project overview, limitations, setup, and usage;
- `config/accounts.example.json` — placeholder configuration only;
- source code for account-profile management, limit classification, checkpointing, and recovery where supported;
- automated tests for account selection, error classification, checkpoint saving, and recovery;
- `docs/SETUP.md` — installation and configuration instructions;
- `.gitignore` — exclude local configuration, checkpoints, credentials, and generated secrets.

Use a simple, maintainable architecture. Prefer Python for a local helper unless another technology is clearly more appropriate. Do not include real email addresses, passwords, API keys, cookies, or tokens in committed files.

### 8. Testing and quality

- Add unit tests and run them.
- Test missing configuration, malformed configuration, duplicate profiles, unavailable profiles, false-positive limit detection, interrupted tasks, and checkpoint recovery.
- Include clear error messages and safe failure behavior.
- Document the exact manual steps that remain necessary.
- Do not fabricate test results or claim browser automation works without verifying it.

### 9. Documentation and final report

Explain:
- what works automatically;
- what requires user confirmation or manual account switching;
- what Claude Skills cannot do;
- how to install and configure the project;
- how to protect local credentials and checkpoints;
- how to run tests.

### Final objective

Deliver the closest fully working, policy-compliant solution for preserving task progress and resuming work with another user-authorized Claude account. Reliability, transparency, user control, and compliance with Claude's supported authentication and usage rules are more important than pretending that a Skill can switch Gmail or Claude sessions by itself.
