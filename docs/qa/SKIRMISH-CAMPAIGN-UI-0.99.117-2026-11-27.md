# Campaign-style in-game UI for FFA, Maps and Challenge — 0.99.117

Documentation-only GitHub memory. App changes and APK/source artifacts remain local test deliveries; no app-code/APK/feed/Play publication is authorized by this record.

## Report, reproduction and cause

The user supplied FFA, downloaded Maps and Challenge screenshots showing the older six-action wheel and top-right Save/Menu buttons, and requested the accepted Campaign in-game UI for these three modes. The parchment game/map launchers remain launchers; this request concerns their battle interface.

The exact 0.99.116 APK reproduced the FFA mismatch: top-right Save/Menu, six main sectors with no integrated Menu, and the older separate side menu. The shared `command-wheel.js` and CSS restricted the Campaign seven/five-sector behavior and header cleanup to Campaign. Downloaded Maps battles use the FFA engine/launcher, so they share that path.

The stable authority for recognition is `__warzoneFfaConfig.mode`, either `ffa` or `challenge`. **Do not test `__warzoneFfa === true` after startup:** `warzone-ffa-hud.js` and `warzone-challenge-hud.js` replace that initial boolean with a controller object. The initial 0.99.117 diagnostic candidate made that mistake, remained in standard layout at runtime, and was corrected before delivery. Its failed candidate and logs are retained separately; no new-layout passing checks were claimed for it.

## Shared implementation

Campaign and these skirmish modes now use one `fullCommands()` layout policy and `data-cw-layout=full` styling. The main wheel has Menu, Build, Manufacture, Patrol, Units, All Combat and Research. Menu swaps another radial wheel into exactly the same footprint. Its base services are Save, Orders, Players, Music and Help; skirmish-only Rewards/Satellite remain included when their original controls exist and are exposed. Geometry and whole-wedge hit regions adapt to the service count. This retains mode-specific functionality instead of silently dropping it. No Return-to-main-menu sector is added.

The center control and Android Back return from the menu wheel to the normal wheel. Top-right Save/Menu buttons disappear. The match label uses the Campaign placement. Existing shared panel chrome retains the small borderless chevron and excludes redundant Menu buttons. Existing native control handlers, eligibility, saves, bot/map settings, selections and gameplay remain authoritative. Native engines are not rebuilt.

Sources: `warzone/ui/command-wheel.js`, `command-wheel.css`, version metadata, and the two launcher compatibility changes below.

## Software-renderer parity

The owned temporary emulator uses Google SwiftShader. Its previously diagnosed compressed-terrain-array failure also affects FFA/Maps/Challenge. Rather than repeat renderer recovery, the existing narrow Campaign startup fallback is copied into `index-ffa.html` and `index-challenge.html`; Maps uses the FFA entry point. It detects SwiftShader and writes `textureCompression=0` while recreating native config, with the same `blockNightGraphicsCompatibility` observation as Campaign. If renderer detection does not identify SwiftShader, the native compression choice is retained. Original native engine/map/media bytes are retained. See the renderer runbook for the earlier diagnosis.

## Focused fixture and checks

Use owned emulator5562 temporary userdata, never 5558/5560. Normal FFA EMAG, actual downloaded `a_maze`, and a normal Challenge launch use the exact delivery APK. No units, research or buildings are seeded. The downloaded map requires a disclosed temporary daily-access fixture in this isolated test app; preserve and restore only its original `maps.<id>.adDay` key. Do not change currency, purchases, wins or progression. Keep the downloaded public map for future fixture reuse. External observer/helper code is excluded from the APK.

For every mode, verify native readiness/config, seven main actions, hidden header actions, same-position secondary wheel and both close/Back returns, native Build → close → Build directly, native constructor IDs, Research, Manufacture, Orders, Players, Music, Help, discreet panel headers, native Save completion and restored input. Check compact geometry and actual screenshots; verify normal Android Back/Return to the proper launcher. Run a focused Campaign regression because its shared layout policy changed.

