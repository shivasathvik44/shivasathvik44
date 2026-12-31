#!/usr/bin/env python3
"""Regenerate profile assets from the latest branch and publish a fast-forward.

A temporary, detached worktree keeps the caller's checkout intact. If another
writer advances the branch during generation, fetch its changes and regenerate
with its latest scripts before retrying. Only generated cards/data are staged.
"""

import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
import time


BOT_NAME = "github-actions[bot]"
BOT_EMAIL = "41898282+github-actions[bot]@users.noreply.github.com"


def run(command, cwd, *, check=True, capture=False):
    return subprocess.run(
        command,
        cwd=cwd,
        check=check,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        timeout=120,
    )


def git(repository, *arguments, **kwargs):
    return run(["git", *arguments], repository, **kwargs)


def revision(repository, ref):
    return git(repository, "rev-parse", ref, capture=True).stdout.strip()


def fetch(repository, branch):
    git(
        repository,
        "fetch",
        "--no-tags",
        "origin",
        f"refs/heads/{branch}:refs/remotes/origin/{branch}",
    )
    return revision(repository, f"refs/remotes/origin/{branch}")


def publish_profile(repository, branch="main", attempts=3):
    repository = Path(repository).resolve()
    if not 1 <= attempts <= 5:
        raise ValueError("Publish attempts must be between 1 and 5")
    git(repository, "check-ref-format", "--branch", branch, capture=True)

    for attempt in range(1, attempts + 1):
        base = fetch(repository, branch)
        print(f"Profile refresh attempt {attempt}/{attempts} from {base[:12]}", flush=True)

        with tempfile.TemporaryDirectory(prefix="profile-art-") as directory:
            worktree = Path(directory) / "checkout"
            git(repository, "worktree", "add", "--quiet", "--detach", str(worktree), base)
            try:
                # Use the latest remote generator, not the workflow event's old checkout.
                run([sys.executable, "scripts/fetch_contributions.py"], worktree)
                run([sys.executable, "scripts/render_all.py"], worktree)
                git(worktree, "add", "--", "data/contributions.json", "cards/")

                changed = git(worktree, "diff", "--cached", "--quiet", check=False)
                if changed.returncode == 0:
                    print("No profile changes detected", flush=True)
                    return None
                if changed.returncode != 1:
                    changed.check_returncode()

                git(
                    worktree,
                    "-c", f"user.name={BOT_NAME}",
                    "-c", f"user.email={BOT_EMAIL}",
                    "-c", "commit.gpgsign=false",
                    "commit", "-m", "chore: refresh animated profile",
                )
                commit = revision(worktree, "HEAD")
                pushed = git(worktree, "push", "origin", f"HEAD:refs/heads/{branch}", check=False)
                if pushed.returncode == 0:
                    print(f"Published profile art at {commit}", flush=True)
                    return commit

                latest = fetch(repository, branch)
                # A push can reach the server even if its response is interrupted.
                included = git(repository, "merge-base", "--is-ancestor", commit, latest, check=False)
                if included.returncode == 0:
                    print(f"Profile commit already present on {branch}: {commit}", flush=True)
                    return commit
                if included.returncode != 1:
                    included.check_returncode()
                if latest == base:
                    # Permissions/server failures cannot be fixed by rebasing.
                    pushed.check_returncode()
                print("Remote branch advanced; regenerating from its latest source", flush=True)
            finally:
                # Only the temporary worktree created above is removed. The caller's
                # files, branch and uncommitted work are never reset or cleaned.
                git(repository, "worktree", "remove", "--force", str(worktree))

        if attempt < attempts:
            time.sleep(2 * attempt)

    raise RuntimeError(f"Remote branch kept changing during all {attempts} publish attempts")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--branch", default="main")
    parser.add_argument("--attempts", type=int, default=3)
    args = parser.parse_args()
    publish_profile(Path(__file__).resolve().parent.parent, args.branch, args.attempts)


if __name__ == "__main__":
    main()
