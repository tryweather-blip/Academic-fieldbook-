# Ministry Fieldbook — Bible architecture and sources

This is an extension of the Lenovo Fieldbook, not a second Bible application. Baseline source commit: `38af1253ec91b29aa6dc137e1fd32787279b37e0`, corresponding to the previously deployed version 2. A byte-preserving source/asset backup was created before editing. The older Google Drive master was not changed.

## Workspace and data boundaries

The existing Service Reader, Music, Setup, sessions, service order, resource types, file imports, six pedal mappings and local backup format remain. Bible is the fourth destination in the same overlay drawer.

| Concern | Implementation |
|---|---|
| Personal data | Existing `ministry-fieldbook-v3` IndexedDB, version 1, store `state`, key `main`; JSON `version:3` remains compatible. |
| Service | Existing `session.resources` plus `session.order`; no rebuild occurs merely because Bible or Music opens. |
| Music | Existing shared inventory plus `session.songs`; existing music anchors and positions remain. |
| Bible position | Optional global `state.bible`: book, verse anchor, pixel offset and selected range. Independent of Service and Music. |
| Scripture identity | Optional `resource.scripture`: `{book,chapter,verse,endChapter,endVerse,translation,source}`. Book is a zero-based canonical index, Genesis=0, John=42, Revelation=65. The address is independent of resource text. |
| Bundled references | Separate `fieldbook-reference-v1` IndexedDB, store `files`; keys are namespaced by data version. Immutable JSON input blobs stay outside personal backup data. |
| App installation | Existing manifest, standalone/fullscreen request and same-origin service worker; shell caching now includes Bible modules, catalog, manifest, source notices and license texts. |

Bible lives in `dist/bible.js`, data access in `dist/bible-data.js`, and the reference editor in `dist/scripture-editor.js`. Existing core functions call these modules through small workspace/state hooks. No third-party application shell, framework, account or live Bible API was embedded.

Service and Music keep their existing mounted DOM trees during navigation. Bible also remains mounted; ordinary returns restore its verse anchor and pixel offset. A Scripture-link action deliberately sets a validated new range, loads that book and scrolls to its first requested verse. A recent-request token prevents older book loads from replacing a newer request. Lexical history is a separate stack of panel contents and panel scroll positions; it does not change the Bible pose. Following a lexical Scripture reference deliberately navigates Bible and closes the study panel.

## Complete reader and efficient data loading

- 66 books, 1,189 chapters, 31,102 KJV verses; every chapter's consecutive verse bounds validated.
- KJV text and source phrase tags are stored by book. A book is fetched/read once when needed; a maximum of three parsed book promises are retained in the data-access memory cache.
- Initial rendering includes the target chapter and its immediate neighbors. Scrolling appends/prepends subsequent chapters without a menu transition. The already-read portion is retained while reading that book.
- Strong entries and concordance are divided into 100-number JSON shards. Up to 24 parsed lexical shards are retained; full lexical files are not repeatedly parsed for each word.
- The BDB outline file loads when first needed. Thayer entries and Greek usage outlines travel in their relevant lexical shard.
- Reference preparation downloads 415 files (manifest plus 414 data files), approximately 85 MB decimal, into the separate reference database. Existing files are reused on retry; completion is marked only after every file has been stored successfully.
- Runtime data access checks local reference storage before network fetch. An in-app verification temporarily disables reference-network access, clears parsed caches, and reads representative books, lexical entries, roots, BDB and concordance from disk.

The initial app shell does not download 85 MB during ordinary installation. The owner explicitly selects **Prepare complete Bible for offline** once, while connected. The app then needs no external Bible API. Updating the data requires rebuilding all data files and updating the data-version constant and shell cache version together.

## Structured Scripture resources

The existing resource editor gains a Scripture fieldset when its category is Scriptures. Book, chapter, start verse, end chapter/end verse and translation label are independent of text/document content. The local catalog validates ranges, including cross-chapter references.

**Use KJV — Automatically populate Scripture** draws the passage from the bundled KJV. Supplied text or documents stay unchanged when their source is **Keep supplied text or document**. Entering a non-KJV translation label selects the supplied-content path; modern Bible text is neither fetched nor redistributed.

Existing resources are not automatically retagged. An exact, validated title reference can be suggested, but confirmation or checking **Link a Bible passage** is required. Unlinked resources retain their previous behavior. Linking an imported image/PDF does not replace its binary body; leaving the editor body empty retains the file, as before.

JSON exports include personal references, source labels and Bible pose. They omit reproducible reference corpus blobs. Existing v3 and legacy backups remain accepted. Additive import still remaps session/resource/music identities instead of silently replacing saved sessions. Optional settings restoration also accepts and validates the exported Bible position.

## Repository investigation and adoption decision

Actual repository trees, READMEs, license statements, representative source modules and datasets were downloaded and inspected. Metadata alone was not used to adopt code. Exact adopted revisions, per-file Git blob hashes and SHA-256 hashes are recorded in `sources.lock.json`; the downloaded source bytes were verified against GitHub tree entries.