Save is automatic native F7/archive persistence, **not a save-name dialog**. Observe `WarzoneSavedGames.report().phase === 'saved'`, persistence completion, and resumed native input. An early helper incorrectly pressed Back after Save and opened the normal Return confirmation; the save itself succeeded. Cancel that confirmation, correct the helper and continue remaining checks without repeating passing panels.

The WebView's CSS viewport does not equal physical pixel width and can remain above 1000 CSS pixels on a 1280-pixel emulator. Wait for the observed viewport aspect ratio after `wm size`, then use current DOM/native bounds; do not assume a fixed CSS-width threshold. Physical screenshot and menu/main-wheel rectangle equality establish compact behavior.

Task start 19:28:48 UTC, one-hour ceiling 20:28:48 UTC on 27 November 2026, including setup and recovery. Stop as soon as the relevant checks pass. No full mission, long production, all-map/bot suite or purchase flow is part of this UI port. Record exact passed checks and any remaining limits with the frozen delivery.

## Completed verification

Runtime checks and actual screenshot inspection stopped at **20:02:23 UTC**, before the one-hour ceiling. The app/observer was stopped after normal returns and fixture restoration. No further runtime work was run merely to fill the allowance.

- FFA EMAG, downloaded `a_maze` and Challenge `DA-firefight1x1b` all passed the seven-action main wheel, clean header, same-footprint secondary menu, center and Android Back returns, and supported-service availability checks. Challenge retained its Rewards sector, Dumbot25a/two-player/VTOL launch configuration.
- Every mode passed direct Build → close → Build without intervening pages, native constructor-group checks, Research, Manufacture, Orders, Players, Music and Help opening/closing, and the small borderless 14px chevron in a usable target with no redundant Menu button.
- Every mode completed native Save and resumed input. Saved state/persistence IDs are in `checks.jsonl`; these three prepared saves can be reused in later focused testing. No full save-load roundtrip is claimed for the three new skirmish saves.
- Every mode passed same-footprint compact menus at physical 1280 × 720, plus wide 2400 × 1080 screenshots and normal Android Back/Return to its proper launcher.
- Campaign's retained Alpha checkpoint loaded on the same APK. Its seven main/five menu sectors, geometry, clean header, menu return, Build opening and normal Home return passed the focused shared-layout regression.
- Native observations confirmed SwiftShader, `textureCompression=0` and the compatibility flag in all three requested modes. Actual screenshots show textured terrain. Physical hardware graphics were not newly tested.
- `a_maze` was actually downloaded and installed from the normal catalog, ID `download-cb651b59e909e850d6a4f52cdba0c7f4754569d79a95e8e530f8da8baacdb1b4`, level `FFA-cb651b59e909-T1`, 4 players, 64 × 125, by djoe, CC0-1.0. Its temporary isolated daily-access key was restored and the gated launch state observed again; no purchase or currency change was performed. Preserve this installed public map for the next test.

These are focused UI/native-control checks, not full missions, all maps/bots, production/movement/steering re-certification, purchase flows or every other mode. Native engine bytes and underlying gameplay/permission handlers are retained. Curated evidence and artifact hashes accompany the full source and frozen delivery.


## Frozen delivery hashes

- APK: `Warzone-2100-Android-0.99.117-Skirmish-Campaign-UI-Test.apk`; SHA-256 `ffe5d4537024eb65e7c23f3f33ecaa69b52a14d7c176f4b21dfe04672a6c2317`.
- Complete matching source: `Warzone-2100-Android-0.99.117-Skirmish-Campaign-UI-Source.zip`; SHA-256 `59e3ae2f9ceec1291f83f333b27dd0f0173e98b3d6df86977604f29c5e3d1365`; 3,508,594,490 bytes.
- Normal demo-ad compilation and retained signing identity passed. Exact installed APK checked. Complete-source overlay hashes verified. Exactly the four intended wheel/CSS/FFA/Challenge launcher product assets changed versus 0.99.116; native engine and media assets are retained. Android's generated DEX profile is excluded from that product-asset comparison.
- Only documentation was uploaded. Artifact names identify preserved local test deliveries; no APK/source binary/app-code/feed/Play publication.
