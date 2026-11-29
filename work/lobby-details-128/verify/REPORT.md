# Released0.99.128 focused network verification

The installed APK SHA-256 is eb1d0a512b9cefb3ee28f8da743d2c18833604f190f2ddb5bef510c87591e437, matching the approved/published APK. No product source change, replacement APK, publication or update-feed change was made.

Passed: native IPv4 private-room acceptance/return; native IPv6 private-room acceptance/return through the external Android ::1 relay; actual native IPv6 chat echo; both address families on validated emulated CELLULAR; restoration of original network settings; controlled reproduction of the exact screenshot error by replacing connection arrays with empty arrays in two successful lobby responses; return/input restoration after that error. The released APK had also joined Arc-Mw Mod v160 / Wave-Defense over IPv4 and left without starting a match.

The IPv6 fixture used a real unlisted desktop4.7 host and external test instrumentation, never shipped in the app. No gameplay, progress, permissions or save-state seeding was used. Emulator CELLULAR is not a physical carrier connection. An actual public Internet IPv6 route is unavailable on this machine. Earlier attempts to route Arc's changing public endpoint through the local relay were incomplete (timeouts/stale endpoints/404); these are not IPv6 room-join passes.

The exact screenshot error was reproduced under a disclosed controlled empty-response fixture. It was not naturally reproduced on Arc's phone/network. The missing HTTP address-family forwarding is a real code issue, but the cause of Arc's empty result remains unproven. Do not describe this audit as a fix, claim all carriers pass, or create/publish a guessed correction.

The supplied read-only log collector was run successfully against this exact APK: it captured version, IPv6 endpoint, native connection failure and network transport. It changes no app data/network settings. Capture from the affected phone is still needed to distinguish empty server replies from loss of a valid result.

See VERIFICATION.json, android-checks.jsonl, verified-ipv6-private-room.png, verified-ipv6-chat.json and controlled-empty-details.png. Prior releases, source archives and emulator data remain retained.
