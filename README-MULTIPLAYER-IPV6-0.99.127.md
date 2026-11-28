# Multiplayer IPv6 support — 0.99.127

Local normal demo-ad test APK, code95000227. No uploads or update-feed changes.

The exact error5 / Address family not supported was reproduced in the installed125 APK using an IPv6 join. Stock Emscripten SOCKFS rejected AF_INET6 before the Android bridge could connect. The Android adapter already uses real TCP sockets; IPv6 sockaddr conversion was already present.

The multiplayer loader now accepts IPv4 and IPv6 and brackets IPv6 literals in connection URLs. The raw-TCP adapter removes only the matching URL brackets before giving Android its host. IPv4 URL construction, hostname resolution, Java socket implementation, deadlines/queues, signed lobby requests, Cronet HTTPS and native connection ordering/retry policy are retained. No global IPv4/IPv6 preference, DNS override, proxy, VPN, APN, permissions or firewall changes.

The web and native lobby lists now accept TCP IPv6-only rooms as well as IPv4/dual-stack rooms. Engine-version, capacity/password checks and Hide-empty semantics remain. Source templates and both channel build wrappers retain the IPv6 adaptation; tools/multiplayer_ipv6.py fails closed if the generated loader changes unexpectedly. Run that helper after a manual multiplayer native relink before direct Gradle builds.

The exact delivery APK passed focused Android room joins and returns over IPv4 and IPv6 on emulator Wi-Fi and emulated cellular. IPv6 chat received native echo. A QA-only external instrumentation TCP relay on Android ::1 connected to the real unlisted desktop host; it is not in the delivery APK. No seeded gameplay, real carrier, physical phone or public-opponent test is claimed. Socket checks also cover expanded and IPv4-mapped IPv6, hostnames, binary payloads and close cleanup. Lobby matrices retain full/version/unsupported-transport restrictions. An unavailable IPv6 endpoint returns using the existing generic native handshake timeout (~10s); this patch does not rewrite retry/error policy.

Initial observer fixture errors (unexported helper/wrong chat element and a radio-transition observation) are retained and disclosed in verification records; they were corrected separately from product code. Prior125 APK/source and the126 Play AAB remain preserved. The126 AAB predates this fix. User must approve the exact127 test build before publication. No new Play bundle or Console upload was performed.