| Requested repository | What was inspected | Findings and decision |
|---|---|---|
| [1John419/kjs](https://github.com/1John419/kjs) | StrongModel, ReadModel/ReadView, loader, service worker, JSON dictionary and license | Offline/mobile architecture, IndexedDB data separation and separate lexical history were useful patterns. Software GPLv3-or-later; no separate comprehensive data clearance established for its full packaged data. No code or data copied. |
| [malexander-ogletree/ScriptureDesk](https://github.com/malexander-ogletree/ScriptureDesk) | index.html, lexical/tag JSON, KJV JSON, README | Locally cached companion files and separate derivation fields are useful. The inspected English-word alignment uses a longest-common-subsequence match against gloss words; this is not adopted as exact KJV alignment. No repository-wide software license found. README's data notices differ by source; no app code or packaged data copied. |
| [machshev/haqor-core](https://github.com/machshev/haqor-core) | README, AGPL license, tagnt.rs, lexicon_db.rs and source provenance | Rust generation/runtime database approach and explicit source pins are useful references. AGPLv3 software and separately licensed datasets require separate treatment. No Rust code or generated database incorporated. |
| [STEPBible/STEPBible-Data](https://github.com/STEPBible/STEPBible-Data) | TBESG/TBESH headers and records, TAGNT, TAHOT, morphology code tables, repository license statement | Adopted TBESG, primary TR-listed TAGNT records, primary L/Q/R TAHOT records where reference alignment is unambiguous, and exact morphology expansions under CC BY 4.0. **TBESH Meaning was excluded** because its header separately requires Online Bible permission. |
| [scottb24/kjv-strongs](https://github.com/scottb24/kjv-strongs) | Tree, README, Genesis/John JSON and lexicon JSON | Useful evidence of multilingual tag structure; stated retrieval was scraping. No verified repository-wide software/data license or sufficiently documented underlying rights. Not adopted. |
| [imbennyhim/Every-Promise-Thayers](https://github.com/imbennyhim/Every-Promise-Thayers) | README, LICENSE, NOTICE and actual thayers.html articles | Explicit CC0 edition of Thayer's 1889 public-domain text. All 5,521 available entries incorporated with paragraphs, sense numbering and cited examples. |

Additional adopted sources:

| Source | Permission and attribution | Use |
|---|---|---|
| [scrollmapper/bible_databases](https://github.com/scrollmapper/bible_databases), KJV OSIS JSON and KJV module 3.1 | Repository code MIT; data rights checked separately. CrossWire module grants use for any purpose and also declares DistributionLicense=GPL. KJV base text public domain in the US; module notes Crown rights in the UK. Full original notice and GPLv3 text included. | Complete KJV, supplied-word italics, phrase/multi-ID tags, source token IDs, independent concordance. Derived KJV/book and concordance assets supplied under GPLv3 with corresponding source and transformation script. |
| [openscriptures/HebrewLexicon](https://github.com/openscriptures/HebrewLexicon) | Digital files CC BY 4.0, credit Open Scriptures Hebrew Bible Project, David Troidl and Daniel Owens. Historical BDB and Strong text remain public domain. | Hebrew Strong, pronunciation/transliteration, BDB outlines, lexical index, explicit derivations and root relationships. |
| [openscriptures/strongs](https://github.com/openscriptures/strongs), Greek XML 1.4 | XML prologue explicitly states Public Domain — Copy Freely; Ulrik Petersen's digitization. The separate CC-BY-SA JSON edition was deliberately not used. | Greek Strong lemma, transliteration, pronunciation, definitions, derivation and compare references. |

CC BY 4.0 attribution, source links and changes are available in the app at **Sources & licenses**, offline after shell preparation. CC0 imposes no attribution condition, but source credit is retained. GPL-covered data and its corresponding source are included; no noncommercial data is bundled. These notices apply to their respective data components and do not purport to relicense the independent Fieldbook application or personal ministry content.

## Language mapping and traceability

KJV source OSIS supplies phrase associations rather than a guessed one-word/one-lemma alignment. For example, **The wind** in John 3:8 has G3588 and G4151; the panel offers both. A source token split over multiple English spans is counted once in concordance using its source identifier. Empty English spans still retain source concordance membership. Translator-supplied words remain plain/italic and may have no direct tag.

The verse-number study action exposes original-language records and phrase identifiers without inventing an English alignment. Original forms sharing a Strong identifier at the passage are shown separately with their morphology. The bundled original-language subset covers 29,126 KJV-numbered verses; full phrase tagging remains available for all 31,102 verses. Records with explicit shifted or ambiguous reference notation are omitted rather than silently mapped. This is **not a full guaranteed interlinear**.

Greek original-language forms are retained only when the dataset lists TR among the editions. Hebrew forms retain primary Leningrad/Qere/restored records, not arbitrary variants. Reference numbering follows the source's English/NRSV scheme. Remaining verse-boundary and edition differences mean these forms are passage-level evidence. Disambiguating STEP suffixes are removed for backward-compatible Strong lookup; the underlying full semantic distinction is not claimed to survive that normalization.

BDB hierarchy and Greek source sense divisions are preserved. Explicit biblical citations are made clickable only after validating their referenced book/chapter/verse against KJV. Multi-reference or inherited abbreviated citations may remain plain text. No contextual sense assignment was invented for a BDB outline lacking examples. A concordance provides actual usage passages independently. Historical lexicon transcription errors or differing derivations remain source limitations.

Strong derivation links, related/compare links, and OSHB lexical-index roots are labeled separately. G4151 → G4154 and H7307 → H7306 are documented source relationships. BDB parent links can open entries without Strong numbers. Uncertain/unknown derivations remain so; entries with no further documented root do not receive invented links.

## Reproduce and validate

The deployed `dist/` directory is buildless and self-contained. Serve it over HTTPS for PWA installation, or localhost for development. No package install is needed to run the delivered app.

To regenerate reference assets, use Python 3 plus lxml:

```sh
python scripts/fetch_locked_sources.py
python scripts/build_bible_data.py
python tests/data_integrity.py
node --check dist/app.js
node --check dist/bible.js
node --check dist/bible-data.js
node --check dist/scripture-editor.js
node tests/service_worker_test.cjs
```

The complete source package already contains the 25 adopted upstream source files, so network retrieval is optional for regeneration. It excludes all inspected-but-unlicensed third-party application code. Bundled PDF.js and JSZip retain their existing vendor license notices.
