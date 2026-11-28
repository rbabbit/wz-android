# 0.99.119 publication verification

The user explicitly authorized publishing all accumulated changes, the exact delivered APK, VPS version feed and SourceForge on 2026-11-27. Publication completed 2026-11-28T00:10:19.374444+00:00. No Google Play upload, AAB or new gameplay testing was performed.

- Source commit: `e0445a5a3808e2fdaaac3f3a0a573ef736ad8930` on `codex/release-0.99.119`; 2,101 changed files, including all 203 changed app/native/build-source files verified against working bytes. Existing fuller GitHub QA notes are retained. Browser profiles, device data, temporary APKs and credentials are excluded. The working checkout/index was preserved.
- Latest GitHub release: https://github.com/rbabbit/wz-android/releases/tag/v0.99.119. Exact APK, both complete-source parts, join instructions/script, verification and checksums are uploaded. All seven GitHub asset SHA-256 digests match local bytes; release tag resolves to the source commit. Repository visibility remains private.
- VPS: https://wz2100.uk/downloads/warzone/warzone2100-andriod.apk. Version feed is 0.99.119 / 95000219, 1,001,747,326 bytes. Full staged/remote hash, public feed/length and first/last byte ranges match. Earlier 0.99.94 APK/feed are preserved at `/root/warzone-update-backups/20261127T233900Z-f6d94e6a-0.99.94-before-0.99.119`. Homepage and Caddy hashes are unchanged.
- SourceForge: https://sourceforge.net/projects/warzone2100-andriod/files/0.99.119/Warzone-2100-Android-0.99.119.apk/download. Existing mirror service completed upload/checksum comparison, confirmed mirror availability and updated the website mirror link.

APK SHA-256: `e8ff5e46bb80fdf1b0137f2d3250826c05a6f56b9b47c9c0d7cadcb025f0c6b5`.

Complete source ZIP SHA-256: `5ccdd4a50bd74b12cb22cb61fcb0f045fc865589bb6eaf9b704662bd65b92d8f`, 3,686,156,240 bytes. The two binary parts are rejoined and verified by the attached Join-Source.ps1. They contain actual large asset bytes; GitHub automatic source archives can contain existing LFS pointers.

The original per-change test limits remain in the audits and release notes. In particular, 0.99.119 Quick Game return confirmation and subjective speaker loudness remain unverified. Upload verification is not a new all-mode gameplay certification. Historical local-only delivery flags describe the earlier stage and are superseded by the separate explicit publication authorization.
