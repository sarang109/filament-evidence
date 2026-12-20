# Filament contribution evidence (private, self-updating)

Proof of my contributions to https://github.com/galaxy-io/filament (GitHub: `sarang109`).
A GitHub Action refreshes everything **daily**; no manual steps.

- `CONTRIBUTIONS.md` - ledger of PRs, issues, commits (SHA, state, dates, release credit)
- `pull-requests/`, `issues/` - threads I opened. Per item: `NNNNN.json` (raw: body, comments, reviews, inline review comments, timeline events, changed files), `NNNNN.md` (readable chronological transcript with every comment and @-mention), `NNNNN.diff` (the full PR diff)
- `involved/` - same three files for every OTHER thread I commented on, reviewed, or was @-mentioned in
- `commits/commit-comments.json` - commit comments by or mentioning me; `discussions/` - GitHub Discussions involving me
- `commits/my-commits.json` - my commits with containing PR and first release tag
- `releases/` - all upstream releases + those that credit my work
- `snapshots/` - Internet Archive receipts, re-taken when a PR changes state (open -> merged)
- `attestations/` - maintainer confirmations, Software Heritage receipt (add by hand when received)
- **Releases tab** - weekly full-code `.bundle` (the last 12 are kept). Restore: `git clone <file>.bundle filament`
- The git history of this repo is the dated timeline of how each item progressed.

If a run fails (e.g. upstream went private), GitHub emails the repo owner. Past bundles and data stay here.
Manual run: Actions tab > Evidence backup > Run workflow.
