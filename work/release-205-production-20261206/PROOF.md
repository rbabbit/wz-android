# Signed 0.99.205 production candidate — 6 December 2026

The exact signed APK is `Warzone-2100-Android-0.99.205-Production-FFA-r1.apk`,
version code95000314, SHA256
`1bd02e1c6daf2d7d7f9599042a0ba9fa15cda0f133aa04513bd60b77f0b0002a`.
It uses the existing direct-release signing identity, production HTTPS intake
and schema3 committed receipts. It has not been uploaded or added to the update
feed. This new artifact still needs the owner's exact-build approval.

## Exact APK / offline recovery / VPS proof

The APK was installed over204 on owned emulator5562, preserving its prepared
data. Its native WASM/data match204. The previous8970 ADB reverse was removed.
Both Wi-Fi and mobile data were disabled before launching FFA. The actual native
EMAG game was observed active with the seeded fixture. After the game returned
to the native FFA setup screen, the app was force-stopped before networking was
enabled, then restarted without starting another game.

The same APK recovered and uploaded both immutable events over
`https://wz2100.uk/api/game-mode-count`. The operator-network route stored them
in the separate private staging database, using the identical production code
and receipt contract. Read-only checks found2events,1game and1completed report:

| Observation | Stored value |
|---|---|
| Result | Win |
| Game clock / foreground | 52 seconds /51 seconds |
| Local unit kills / losses |3 /0 |
| Bot losses |1 each across3bots |
| Starting / final research state |44 /45 topics |
| New research |R-Cyborg-Metals01 — Cyborg Composite Alloys |
| Final capture |terminal-native, validated native game-history source |
| Event version / exact-byte hashes |0.99.205; both stored BLOB digests match |

The public production database had0schema3events throughout this test. No QA
game, event, identity or counter was copied into public activity. Earlier204 QA
events remain in their separate local database and were not uploaded by205.

This was a **seeded native fixture**, not a natural full-length match. A temporary
unshipped script placed three native targets and armed units, started ordinary
laboratory research, then issued actual attacks. Stock native damage and victory
rules supplied the outcome and counters. No telemetry packet, counter, result
flag or game-over callback was injected. The real schema3 HTTP bodies came only
from the signed APK. The public test service was never sent synthetic POSTs.

## Compatibility and remaining limits

Fresh FFA uses schema3. Restored FFA and other modes retain the existing schema2
path; they are not claimed to have new durable per-game coverage. Initial grants
are separate from newly observed research; later grants can still be part of a
topic-state difference. No invented percentage or online-player count is shown.
The production direct APK preserves203's existing test-ad configuration; this
release does not convert monetisation or publish a Play bundle.

Focused source tests cover protocol/environment isolation, exact receipt
matching,128KiB envelopes, process-exit/commit boundaries on the server and
unchanged legacy contracts. Native bridge length limits and larger six-player
full-research end states have not received a live engine run. Saved-game lineage
and all other native mode families remain follow-up work.

The compatible VPS service and isolated operator route are deployed with a
consistent pre-change SQLite/config/code backup under
`/root/warzone-telemetry205-before-prod205-20261206-a`. Accepted public events are
never erased by rollback. Public download/feed remain203 until approval of205.
Private staging readback is available locally through the owner SSH tunnel and
compact proof preview8981; it is not exposed by the public website.
