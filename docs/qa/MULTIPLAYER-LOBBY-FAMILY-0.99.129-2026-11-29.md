# Multiplayer lobby family fallback — 0.99.129

Local signed normal test APK, versionCode95000229. Not published; no VPS/feed, GitHub release, SourceForge or Google Play changes. This APK must be approved by the user before any publication.

Normal lobby requests retain the existing bundled Cronet path. If the native join receives successfully parsed, empty connection arrays and no errors, it now makes one additional, freshly signed native lookup with an explicit HTTPS address family. Private routing metadata travels through the JS/Android bridge and is removed before network transmission. Both `/lobby/api/v1/` and root `/api/v1/` paths are recognized. A per-join flag prevents repeated fallback; generation/state guards and exactly-once result aggregation reject stale or duplicate completions.

The alternate HTTPS client resolves the official lobby hostname on the active Android Network, filters to the requested family and binds sockets to that same Network. Each request has a separate connection pool, a bounded deadline, existing response limits, normal certificate/hostname validation, no automatic POST retries, no redirects and no proxy. Network loss, Back and leaving retire pending family requests. There are no static server addresses, APN changes, global DNS overrides, IPv6 disabling or host-policy bypasses. Endpoints remain paired with their corresponding returned join tokens.

The isolated native fetch adapter now preserves completed HTTP error responses and their bodies for the existing lobby parser. HTTP406 host restrictions, expired-room errors and verification challenges can be handled properly instead of losing their detail as `Returned Error`. Canceled/incomplete transfers and real DNS/TLS failures remain failures. Unsupported methods or incomplete endpoints receive a distinct diagnosis and do not trigger the empty-response fallback.

Only three isolated native lobby objects were rebuilt: `netlobby.cpp`, `joiningscreen.cpp` and `urlrequest_emscripten.cpp`. The MP128 TCP-open acknowledgement fix and all prior gameplay/UI objects are retained. Original source/archive caches were hash checked unchanged. Frozen game data and loader/IPv6 adaptations are retained. APK asset comparison confirms2457 existing assets unchanged; the intended differences are four MP runtime files, three legal notices and the dependency/compiler-generated suffix/profile assets.

The fallback uses OkHttp5.5.1 and Okio3.18.1 with pinned licenses. Their current Android artifact requires compile SDK37; compilation uses the installed37.2 platform. The app's minimum API26 and target API36 remain unchanged. This is a normal demo-ad test APK, using the retained signing identity; no Play AAB was requested or generated.

## Exact APK evidence

Installed/delivery SHA256: `7526a0de0cbf3aaf9596b2205c45e617da9e1ba899b2d0c0bf317d6e5d6dfb2a`.

- Actual official Arc-Mw Mod v160 / Wave-Defense waiting-room acceptance via fresh signed family fallback on Wi-Fi. Native `NET_ACCEPTED` was observed. The runtime fixture changed only the primary replies to empty arrays; the subsequent signed request, HTTPS lookup, returned endpoint/token and native host connection were real and unmodified.
- Actual Arc Wave normal join on validated emulator CELLULAR, followed by completed native map/mod download. Returned to the usable lobby without Ready, starting a match or public chat.
- Actual official EMAJ joins through both normal Cronet and the forced-empty/family-fallback path on Wi-Fi and validated emulator CELLULAR. Successful primary joins did not invoke fallback.
- Real unlisted private PC-host IPv4 and IPv6 joins with native chat echo on both emulator transport modes. IPv6 uses a disclosed external Android::1 TCP relay to the real private host; no relay or test observer ships in the APK.
- Controlled native HTTP406 body preservation, no fallback on host denial or unsupported backend, exactly one bounded fallback for empty replies, and cancellation rejecting deliberately delayed completed responses.
- Bridge checks cover primary/family isolation, removal of private metadata, invalid-hint handling, cancellation without request replay and duplicate completion rejection.
- The installed APK hash matches the delivery file. Screenshots/native room snapshots and transport logs were retained. Original emulator Wi-Fi/mobile settings were restored and private test fixtures stopped.

The first internal build's fallback matcher omitted the live `/lobby/` prefix. A focused runtime check caught that failure, it was corrected, and the final APK checks above were rerun. That superseded APK is preserved locally and is not the delivery. A test observer was also accidentally started while an install was pending; it was restarted after installation and the exact installed hash was then verified. These setup failures are not passes or failures of the final APK.

The initial public Wave attempt used a currently advertised port2108 that timed out from Android and Windows. A later fresh listing returned port2103 and native acceptance succeeded. This is recorded separately from the original empty-details error; the build does not promise to make an unreachable host port reachable.

## Limits

Real physical4G/5G, Arc's USA phone and public Internet IPv6/NAT64 routing remain unverified. Emulator CELLULAR is not a carrier test, and the loopback relay is not Internet IPv6 proof. The tests establish the implemented fallback and existing paths on the available environment; Arc's original phone response was not captured. No public match was started, and no claim is made about full Wave gameplay.

See `work/mp-family-129/VERIFICATION.json`, `checks.jsonl`, native room screenshots/logs, `asset-integrity.json`, `installed-identity.json` and `vendor/native-129/native-build.json`. Build/fixture scripts and the complete matching source archive are retained.
