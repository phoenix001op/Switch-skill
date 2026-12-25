import contextlib
import io
import json
import os
import tempfile
import unittest
from unittest import mock

from switcher import accounts, checkpoint, classify, cli, hook
from switcher.storage import SwitchError


def account(label, priority, authorized=True):
    return {"label": label, "email": f"{label.lower()}@example.com",
            "priority": priority, "authorized": authorized}


LIMIT = "You've hit your session limit · resets 12am (Asia/Kolkata)"


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patch = mock.patch.dict(os.environ, {"SWITCH_SKILL_HOME": tmp.name})
        patch.start()
        self.addCleanup(patch.stop)

    def config(self, *items):
        accounts.config_path().write_text(json.dumps({"accounts": list(items)}))

    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli.main(list(argv))
        return code, out.getvalue()


class Accounts(Base):
    def test_missing_config(self):
        with self.assertRaisesRegex(SwitchError, "No config"):
            accounts.load()

    def test_malformed_config(self):
        accounts.config_path().write_text("{nope")
        with self.assertRaisesRegex(SwitchError, "Invalid JSON"):
            accounts.load()
        for bad in ([], {"accounts": []}, {"accounts": ["x"]},
                    {"accounts": [{"label": "A", "email": "bad", "priority": 1}]}):
            with self.assertRaises(SwitchError):
                accounts.validate(bad)

    def test_duplicates_and_secrets_rejected(self):
        with self.assertRaisesRegex(SwitchError, "Duplicate"):
            accounts.validate({"accounts": [account("A", 1), account("a", 2)]})
        with self.assertRaisesRegex(SwitchError, "Unsupported"):
            accounts.validate({"accounts": [dict(account("A", 1), password="x")]})

    def test_selection(self):
        items = accounts.validate({"accounts": [
            account("C", 3), account("B", 2, False), account("A", 1)]})
        self.assertEqual(accounts.next_account(items)["label"], "A")
        self.assertEqual(accounts.next_account(items, "a")["label"], "C")
        self.assertIsNone(accounts.next_account(items, "A", ["C"]))

    def test_init_is_unauthorized_and_keeps_existing(self):
        self.assertTrue(accounts.init())
        self.assertFalse(accounts.init())
        self.assertIsNone(accounts.next_account(accounts.load()))


class Classify(unittest.TestCase):
    def test_kinds(self):
        cases = {
            LIMIT: classify.USAGE_LIMIT,
            "You've hit your weekly limit": classify.USAGE_LIMIT,
            "API Error: Rate limit reached": classify.RATE_LIMIT,
            "Server is temporarily limiting requests": classify.RATE_LIMIT,
            "Connection reset": classify.NETWORK,
            "OAuth session expired, please run /login": classify.AUTH,
            "Verify you are human (CAPTCHA)": classify.CHALLENGE,
        }
        for text, kind in cases.items():
            self.assertEqual(classify.classify(text), kind, text)

    def test_false_positives(self):
        for text in ("", "File size limit exceeded", "Add a usage limit field",
                     "recursion limit reached"):
            self.assertNotEqual(classify.classify(text), classify.USAGE_LIMIT, text)


class Checkpoints(Base):
    def test_interrupted_task_recovers_without_repeating(self):
        checkpoint.save(task="Build", pending=["a", "b"], current="a")
        checkpoint.done("a")
        checkpoint.done("a")
        data = checkpoint.load()
        self.assertEqual((data["completed"], data["pending"]), (["a"], ["b"]))
        self.assertNotIn("current", data)

    def test_new_task_starts_fresh(self):
        checkpoint.save(task="One", completed=["x"])
        self.assertNotIn("completed", checkpoint.save(task="Two"))

    def test_missing_damaged_and_delete(self):
        with self.assertRaises(SwitchError):
            checkpoint.load()
        checkpoint.path().write_text("{half")
        with self.assertRaises(SwitchError):
            checkpoint.load()
        self.assertTrue(checkpoint.delete())
        self.assertFalse(checkpoint.delete())


class Hook(Base):
    event = {"hook_event_name": "StopFailure", "error": "rate_limit",
             "last_assistant_message": LIMIT, "session_id": "s1", "cwd": "/p"}

    def test_saves_and_keeps_existing_progress(self):
        checkpoint.save(task="Build", pending=["a"], cwd="/p")
        data = hook.handle(self.event)
        self.assertEqual((data["task"], data["pending"], data["session_id"]),
                         ("Build", ["a"], "s1"))

    def test_other_project_is_set_aside(self):
        checkpoint.save(task="Old", pending=["a"], cwd="/other")
        self.assertNotIn("pending", hook.handle(self.event))
        self.assertTrue(checkpoint.path().with_name("checkpoint.previous.json").exists())

    def test_ignores_throttle_and_other_errors(self):
        for change in ({"last_assistant_message": "API Error: Rate limit reached"},
                       {"error": "server_error"}):
            self.assertIsNone(hook.handle(dict(self.event, **change)))
        self.assertFalse(checkpoint.path().exists())


class Cli(Base):
    def test_full_flow(self):
        self.config(account("Primary", 1), account("Backup", 2))
        self.run_cli("save", "--task", "Build", "--pending", "tests")
        code, out = self.run_cli("limit", LIMIT, "--active", "Primary")
        self.assertEqual(code, 0)
        self.assertIn("NEXT PROFILE: Backup", out)
        code, out = self.run_cli("ready", "Backup")
        self.assertIn("tests", out)
        data = checkpoint.load()
        self.assertEqual(data["active"], "Backup")
        self.assertNotIn("reason", data)

    def test_non_limit_and_unavailable(self):
        self.config(account("Primary", 1))
        checkpoint.save(task="Build")
        self.assertNotIn("NEXT", self.run_cli("limit", "Connection reset")[1])
        out = self.run_cli("limit", "x", "--confirmed", "--active", "Primary")[1]
        self.assertIn("NO PROFILE AVAILABLE", out)

    def test_unauthorized_account_refused(self):
        self.config(account("Primary", 1, False))
        checkpoint.save(task="Build")
        code, out = self.run_cli("ready", "Primary")
        self.assertEqual(code, 1)
        self.assertIn("not authorized", out)


if __name__ == "__main__":
    unittest.main()
