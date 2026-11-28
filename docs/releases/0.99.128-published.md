# Warzone 2100 Android 0.99.128

- Multiplayer now supports IPv6 TCP joins, including IPv6-only lobby rooms, while retaining IPv4 and dual-stack rooms.
- Fixed premature TCP connection success: the native game now waits for Android to establish the connection before starting its handshake. Failed connections return to the existing native address fallback.
- Connection errors retain the Android cause and active network type instead of masking failures behind an initial-handshake timeout.
- All prior0.99.125 multiplayer UI, Slots, chat, browser Refresh/Hide empty, shared wheels, Maze/Crystal and settings changes are retained.

Version code: 95000228
APK SHA-256: eb1d0a512b9cefb3ee28f8da743d2c18833604f190f2ddb5bef510c87591e437

The user confirmed this exact128 test APK works, then explicitly authorized GitHub/VPS/SourceForge publication and a signed Google Play AAB. No further testing was requested or run for publication. Earlier emulator/private-host QA and its limits remain documented in the included127/128 records; this is not a claim of every carrier, region or device being tested.

The website/SourceForge APK is the unchanged user-approved normal demo-ad build. The separate Google Play AAB uses the retained publisher upload key, live ads and install-time Play Asset Delivery (warzone_data). Upload the AAB to Play Console; Google Play generates split packages. No Play Console submission was performed.

SourceForge provides the full matching complete-source ZIP. GitHub provides the same ZIP in three numbered binary parts; download all parts and Join-Source.ps1 together and run the script, or concatenate .001, .002, .003 in numeric order as binary data. Automatic GitHub source archives may contain existing Git LFS pointers. See SHA256SUMS.txt. Signing secrets are excluded. Historical delivery records describe their original local-only stages; this later explicit authorization permits publication.

Previous releases and saved states are retained.
