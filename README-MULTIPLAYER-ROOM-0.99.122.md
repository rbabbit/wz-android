# Multiplayer waiting room — 0.99.122

Local normal demo-ad test build. User testing and explicit approval of this exact
APK are required before APK/feed publication. No GitHub, VPS, SourceForge or Play
publication was performed for this build.

The waiting room uses the agreed full-height chat on the left, compact olive
controls and a collapsible roster on the right, and the existing wordmark. Five
original official Warzone artworks appear faintly behind the chat; a new room
visit selects another image without an immediate repeat. The image stays stable
while using the room. Credits and original-byte hashes are retained.

Chat reveals its composer at the top; Send and the keyboard Send action both use
native room chat. Drafts survive closing/reopening Chat and dismissing the
keyboard. The controls scroll to keep Send visible through the keyboard resize.
Quick Chat offers the native Requests, Notices and Reactions presets, including
when the host restricts free chat. Host-only typing remains labelled as such.
There is no permanent composer, global header/footer, or waiting-for-slots panel.

Team and Slot selectors use actual native requests and observed host confirmation.
They respect host locks, alliances, valid position targets, spectators and native
Ready/download restrictions. Moving positions may also change teams, matching
the stock game's position swap. The roster truncates long names and retains team
and status suffixes; long map names keep their capacity suffix. Ready is green
when the room is full and native rules permit it. Native confirmation determines
the selected state. Existing click feedback and sounds are retained.

Only the multiplayer room/assets, its native presentation bridge and the release
version changed. Home, Settings, game-mode artwork, offline runtimes, game data,
network protocol, saves and other native093/099 objects are retained.

See `docs/qa/MULTIPLAYER-ROOM-0.99.122-2026-11-28.md` and the final verification
record for the exact APK hash, native host evidence, fixture disclosures and
remaining test limits. Builds/scripts alone were not treated as gameplay proof.

## Rebuild

Retain the existing project build prerequisites and signing setup. The isolated
MP native rebuild is `work/mp-room-122/build-native.py`, run from the source root
under the retained WSL environment. It compiles only `multiint.cpp`, then uses
the native099 link with every other093/099 object retained. Its source includes
the room permission/action bridge and the stock console-to-room observation hook.
It preserves the frozen package index and the existing Android integrations.
The warm cache/bootstrap requirements of the retained native build recipes still
apply. `work/mp-room-122/build122.py` builds the normal demo-ad release APK with
the retained signer; it is not a Play/AAB or live-ad build. QA observer sources
are external instrumentation and are never compiled into the delivery app.
