# 0.99.205 production-candidate source

Local source preparation only. No APK build, signing, upload, live request or
server change was performed by this implementation task. Root owns those steps.

## Routing and storage checks

Version is 0.99.205 / 95000314, distinct from the retained 204 QA APK. Explicit
`-PwarzoneTelemetryProductionFfa=true -PwarzoneTelemetryQa=false` enables schema3
for fresh FFA runs only, using `https://wz2100.uk/api/game-mode-count` and
`X-WZ-Telemetry-Schema: 3`. Restored FFA games and all other modes retain the
existing schema2 path. The default production flag is false. QA and production
cannot both be selected; neither production FFA nor QA selects a Play build.

Production uses `ffa_telemetry_production_v3.db` and `ffa-v3-production-` jobs.
Every immutable event row records its environment and endpoint. Queries and
claims require both to match the current fixed channel. Production ignores
older QA WorkManager requests before opening a database. No QA event history is
copied, relabelled, or sent to production. Earlier v1 rows migrate with explicit
QA identity, even if a database were copied manually.

Only HTTP201/stored or HTTP200/already_stored with matching schema, environment,
IDs, sequence, type, body SHA256 and a real JSON committed=true value can ACK an
event. ACK state changes also require ownership of the current SQLite lease.
204 and malformed or mismatched receipts retain the event for retry. No legacy
fallback exists for schema3 events.

## Payload and unknown-value checks

The raw UTF8 envelope limit is exactly 128*1024 bytes, matching the production
server contract. All observed topic arrays and zero counters are preserved.
Larger exact event bodies remain in SQLite as quarantined_size with an explicit
reason; they are never silently shortened or sent as successful partial data.
Absent capture evidence produces captureStatus=unavailable and omits unobserved
fields. A missing number does not become zero.

The existing MainActivity bridge has an earlier 120*1024 Java-character packet
guard. This implementation does not add multipart bridge capture or cross-save
lineage. Very large native packets may therefore be unavailable before the HTTP
envelope is constructed; normal capture and explicit missing-data behavior must
remain distinguishable in release claims.

## Signing and monetisation baseline

Keep the existing direct-update certificate:
`4499efe00477c7c724c06a1dd96f935864548665c13ab5e2bd0a9c0f83f7cb15`.
The established protected copy is
`C:/Users/punke/.android/Warzone-Direct-Release-130.jks`, alias `warzone-direct`.
Read it through WZ_RELEASE_KEYSTORE, WZ_RELEASE_KEY_ALIAS,
WZ_RELEASE_STORE_PASSWORD and WZ_RELEASE_KEY_PASSWORD process environment values.
Check its certificate before building; never substitute the distinct Play upload
key. Do not put credentials in commands, source, archives or logs.

The exact published203 direct recipe used testAds=true/live=false. Root explicitly
requested retaining that baseline for205, without a monetisation conversion.
Use `-PplayStoreBuild=false -PdirectDataDownload=true
-PwarzoneMonetisationTest=true -PwarzoneMonetisationLive=false`. This is not a
claim that live monetisation was validated.

## Focused verification and remaining gate

Run `python -B work/release-205-production-20261206/verify_java.py` for the focused
host checks. JAVA-VERIFICATION.json binds results to source hashes. Actual Java
code compiles against the retained SDK and cached WorkManager library in three
configurations. The tests cover channel/mode routing, strict receipt matching,
2,500-topic arrays, observed zeroes, unknown fields, and the actual source SQL
recovery/filter predicates with immutable bytes surviving a database reopen.
These host SQLite checks do not establish Android process-death recovery.

Root still needs the exact production-signed APK, production HTTPS receipt and
gameplay verification, pending-event Android restart evidence, matching source
package, and exact-build user approval before APK/feed publication. Preserve
203, 204r2 and all saved/native game data. The current public server contract
must be upgraded independently before schema3 can be acknowledged correctly.
