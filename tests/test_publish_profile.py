"""Real Git regression tests, using only disposable local repositories."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/publish_profile.py"
SPEC = importlib.util.spec_from_file_location("publish_profile", SCRIPT)
publisher = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(publisher)


def git(directory, *args):
    return subprocess.check_output(["git", "-C", str(directory), *args], text=True).strip()


class PublishProfileTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="profile-publish-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.remote = self.root / "remote.git"
        subprocess.run(["git", "init", "--bare", "--initial-branch=main", str(self.remote)], check=True, stdout=subprocess.DEVNULL)
        self.checkout = self.root / "checkout"
        subprocess.run(["git", "clone", str(self.remote), str(self.checkout)], check=True, stdout=subprocess.DEVNULL)
        self.configure(self.checkout)
        (self.checkout / "scripts").mkdir()
        (self.checkout / "data").mkdir()
        (self.checkout / "cards").mkdir()
        (self.checkout / "README.md").write_text("Original profile\n")
        (self.checkout / "value.txt").write_text("1")
        (self.checkout / "data/contributions.json").write_text('{"value": 0}')
        (self.checkout / "cards/activity.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"><title>0</title></svg>')
        (self.checkout / "scripts/fetch_contributions.py").write_text(
            "from pathlib import Path\nimport json\n"
            "Path('data/contributions.json').write_text(json.dumps({'value': int(Path('value.txt').read_text())}))\n"
        )
        (self.checkout / "scripts/render_all.py").write_text(
            "from pathlib import Path\nimport json, os, subprocess\n"
            "value = json.loads(Path('data/contributions.json').read_text())['value']\n"
            "Path('cards/activity.svg').write_text('<svg xmlns=\"http://www.w3.org/2000/svg\"><title>' + str(value) + '</title></svg>')\n"
            "if os.environ.get('PROFILE_TEST_RACE_CLONE'):\n"
            "    other = Path(os.environ['PROFILE_TEST_RACE_CLONE'])\n"
            "    marker = other.parent / 'race-injected'\n"
            "    if not marker.exists():\n"
            "        marker.write_text('once')\n"
            "        (other / 'README.md').write_text('Concurrent profile edit\\n')\n"
            "        (other / 'value.txt').write_text('2')\n"
            "        subprocess.run(['git', '-C', str(other), 'add', 'README.md', 'value.txt'], check=True)\n"
            "        subprocess.run(['git', '-C', str(other), 'commit', '-m', 'Concurrent edit'], check=True)\n"
            "        subprocess.run(['git', '-C', str(other), 'push', 'origin', 'main'], check=True)\n"
        )
        git(self.checkout, "add", ".")
        git(self.checkout, "commit", "-m", "Fixture")
        git(self.checkout, "push", "origin", "main")
        self.original = git(self.checkout, "rev-parse", "HEAD")

    def configure(self, checkout):
        git(checkout, "config", "user.name", "Profile Test")
        git(checkout, "config", "user.email", "profile@example.invalid")
        git(checkout, "config", "commit.gpgsign", "false")

    def publish(self):
        with patch.object(publisher.time, "sleep"):
            return publisher.publish_profile(self.checkout)

    def assert_temporary_worktrees_removed(self):
        listing = git(self.checkout, "worktree", "list", "--porcelain")
        self.assertEqual(listing.count("worktree "), 1)

    def test_publishes_generated_assets_and_preserves_callers_dirty_checkout(self):
        (self.checkout / "README.md").write_text("Uncommitted local work\n")
        (self.checkout / "local-note.txt").write_text("Keep me")
        commit = self.publish()
        self.assertEqual(git(self.remote, "rev-parse", "main"), commit)
        self.assertEqual(git(self.remote, "show", "main:README.md"), "Original profile")
        self.assertEqual(json.loads(git(self.remote, "show", "main:data/contributions.json")), {"value": 1})
        self.assertEqual(git(self.checkout, "rev-parse", "HEAD"), self.original)
        self.assertEqual((self.checkout / "README.md").read_text(), "Uncommitted local work\n")
        self.assertEqual((self.checkout / "local-note.txt").read_text(), "Keep me")
        self.assert_temporary_worktrees_removed()

    def test_unchanged_generated_assets_create_no_commit(self):
        (self.checkout / "value.txt").write_text("0")
        git(self.checkout, "add", "value.txt")
        git(self.checkout, "commit", "-m", "Match generated data")
        git(self.checkout, "push", "origin", "main")
        before = git(self.remote, "rev-parse", "main")
        self.assertIsNone(self.publish())
        self.assertEqual(git(self.remote, "rev-parse", "main"), before)
        self.assert_temporary_worktrees_removed()

    def test_concurrent_push_is_retained_and_cards_are_regenerated_from_latest_source(self):
        other = self.root / "concurrent"
        subprocess.run(["git", "clone", str(self.remote), str(other)], check=True, stdout=subprocess.DEVNULL)
        self.configure(other)
        with patch.dict(os.environ, {"PROFILE_TEST_RACE_CLONE": str(other)}):
            commit = self.publish()
        self.assertEqual(git(self.remote, "rev-parse", "main"), commit)
        self.assertEqual(git(self.remote, "show", "main:README.md"), "Concurrent profile edit")
        self.assertEqual(json.loads(git(self.remote, "show", "main:data/contributions.json")), {"value": 2})
        self.assertIn("<title>2</title>", git(self.remote, "show", "main:cards/activity.svg"))
        self.assertEqual(git(self.remote, "rev-list", "--count", "main"), "3")
        self.assert_temporary_worktrees_removed()

    def test_push_failure_without_branch_movement_is_reported(self):
        hook = self.remote / "hooks/pre-receive"
        hook.write_text("#!/bin/sh\necho 'fixture: writes denied' >&2\nexit 1\n")
        hook.chmod(0o755)
        with self.assertRaises(subprocess.CalledProcessError):
            self.publish()
        self.assertEqual(git(self.remote, "rev-parse", "main"), self.original)
        self.assert_temporary_worktrees_removed()


if __name__ == "__main__":
    unittest.main()
