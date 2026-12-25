"""Command line interface."""
import argparse
import os

from . import accounts, checkpoint, hook
from .classify import USAGE_LIMIT, classify
from .storage import SwitchError


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="switcher", description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("init", help="create a placeholder account config")
    sub.add_parser("accounts", help="list accounts")
    save = sub.add_parser("save", help="save or update the checkpoint")
    for name in ("task", "current", "context", "reason", "active"):
        save.add_argument(f"--{name}")
    for flag, dest in (("instruction", "instructions"), ("completed", "completed"),
                       ("pending", "pending"), ("file", "files")):
        save.add_argument(f"--{flag}", action="append", dest=dest)
    done = sub.add_parser("done", help="mark a step completed")
    done.add_argument("step")
    limit = sub.add_parser("limit", help="classify an error and suggest the next account")
    limit.add_argument("message", help="the exact error text")
    limit.add_argument("--confirmed", action="store_true", help="you confirm it is a usage cap")
    limit.add_argument("--active", help="label of the account in use")
    limit.add_argument("--unavailable", action="append", default=[])
    sub.add_parser("resume", help="show the saved progress")
    ready = sub.add_parser("ready", help="confirm you switched accounts")
    ready.add_argument("label")
    sub.add_parser("delete", help="delete the checkpoint")
    sub.add_parser("hook", help="StopFailure hook entry point")
    return p


def pause(args) -> None:
    kind = USAGE_LIMIT if args.confirmed else classify(args.message)
    if kind != USAGE_LIMIT:
        print(f"NOT A CONFIRMED USAGE CAP: classified as {kind}. No account change suggested.")
        return
    saved = checkpoint.save(reason=args.message)
    active = args.active or saved.get("active")
    print("LIMIT REPORTED: Usage cap reached")
    print(f"TASK PAUSED: Checkpoint saved to {checkpoint.path()}")
    profiles = accounts.load()
    if active:
        current = accounts.find(profiles, active)
        print(f"ACTIVE PROFILE: {current['label']} ({current['email']})")
    target = accounts.next_account(profiles, active, args.unavailable)
    if target is None:
        print("NO PROFILE AVAILABLE: wait for the reset. Your checkpoint is kept.")
        return
    print(f"NEXT PROFILE: {target['label']} ({target['email']})")
    print("ACTION REQUIRED: Run /logout then /login yourself, using Claude's sign-in page")
    print(f"READY TO RESUME: Waiting for 'ready {target['label']}'")


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "hook":
            return hook.main()
        if args.command == "init":
            made = accounts.init()
            print(f"{'Created' if made else 'Already exists'}: {accounts.config_path()}")
        elif args.command == "accounts":
            for a in accounts.load():
                state = "authorized" if a.get("authorized") is True else "NOT authorized"
                print(f"{a['priority']}. {a['label']} ({a['email']}) - {state}")
        elif args.command == "save":
            fields = {k: v for k, v in vars(args).items() if k != "command"}
            fields["cwd"] = os.getcwd()
            checkpoint.save(**fields)
            print(f"Saved: {checkpoint.path()}")
        elif args.command == "done":
            checkpoint.done(args.step)
            print(f"Completed: {args.step}")
        elif args.command == "limit":
            pause(args)
        elif args.command == "resume":
            print(checkpoint.summary(checkpoint.load()))
            print("Confirm before any consequential action.")
        elif args.command == "ready":
            account = accounts.find(accounts.load(), args.label)
            if account.get("authorized") is not True:
                raise SwitchError(f"'{account['label']}' is not authorized in your config")
            checkpoint.resume_as(account["label"])
            print(f"ACTIVE PROFILE (as you reported): {account['label']} ({account['email']})")
            print(checkpoint.summary(checkpoint.load()))
        elif args.command == "delete":
            print("Deleted" if checkpoint.delete() else "Nothing to delete")
        return 0
    except (SwitchError, OSError) as exc:
        print(f"ERROR: {exc}")
        return 1
