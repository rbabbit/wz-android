# Warzone 2100 Android 0.99.144

Version code: 95000244. Local test APK and signed Google Play AAB only; nothing published.

Implemented: reachable nontechnical loading-failure Home action; native-confirmed Quick restoration and per-session command identities; Campaign VTOL bridge; renderer termination recovery; Quick saves, Maze progress and typed permanent map records in cloud backup, preserving newly supported local data when importing old backups; blueprint recovery failure propagation; custom blueprint-name protection and translated construction canvas labels; identity-based machinegun/flamer cyborg art and valid VTOL factory image; save selection reconciliation; Hub match membership by object identity; spectator wheel power/flags/Base/Stop hiding.

Native engines and external game data were not rebuilt or modified. Vanilla UI remains excluded. Command Wheel default and explicit UI preferences retained.

Focused verification and its limits are recorded in work/audit-fixes-144/VERIFICATION.json. A 15-second Quick restore confirmation failed on the slow emulator; the corrected build waits on native proof with a 60-second bound and a matching outer loading bound. Earlier r1/r2/r3 artifacts are retained and superseded by r4.

Use the r4 AAB for Play upload. Full mission/wave campaigns, a live multiplayer renderer failure, a live cloud-account transfer and exhaustive translations are not certified. The formerly circled native spectator icon was not identified or changed; the known HTML spectator controls are hidden.

Source delta baseline: app commit 9c647cf6a48c6d7b49faeb223f0e08add2dec57e. Existing complete source archives and saves are retained. The accompanying delta is not a complete source archive.

Focused exact-r4 runtime results: Campaign Alpha CAM_1A and Towers Greenhaven both cleared their loading covers into visible battlefields. Towers native countdown advanced with rewards ready and camera settled. Quick native save restoration and the first post-load command passed; actual Main and idle Multiplayer renderer termination recovery passed. See the verification JSON for earlier isolated backup and failure-presentation checks and limits.
