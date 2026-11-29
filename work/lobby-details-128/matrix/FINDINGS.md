# Connection-error hypotheses and controlled comparisons

Exact installed/published APK:0.99.128 /95000228, SHA-256 eb1d0a512b9cefb3ee28f8da743d2c18833604f190f2ddb5bef510c87591e437. Ten controlled native-engine cases completed. No product code or release changes.

| Case | Observed outcome |
| --- | --- |
| Two valid TCP endpoints | Private native room accepted |
| One empty reply plus valid IPv4 endpoint | Private native room accepted |
| One empty reply plus valid IPv6 endpoint | Private native room accepted via external ::1 relay |
| Duplicate bridge completions | Duplicates returned false; native room accepted |
| Reversed completion order | Native room accepted |
| GNS-only endpoints | Exact No supported connection details |
| TCP entries with blank host | Exact No supported connection details |
| Unknown connection method | RESPONSE_PARSE_ERROR |
| HTTP404 GAME_NOT_FOUND | [ip4]/[ip6] Error: Returned Error |
| HTTP406 HOST_DISALLOWED_JOIN_SOURCE | [ip4]/[ip6] Error: Returned Error |

Earlier controlled empty-connection-array test produced the exact screenshot error before any game socket opened. Native private IPv4/IPv6 room joins and IPv6 chat passed; emulator Wi-Fi/validated CELLULAR were checked. These remain disclosed local relay tests, not physical carrier/public Internet IPv6 proof. Fixtures replaced only the runtime lobby replies, used empty tokens for the owned unlisted private host, and made no public gameplay connection. The private host and observer were stopped afterward.

A separate real API comparison from the owned VPS IPv4 source returned HTTP406 HOST_DISALLOWED_JOIN_SOURCE for Arc-Mw Mod v160 / Wave-Defense, while EMAG FFA returned HTTP200 and a valid tcp:ip4 host. The real error proves room-specific source-network restrictions exist. The controlled APK comparison shows this denial is not the exact screenshot message. It must not be claimed as Arc's proven cause.

The best-supported remaining hypothesis is the dropped IPv4/IPv6 choice in the HTTPS layer. The native lobby intentionally requests both families. Desktop curl honors protocol() with CURLOPT_IPRESOLVE_V4/V6; the Emscripten fetch adapter and Android bridge do not carry that choice through. If both nominal lookups take IPv6, no independent IPv4 lookup occurs for an IPv4-only room. The native join logic accepts one empty result plus a usable result, so preserving that independent lookup matters. Arc's actual response/family is still unavailable; this is an evidence-based diagnosis candidate, not proof of his network behavior.

Exact-message alternatives are an empty supported endpoint list, GNS-only data, or a blank host. Actual Wave listings advertise tcp:ip4 and returned valid hosts over the tested local IPv4 path, making an empty per-network result the strongest fit. Mod downloads, game simulation, TCP port refusal and normal stale-room404 occur in different paths or produce different messages. The duplicate-completion hypothesis was not supported by the new tests and is downgraded.

Primary references:
- https://github.com/Warzone2100/warzone2100/blob/4.7.0/src/urlrequest_curl.cpp
- https://github.com/Warzone2100/warzone2100/blob/4.7.0/src/urlrequest_emscripten.cpp
- https://github.com/Warzone2100/warzone2100/blob/4.7.0/lib/netplay/netlobby.cpp
- https://github.com/Warzone2100/warzone2100/pull/4870

No exact upstream bug report for this message was found in the issue search. Existing read-only phone log collector was itself verified. Do not label this issue fixed without observing the affected reply or verifying a targeted correction.
