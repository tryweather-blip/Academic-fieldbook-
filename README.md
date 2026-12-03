# Academic Fieldbook v0.3 — test prototype

A dependency-free offline-first academic reference PWA, seeded with Old Testament Survey / Units 1–12. No CLI material, accounts, AI, or remote search are included. Uses a passage search and local database approach adapted from the MIT-licensed Offline PWA Notes project (https://github.com/Mani9006/offline-pwa-notes). See LICENSE-UPSTREAM.txt. This is not a compiled fork of the upstream React application.

## Install

In GitHub Settings > Pages, choose Deploy from a branch, main, / (root), then Save. When the deployment is live, open its HTTPS URL in Chrome on Android, wait for the footer to say Offline cache ready, and select Install app / Add to Home screen. Check airplane-mode operation before relying on it. Keep backups. Do not publish your course materials in this repository.

## First unit

Select Old Testament Survey > Unit 1, then + Resource. Enter the original title, resource type and source URL, and paste original text or choose a TXT/Markdown file. Save. Repeat for distinct readings and transcripts, only where permitted. Search by one or more keywords, quoted phrase, uppercase OR or excluded words prefixed with a minus sign. Search uses case-insensitive whole-word boundaries for keywords and quoted phrases, including excluded terms and highlighting. For example, not matches Not but not another, cannot, or nothing. Default matching requires all terms within a passage. Reference mode hides study summaries and editing controls. Confirm institutional rules before assessment use.

## Import Unit Package

In editing mode, choose Import Unit Package and select a JSON file. The format is:

```json
{"format":"academic-fieldbook-unit","version":1,"course":"Old Testament Survey","unit":"Unit 1","resources":[{"title":"Example reading","type":"Required reading","source":"https://example.com","content":"Original instructional text"}]}
```

The allowed resource types are Lecture transcript, Required reading, Supplementary reading, Lecture slides, Personal notes, and Study summary. Course and unit are matched by name, or created if missing. The import preserves existing resource IDs and content and skips identical text within a unit. Old Lesson N names are migrated to Unit N on startup and restore, with the twelve Old Testament Survey units seeded without deleting existing content. Backups remain compatible. No extraction from URLs or network uploads of course content.

## Backups and limitations

Backup exports JSON; Restore replaces the current library after confirmation. No synchronization. PDF/DOCX extraction, automatic webpage importing, course/unit renaming or deletion and performance testing at full library size are not implemented. Browser and Lenovo offline operation must still be tested. Local browser storage can be cleared; retain private backups.
