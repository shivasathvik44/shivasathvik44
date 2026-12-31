# Profile artwork updates

`Update GitHub Profile Art` runs twice daily and can be dispatched manually.
It refreshes public GitHub contribution data, renders all nine SVG cards and
validates their XML before publishing `data/contributions.json` and `cards/`.
The existing Python fetcher dependencies, artwork style, embedded fonts and
reduced-motion behavior are retained.

The publisher fetches the latest `main` and generates in a temporary detached
worktree, leaving the calling checkout untouched. If another edit advances
`main` before the push, it fetches that edit and regenerates using the latest
remote scripts. There are at most three workflow attempts. Normal fast-forward
pushes preserve concurrent commits; permission/server failures without branch
movement are reported immediately. An unchanged render creates no commit.

All dispatch refs share one concurrency group because every update writes to
`main`. Checkout explicitly targets `main` with full history. Credentials use
the workflow's existing `contents: write` permission and checkout authentication.
The contribution fetcher still reads GitHub's public contribution endpoint.

Run the local Git regression suite (no GitHub connection required):

```sh
python -m unittest discover -s tests -v
```

Tests exercise successful publication, unchanged output, a real competing push
and a rejected write. They verify that concurrent profile edits and local
uncommitted files survive and that temporary worktrees are removed.

To refresh only the working artwork locally:

```sh
python scripts/fetch_contributions.py
python scripts/render_all.py
```

The workflow can be run from GitHub Actions or with:

```sh
gh workflow run update-profile-art.yml --ref main
```

Previously failed runs remain historical failures. Verification of a fix uses
a new run on the updated workflow.
