# Agent rules for Gifts (cedwyn-gifts)

Rigid standard operating procedure for human or agent editors. Only the owner's express instruction can bypass it.

## Changes and pull requests
- Every change goes through a pull request. Do not commit directly to `main` (except the owner's own merge).
- One PR at a time. When a PR is pending, add new work to that PR. Do not open a parallel PR and do not redeploy a preview.
- One approval bundle per release. Never split a release across several approvals.
- Tests and checks before review: run `python3 tools/build.py`, `python3 tools/check.py` and `python3 tools/check_alignment.py`. Paste the output in the PR.
- Do not enable GitHub Pages and do not change `/epistemology/` routing in this repository. The mirror 404 and `/epistemology/` 404 are owner and central `unclehowell/cedwyn#637` blockers.

## Files that travel together in one PR
- `CHANGELOG` records: the `README.md` Change log table and the `changelog` list in `public/data/chronology.json`. They must agree on version and date.
- `README.md`: files list and change log.
- `agent.md`: this file, when the rules change.
- Do not reword or remove existing catalogue rows without a dated change-log line (add-only rule).

## Preview before deploy
- A Cloudflare preview must be presented to the owner before any deploy. Do not deploy on your own.
- Use a reversible non-production Cloudflare Pages preview deployment on an existing Pages project (Direct Upload, branch is not the production branch). Never deploy to production. Record the preview URL, deployment ID and rollback (delete that deployment) in the PR body.
- Do not create a new Cloudflare account or put credentials in a file, the repo or chat. Use connected-account tools only.
- State the preview status in the PR body. If no preview is deployed, say so and say why.
- Before the owner relay, verify the externally rendered page on desktop and mobile: shared header, shared footer, day/night theme (`ghf-theme`), dashboard gauges and the labelled modal. A URL is not live until the rendered page at both the apex (`https://bucklerfamily.estate/gifts/`) and the mirror shows the change. A build or a file in git is not proof of a live page.

## Brand guideline
- Read `unclehowell/cedwyn-brand` GUIDELINE.md before a design or preview change. Check the version and `as-of` date and record them in the PR. Latest checked: v0.1.0, as of 2027-01-01.
- Follow the design flywheel: glass surfaces that never obstruct, soft two-layer shadows, 16-24 px radii, tiny sans labels, tabular numerals, reduced-motion and reduced-transparency safe. Dashboard landing shows gauges and bars only; detail opens in a labelled modal.

## Versioning and release
- Bump the version only for the staged change. Do not add extra bumps unless the scope changes.
- After the owner merges the PR, re-release with a proper semver bump of `+0.0.1`: update version strings, README change log, chronology change log, rebuild, run the checks, and present the next PR.
- Staged version for the current docs-only PR is `0.3.2`. Expected next bump after merge: `0.3.3`.

## Auto-merge
- Auto-merge is allowed only after 4 hours of idle time on the PR. Any activity (comment, push, edit, review) resets the timer.
- Auto-merge does not replace owner approval of a deploy or a Pages change.

## Rollback
- Each PR body must state how to roll back. For docs-only and data-only changes, revert the merge commit on `main` and rebuild. Never rewrite history on `main`.
- For a preview deployment, roll back by deleting that non-production deployment (Cloudflare Pages deployment ID in the PR body). Production is not changed by a preview.

## Messaging and Muse
- Muse is the messenger for this project. Report PR URLs, check output and blockers to Muse on the Gifts tracking issue (`unclehowell/cedwyn-gifts#3`).
- The Muse Chats API is unpublished and has no endpoint yet. When it is published, adopt it and add the WebMCP manifest in the Muse Chats API space.

## Hard bans
- Never use Proton.
- Never use Tab.
- Do not call a URL live before it is rendered and verified.
- Do not state a suspicion as a proved fact. Label leads as leads.
