# Android 0.99.128 lobby join: further audit and proposed correction

2026-11-29. Audit only. No product edits, rebuilt APK, publication or feed changes.

## What is established

- Arc reports the exact message `No supported connection details`, including in his Wave room, on 0.99.128.
- That message occurs before game TCP connection attempts. The native conversion found no usable connection and no recorded lobby error. Controlled exact-APK cases reproduced it with empty connection arrays, GNS-only entries and blank hosts.
- Real Arc Wave listings advertise TCP IPv4. A real IPv4 join to Arc Wave succeeded locally. This rules out a universal inability of this APK to join that room; it does not establish Arc's phone path.
- The native lobby requests IPv4 and IPv6 separately. Desktop curl honors the requested family. Emscripten fetch does not apply `protocol()`, and the JS/Android Cronet bridge does not carry it. Both nominal requests can therefore use the same family. This is a confirmed platform parity gap, and a plausible explanation of Arc's per-network empty result, not a captured diagnosis from his phone.
- A real owned-VPS request to Arc Wave returned HTTP406 `HOST_DISALLOWED_JOIN_SOURCE`; EMAJ accepted the same source. However, the controlled released APK shows `Returned Error` for that denial, not Arc's screenshot message. Do not equate these causes.
- The fetch error callback discards HTTP error bodies and sends non-2xx results to the transport-failure handler. Existing native parsing of host restrictions, expired rooms and verification challenges therefore loses the useful response.
- Ten controlled native cases are recorded in `../matrix/FINDINGS.md`. One empty response plus one usable IPv4 or IPv6 response joined successfully. Duplicate and reversed bridge completions did not reproduce this error.

## Further constraints found

1. Native `RequestJoinDetails` creates its attestation before cloning the primary family requests. A later deliberate retry must invoke native request construction again; Java must not replay a saved signed POST.
2. `GameJoinDetails.connections` and `joinTokens` are parallel vectors. The converter rejects unequal lengths, and preserves each endpoint/token pair. A retry must use its own returned pairs, never an earlier token or a synthetic endpoint from the public listing.
3. The currently exposed Cronet builder selects an Android Network, but offers no public request-level address-family/custom-DNS hook. Chromium's experimental resolver rules are test facilities; hardcoded mappings are unsuitable for production here.
4. Android `Network.getAllByName` and `Network.getSocketFactory` provide a network-scoped resolver and sockets. OkHttp's public `Dns` and `socketFactory` APIs can use them while keeping the original hostname, SNI, certificate validation and HTTPS URL.
5. Existing Android lobby jobs have a 20-second deadline, size limits and ticket-based cancellation/one-time delivery. An alternate path must share those protections. Blocking DNS cannot run on the one-thread Cronet callback executor, because it would block cancellation and deadlines.
6. Keep separate connection pools per network/family; a derived OkHttp client otherwise shares its parent's pool. Network loss must retire that pool and pending calls. Default system DNS plus a socket bound to another network is not sufficient.

## Recommended implementation, in order

### A. Preserve HTTP responses first

In the isolated MP native source `src/urlrequest_emscripten.cpp`, distinguish an actual completed HTTP response from DNS/TLS/disconnect/cancellation failure. For a completed HTTP response, including non-2xx, copy its response bytes and call the existing HTTP response handler. Keep true transport failures and canceled requests on the existing failure path.

Use a shared completion helper so success and HTTP-error branches enforce the same memory limits, headers, active-request cleanup and exactly-once callback. Preserve the existing cancellation workaround around `emscripten_fetch_close`. Status alone is insufficient when a transfer ended partway through a body; do not classify an incomplete response as a valid empty result.

This restores existing native HTTP406/404/CAPTCHA handling. It does not override the host's restrictions and does not itself fix an empty HTTP200 reply.

### B. Add a narrowly triggered family-aware fallback

Keep current Cronet traffic as the primary path. Trigger fallback only after the current join's primary requests have completed with successfully parsed, genuinely empty connection arrays and no errors. Do not trigger on nonempty-but-unsupported data, malformed JSON, mismatched token vectors, host denial, CAPTCHA, canceled join or a game TCP failure.

