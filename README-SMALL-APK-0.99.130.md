# Warzone 2100 Android 0.99.130 — small direct installer, full Play bundle

The direct VPS/SourceForge installer is287,381,144 bytes (about287 MB). Its first launch offers a665 MiB game-data download. The Google Play AAB is721,500,364 bytes compressed and contains all game data, using the existing install-time `warzone_data` Play Asset Delivery pack. Google Play does not use the external startup downloader.

The direct APK keeps browser JavaScript and WebAssembly engines in the signed package. The nine original `.data` files are delivered separately, pinned by their byte lengths and SHA256 values in the signed APK's `direct-game-data.json`. Native engine/gameplay assets match the approved129 version. Direct APKs compress their WebAssembly files; Play retains its existing packaging rules. Home artwork, modes and layout were not redesigned.

Data downloads run only after the user selects Download/Resume on the startup screen. It displays progress, supports pause/restart and HTTPS byte-range resume, verifies each complete file before atomic activation, checks available storage and retains partial progress on failures. A modified cache file is rejected and repaired before Home. Verified files are private app data, survive APK updates and allow offline modes to start without another download. Unchanged hash-named files are reusable by future releases. No shared-storage permission is needed.

The data-only files are live at immutable hash-named VPS URLs, with the same files mirrored under SourceForge `game-data/v1`. VPS server SHA256 values, SourceForge transfer checksums and actual VPS range responses were checked. Existing APKs, the public update feed and SourceForge default installer were not replaced. Publication of this new installer requires the user's approval of this exact tested build, as required by the project publication workflow.

## Signing and builds

- VersionName0.99.130 / versionCode95000230 / appId`com.rbabbit.warzonetowers.lab`.
- Small APK retains the direct APK certificateSHA256`4499efe00477c7c724c06a1dd96f935864548665c13ab5e2bd0a9c0f83f7cb15`, so existing direct installations can update in place. A private copy of that key was protected with the user-supplied password; the original key was preserved. Neither key nor password is included in source.
- Play AAB retains the usual upload certificateSHA256`d169ef74377cf79554407b0d538473d0760326c0c6b39428a4b6672e741a44de`, live Play ads, the Play updater and install-time asset delivery. It was not uploaded to Play Console.
- Small APK SHA256`6c85fbb7396224393a23090585d768b9a008abb3688e4546643646601b193c40`.
- Play AAB SHA256`780341f916a8bb93e262181ac365bcc2bbaf242f71b097f4d87baca9755c4fba`.
- `tools/prepare-direct-data.py` generates the manifest/payload staging links. `tools/build-normal-apk.py --small` enables direct downloads. Omitting `--small` retains the complete direct APK option. `tools/build-play-release.py` explicitly disables direct downloads and retains full PAD. Normal test-ad configuration remains the same as the approved129 direct APK.

## Observed verification

The exact small APK installed over129 without clearing app data; its installed hash matches the delivered file. The owned5562 emulator was used;5558 and5560 were not touched.

1. A first run showed the themed data screen, with all nine payloads absent from the APK.
2. A real download was paused during a partial file. The app was stopped and restarted. The partial bytes remained, and the next request used actualHTTP206 with a nonzero range offset.
3. All nine files,696,961,614 bytes total, completed native SHA256 verification before Home appeared.
4. A cold start with Wi-Fi and emulator mobile data disabled opened the cached Home without a download gate. A Quick Game battle rendered offline. Maze Escort loaded its world and mission intro offline from the separate escort package. These are loading/rendering checks, not full-mode gameplay tests.
5. An external QA helper changed one byte and the timestamp of the downloaded MP cache only. Startup rejected it; repair downloaded/verified that file before returning to Home. No save/progression data was seeded or changed by this fixture.
6. The small APK entered the real Arc-Mw Mod v160 / Wave-Defense waiting room, received native acceptance and completed the room's map/mod download. It returned to the lobby. No Ready/start or public chat was sent.
7. APK signature and16 KiB zip alignment passed. Play bundle signature/PAD manifest passed; all2465 compared runtime/data assets match approved129, excluding compiler optimization profiles. The direct manifest is absent from the Play AAB, and all nine data files are included in its base/install-time modules.

UIAutomator returned a stale tree while the progress text was changing. The pause control was operated from a fresh screenshot, and saved partial bytes plus HTTP206 established actual pause/resume. An older Quick Game report lookup did not expose that engine's report; direct screenshots established the rendered world. Neither observer limitation is counted as a product failure or a successful native-state assertion. An initial AAB size assertion assumed uncompressed APK size; full data/asset comparison confirmed the smaller compressed AAB is complete. No app change was needed for that check.

The129 multiplayer fix remains intact. Physical carrier/public IPv6 behavior remains subject to the limits in the129 verification record. This release did not repeat every long gameplay suite, submit to Google Play, or publish the small APK. See `work/direct-data-130/VERIFICATION.json`, payload/transfer records, startup logs and screenshots.
