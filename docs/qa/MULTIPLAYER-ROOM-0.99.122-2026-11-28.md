# Multiplayer waiting room — local test delivery

The user's final layout and five-original-art selection were implemented without
changing Home or the other modes. The final APK was installed and hashed on the
real owned Android emulator, then exercised against an isolated, unlisted stock
desktop Warzone4.7 host. No public room was joined or messaged.

Observed checks cover host-confirmed team and position changes; native Ready and
Unready; typed chat and native transcript echo; keyboard Send; Send while the
keyboard is visible; draft retention and keyboard/Chat returns; native Quick Chat
and all three preset categories; actual map preview and read-only host options;
roster collapse; native spectator/play changes; malformed request rejection;
normal and compact phone layouts; direct touch scrolling; three leave/rejoin
cycles, Stay/Return, input restoration and non-repeating background selection;
and actual host-locked teams/positions and restricted free chat.

The console listener required an additional native presentation hook: stock
Quick Chat reaches the room through the console listener rather than the typed
chat function. The transcript now observes that same accepted native message
path, for both local and received console messages. It does not synthesize chat
echoes or replace the Quick Chat protocol with plain text.

## Fixture and preservation

The original owned5562 userdata files and the121 APK/source were retained. The
original6GB test disk could not install the large new APK. A separate12GB
`Warzone_MP122_QA` AVD was prepared on the same owned5562 port; no5558 or5560
session/data was used. The fresh disk's old WebView134 could not run the existing
SharedArrayBuffer engine. The retained compatible WebView159 fixture was
installed there. Test setup failures were kept separate from product failures.

An external signed instrumentation observer inspected the installed release
WebView and actual native JSON. It is not part of the app. Private-host joining
was bootstrapped through the existing join API and its normal native landing
transition; visible room actions used real taps, Android selectors and the real
keyboard. Three Cobra bots filled the private room. No gameplay units, saves or
progress were seeded. Long-name and blind-presentation checks used explicitly
temporary UI-only snapshots, restored in the same evaluation; they do not claim
to be network blind-room tests.

The Windows stock host does not support its stdin command interface. Permission
tests therefore used a restarted host with actual locked settings and
`--host-chat-config=quickchat`, rather than claiming ignored stdin commands had
changed policy. Initial helper failures included a hidden native landing and a
transient keyboard resize; the final checks used the actual visible screen and
measured WebView position. The original time ceiling and the15min extension were
stopped/reported as incomplete; the user subsequently explicitly authorized
finishing the work. No claim is made that delivery completed inside the original
one-hour allowance.

## Evidence and limits

`work/mp-room-122/VERIFICATION.json` contains only checks on the exact delivery
APK, with the latest result for each check. Historical attempts remain in the
full check log; the final record identifies corrected fixture-only failures.
APK assets and room source are matched by hashes; Home/offline assets and Java
sources are compared against the complete121 fallback. Original art bytes and
the retained native099 link are verified separately.

Tests stopped after the relevant room journey. The app and private host were
stopped. The separate larger test disk is retained for future reuse; original
disks/saves/APKs/source archives remain preserved. Full public matchmaking,
large map/mod transfers, two physical human devices, long matches, audio from a
physical phone speaker and unrelated gameplay regressions were not tested.

The delivery remains local and awaits the user's test of this exact APK before
any upload or update-feed change.