Have the native join screen own a one-shot fallback flag and generation. Invoke fresh native `RequestJoinDetails` construction for the same room UUID, player identity and spectator choice, with explicit IPv4/IPv6 transport metadata. Carry that private metadata through the worker/main JS bridge and Android interface; do not send internal routing hints as public HTTP headers. An omitted hint retains the current Cronet path.

Use a vetted HTTPS client with a public custom DNS API for this fallback only. Resolve the official lobby hostname on the captured active Android Network, filter to the requested address family, and create sockets on that same Network. Keep platform TLS trust and hostname checks; retain the official-host allowlist, native no-proxy/no-redirect intent, request/response limits and cancellation registry. The original HTTPS hostname stays intact; no literal-IP URL rewriting or pinned server addresses.

An unavailable family fails clearly and promptly. Never silently substitute the other family while labelling the request IPv4/IPv6. Keep current Cronet behavior on IPv6-only/NAT64 networks if fallback cannot reach the requested family. Do not change APNs, device DNS, system IPv6 settings or global routing.

At most one additional family pair per user join. Give that pair a single bounded deadline (at most the existing 20-second request budget), cancel its sibling when the join ends, and suppress all late generations after Back/leave. No hidden transport retries or redirects of signed POSTs. Deliberate native policy handling must remain distinct from HTTP-library retries. Keep each returned endpoint with its own token and expected host identity.

If fallback still has no supported endpoint, show a specific diagnostic distinguishing empty reply, unsupported method and missing host. Record requested family, route category, network handle, status and counts; never log attestations, tokens or private keys.

### C. Do not broaden the patch

Keep 0.99.128's native TCP-open wait, existing socket-family fallback, room slots/chat UI and gameplay unchanged. Do not add a proxy, enable an unsupported backend without protocol verification, bypass host policy, retry other room UUIDs automatically or replace all Cronet requests.

## Focused acceptance evidence required for a future implementation

| Check | Required evidence |
| --- | --- |
| Existing working primary | Native room joins and chat; no alternate request dispatched |
| Empty primary, valid family fallback | Fresh native signed request; actual selected family; endpoint/token pair; native acceptance |
| Both families empty/unavailable | One bounded fallback only; clear final error; lobby remains usable |
| HTTP406 /404 / CAPTCHA | Original status/body reaches existing native handler; no fallback or policy bypass |
| Unsupported methods / blank host / malformed reply | Distinct diagnostic; no empty-response retry |
| Cancellation and reordered/late callbacks | No stale join, token mixing or duplicate delivery |
| Wi-Fi / emulated mobile / transition | Existing paths retained; cancel on network loss; return/input restored |
| DNS64/NAT64 and unavailable family | Resolver/socket use same network; no global IPv4 forcing; bounded failure |
| Exact delivery APK | Installed artifact hash recorded; native join/chat on owned5562 |
| Arc / public IPv6 carrier | Still requires actual affected-phone or equivalent routed-network evidence |

Existing ::1 IPv6 relays and emulator CELLULAR checks are useful fixtures, not public Internet IPv6 or real carrier proof. Do not call this fixed from a desktop DNS test or a successful build. Deliver a future exact APK for user testing before any publication, as required by project instructions.

## Primary references checked

- https://github.com/Warzone2100/warzone2100/blob/4.7.0/lib/netplay/netlobby.cpp
- https://github.com/Warzone2100/warzone2100/blob/4.7.0/src/urlrequest_emscripten.cpp
- https://github.com/Warzone2100/warzone2100/blob/4.7.0/src/urlrequest_curl.cpp
- https://developer.android.com/develop/connectivity/cronet/reference/org/chromium/net/UrlRequest.Builder
- https://developer.android.com/reference/android/net/Network
- https://raw.githubusercontent.com/square/okhttp/parent-4.12.0/okhttp/src/main/kotlin/okhttp3/Dns.kt
- https://raw.githubusercontent.com/square/okhttp/parent-4.12.0/okhttp/src/main/kotlin/okhttp3/OkHttpClient.kt

The pinned OkHttp source establishes API feasibility, not selection or security approval of a dependency version. A production dependency must be selected and pinned against current support/security information at implementation time.
