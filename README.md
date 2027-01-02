# Gifts

Served at https://bucklerfamily.estate/gifts/ (the estate build reads this repository's `main`, folder `public/`).
Registry count is unresolved in our records (59 vs 71; this page has been numbered both 66 and 67), so no slot
count is shown until the registry is reconciled. Reviewed as at 29 Dec 2026.

Fallback: https://unclehowell.github.io/cedwyn-gifts/public/ — prepared, not yet enabled (404 checked
27 Dec 2026). Enable GitHub Pages for this repository (main branch, root; the root `index.html` redirects to
`public/`) and verify the rendered fallback before calling it live. The page stands alone there: the shared
estate header script loads only on bucklerfamily.estate.

Dashboard of land gifted plus one chronology, c.1570 onwards, of the known title chain and custody of Parcels A (A1 north woods, A2 house and garden), B (meadow) and C (the green, VG41) at Tŷ Mawr (Great House), Llandough. Title (freeholder) and custody (tenant / occupier) sit side by side. Bute and Cardiff Corporation, Daniel Thomas & Son, Mountjoy Ltd, Western Ground Rents, BP and the Williams family are drawn as one continuous band with no dividing line between their hand-offs.

Gift markers: ● recorded as a gift (or for a nominal sum) · ◐ no price stated in the source · ○ consideration not checked · – no transfer on the record.

## Files
- `public/data/chronology.json` — the rows (date, event, title holder, custody, parcels, gift marker and note, our catalogue record IDs, what has been seen). Edit this, then rebuild.
- `tools/build.py` — writes `public/index.html`, `public/data/slice-manifest.json` and `public/sw.js` (client-side cache) from the data (static; works without JavaScript; search and filter chips are a small enhancement).

- `public/data/slice-manifest.json` — this webapp's catalogue slice manifest: every catalogue record ID the rows draw from the central catalogue, row and gift-marker counts, and a hash of the slice. The centre stays the catalogue; this slice holds only what pertains to Gifts, with no record text duplicated. The union of all webapp slice manifests is what would reconstruct the centre if it were ever lost.

- `tools/check.py` — the Gifts flywheel check. Run it after every edit: row order, record IDs, gift markers, counts quoted in the interpretation, manifest freshness, fallback redirect, and review-date staleness (fails after 45 days).
- `tools/check_alignment.py` — the version alignment check. Run it after `tools/build.py` and `tools/check.py`: the version string and the change log must agree across README, chronology, manifest, Kissed Frogs slice, built page and service worker.
- `public/index.html` — the built page.
- `agent.md` — the rigid rules for editors (human or agent): one PR at a time, preview before deploy, versioning, rollback and hard bans.

## Rules for editors (human or agent)
- Every row links our own catalogue record (`https://bucklerfamily.estate/catalogue/?id=<ID>`). A row with no primary record seen says "not checked".
- Add-only: never reword or remove an existing catalogue record; correct a row here with a dated change-log line.
- Present the record in neutral dated wording; no conclusions on the page beyond the labelled Interpretation box. Follow the site's editorial memory and banned-word list.
- Apex paths only (`https://bucklerfamily.estate/<path>`), never a subdomain. The one exception is the GitHub Pages fallback address above.

- Flywheel: when a catalogue record, reply or note touches a transfer, price, holder or parcel on this page, update the row (or the not-checked list) in the same pass, bump `reviewed_as_of`, rebuild, and run `tools/check.py`. Nothing is live until the rendered page at the deployed address shows it.
- Brand guideline: follow `cedwyn-brand` GUIDELINE.md (checked v0.1.0, as of 2027-01-01). Record the guideline version and as-of date in each PR. Shared header and footer, day/night theme (`ghf-theme`), glass surfaces that never obstruct, and a labelled modal are required on every preview.
- Tracking issue: https://github.com/unclehowell/cedwyn/issues/551

## Change log
| Version | Date | Change |
|---|---|---|
| 0.3.2 | 2027-01-01 | Docs only: README change log corrected to match the version history (0.3.1 is dual-DB federation, flag off; 0.3.0 was dashboard lock); version alignment check added; brand guideline v0.1.0 (as of 2027-01-01) recorded and preview rules added to agent.md. No routing, feature or Pages change. |
| 0.3.1 | 2026-12-29 | Dual central database federation, additive only, flag off: Kissed Frogs quarantine slice beside catalogue slice, source_db/record_status fields in manifest, counts reconciliation. Landing unchanged while flag off. |
| 0.3.0 | 2026-12-29 | Dashboard lock: gauges and bars only on landing, labels only, all text in modals on selection. |
| 0.2.0 | 2026-12-29 | Dashboard of land gifted (tiles and bars by kind and recipient, modal rows, info icon); chronology extended to c.1570 with estates left on death: Herbert gift to Vaughan, Vaughan sale to Mathews, Williams of Caerphilly estate to Bute (1870), Alfred Thomas estate to Cardiff Corporation (1927); 1955/1994/VG41 leads labelled. |
| 0.1.0 | 2026-12-27 | Prepared, not live until rendered page verified: reviewed-as-of date, stale slot count removed, 1877/c.1928 wording corrected, search, slice manifest, client cache, GitHub Pages fallback prepared (not yet enabled), flywheel check. |
| 0.0.1 | 2026-11-10 | First release (takes slot 56, was coming-soon-56). |
