# Academic Fieldbook v0.1 — test prototype

A dependency-free offline-first academic reference PWA, seeded with an empty Old Testament Survey / Lesson 1 folder. No CLI material, accounts, AI, or remote search are included. Uses a passage search and local database approach adapted from the MIT-licensed Offline PWA Notes project (https://github.com/Mani9006/offline-pwa-notes). See LICENSE-UPSTREAM.txt. This is not a compiled fork of the upstream React application.

## Install

In GitHub Settings > Pages, choose Deploy from a branch, main, / (root), then Save. When the deployment is live, open its HTTPS URL in Chrome on Android, wait for the footer to say Offline cache ready, and select Install app / Add to Home screen. Check airplane-mode operation before relying on it. Keep backups. Do not publish your course materials in this repository.

## First lesson

Select Old Testament Survey > Lesson 1, then + Resource. Enter the original title, resource type and source URL, and paste original text or choose a TXT/Markdown file. Save. Repeat for distinct readings and transcripts, only where permitted. Search by one or more keywords, quoted phrase, uppercase OR or excluded words prefixed with a minus sign. Default matching requires all terms within a passage. Reference mode hides study summaries and editing controls. Confirm institutional rules before assessment use.

## Backups and limitations

Backup exports JSON; Restore replaces the current library after confirmation. No synchronization. PDF/DOCX extraction, automatic webpage importing, course/lesson renaming or deletion and performance testing at full library size are not implemented. Browser and Lenovo offline operation must still be tested. Local browser storage can be cleared; retain private backups.
