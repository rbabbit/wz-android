# Warzone 2100 Android 0.99.103 — FFA mock 1 correction

Normal-channel local test APK with demo rewarded ads; not published.

FFA title/metadata scale, briefing spacing, preview containment and proportional compact header now follow selected mock 1. Compact Difficulty and long rewarded-ad labels fit. Native controls, actual map content, access gates, saves and existing footer are preserved.

The exact full APK was installed and checksum-verified on owned5562. Wide/compact/tablet layout, difficulty/group/map controls, Maps/Challenge/Saves returns and a real FFA launch/return were checked. See design-qa.md and qa/ffa-fidelity-103/VERIFICATION.md for evidence and limits. Previously observed emulator black terrain remains outside this launcher correction. No ad playback or broad gameplay coverage is claimed.

Rebuild with tools/build-normal-apk.py --test-ads and your own external test-signing inputs. No signing key or application data is included in this complete source archive. Historical source and assets are retained from the complete 0.99.102 archive with current changes overlaid.
