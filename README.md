# Academic Fieldbook v0.4 — Biblical Language Integration (release candidate)

Local development build, based on Academic Fieldbook v0.3 (`65a081f0f5a4548ea853bdc3e25c905e401578b4`). The existing GitHub Pages main branch has not been changed. The source files in this archive are intended to be staged on the `v0.4-biblical-language` branch and tested before merging to main. No private academic content or personal notes are included. The test fixtures are public-domain KJV verses and synthetic records.

## What changed

- The existing reader renders the original resource text as before, including its search highlighting. For explicitly labelled KJV reading resources it validates book, chapter, verse and full verse word sequence against the original Ministry Fieldbook KJV2003 phrase-tagged source. Matching source groups are made clickable. The app does not guess individual word alignments or modify stored resource content. Different punctuation, capitalization and spacing are tolerated; wording differences are not.
- Tap a linked word or phrase to open a local lexical panel. Multiple tagged identifiers are offered as choices. Tap a linked verse number for all available original-language forms. Roots, BDB, Thayer, morphology, concordance, and cited verses remain inside the popup. Close it to continue in the same reading. There is no separate Bible workspace.
- The reference corpus is independent of the personal AcademicFieldbook IndexedDB (`library`, `state`), which retains its version-1 import/backup format and resource IDs. Offline preparation uses the recovered Ministry Fieldbook reference database contract in a separate database. No course content is uploaded.
- Reference Mode deliberately disables the additional biblical research tools. CLI's assessment rules must be checked before using any external references.

## One-time setup after deployment

1. Export a personal JSON backup in v0.3 before updating. Keep it private. Do not clear Chrome site data.
2. Reload the existing HTTPS GitHub Pages address after a tested release has been merged to main. Close/reopen the installed PWA if needed. The new shell cache uses `academic-fieldbook-v04`; manifest identity and database names remain unchanged.
3. Open **Bible tools → Prepare complete Bible for offline** while connected. Keep the app open. Approximately 84.9 MB of reference assets are saved on the device, with retry/resume support.
4. Select **Verify offline lookups**. Then close the app, enter airplane mode, reopen it, and test a known reading: Numbers 12:1 (Ethiopian → H3571, root H3569) and Exodus 40:34 (glory → H3519). Close the popup and confirm the reading and personal data remain intact.
5. Continue importing the usual version-1 unit packages. There is no new per-unit dataset or schema.

## Scripture formatting standard

A standalone Required reading or Supplementary reading resource must have a title ending in `(KJV)` or `(King James Version)`. Use the canonical full book name and chapter number as a separate paragraph. Separate each chapter heading and numbered full verse with a blank line. Use `chapter:verse ` before the exact KJV wording. Nonconsecutive chapters repeat the book/chapter heading. Keep the established KJV source URL. For example:

```
Exodus 31–34, 40 (King James Version)

Exodus 40

40:34 Then a cloud covered the tent of the congregation, and the glory of the Lord filled the tabernacle.
```

Existing correctly formatted readings are linked at render time. Non-KJV and instructional text stays unchanged. A mismatch is left plain; never change the instructor’s quotations or force an incorrect Strong’s number. ElevenReader production remains unchanged (no standalone Bible readings, no added lexical tags). If a prior reading uses different formatting, it remains readable and searchable, but may require formatting review before it can receive links.

## Tests and release gates

`node tests/core.mjs` runs corpus validation, alignment, import/backup-shape, search, simulated IndexedDB/local-only fetch and simulated DOM/popup tests. The local run passed. Syntax checks passed for all JS modules. `tests/browser_acceptance.py` is a proposed real-browser acceptance script (install Python Playwright and Chromium; run `python tests/browser_acceptance.py`). The actual browser run was blocked by the environment's URL policy before the application loaded. Real browser/PWA, installed Lenovo touch/airplane-mode tests, and testing against all actual imported units are outstanding. The complete Unit 4 JSON could not be materialized, so representative excerpts were used. Do not call this a verified production release until those tests and a safe deployment are complete.

## Deploy from a computer with Git access

1. Clone the existing repository and switch to `v0.4-biblical-language`, which was created from the v0.3 main commit. Copy this archive's contents into that working directory (including the hidden `.nojekyll` file). Do not copy any personal backups or CLI materials.
2. Run `node tests/core.mjs`; serve the folder over HTTPS or localhost and conduct browser acceptance. Do not use a direct `file://` launch. Test that the original application functions still work.
3. Commit the candidate on the development branch and push it. Review the branch and merge into main only after acceptance. Preserve the existing Pages settings and URL. Back up before updating your installed app. Revert the merge if regression occurs; never clear the personal database.

The archive contains all generated runtime assets, all adopted source files and transformation scripts, source lock and license notices, so no runtime Bible API or regeneration is needed. The original GPL-covered data source and corresponding transformation script are supplied. `python scripts/fetch_locked_sources.py` retrieves exact pinned inputs if needed, and `python scripts/build_bible_data.py` regenerates the reference JSON. See `sources.html`, `licenses/`, `sources.lock.json` and `BIBLE-DATA-PROVENANCE.md`. Ministry-specific app code, sessions, music, and PDFs are not included. Original-language forms are passage-level source records; they are not guaranteed word-for-word interlinear alignment. The Hebrew H3571/H3569 distinction is retained as recorded by the respective data sources.
