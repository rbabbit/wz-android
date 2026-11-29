# Shared language support — local 0.99.133

The user authorized implementation for all Warzone languages and modes, a local signed APK for their French tester, and only small checks. No publication, Play bundle, native relink, broad gameplay suite or extended emulator recovery is authorized.

## Implementation

- The shared offline catalog loader imports all 41 retained Warzone PO catalogs plus available Guide-domain translations. Core Android-only mode/navigation labels have supplemental entries across the same catalog set, not just French. Untranslated/fuzzy upstream entries and app-specific text without an entry retain English fallback. This is not a claim that every custom sentence has a complete translation.
- Android UI setters and shared rendering helpers use `GameLanguage`. All local game HTML launchers, their host pages, Multiplayer browser/room/game, Guide and Hub/replay load the same `language.js` display service. Native catalog names/IDs, commands, saves, input values, native unit names and protected player/chat/map content are not rewritten.
- A shared Android language preference and local HTML storage propagate the native saved choice. Existing offline startup configuration rewrites now retain/import language and apply the common choice. Native language IDs are mapped separately from PO filenames. Automatic retains an empty native language choice so Warzone performs its own LANG/gettext selection. Native saves to the configuration are observed; an unsaved native-menu language change is not independently exposed by these retained engines.
- Input placeholders, tooltip/ARIA labels, select-group labels and changing text nodes use the display layer. Documents receive language/direction metadata. Existing Android font fallback supports non-Latin scripts.
- Non-English Home labels render native text over only the original lettering regions. Original artwork/icons, controls, hit areas and mode destinations remain. Brand artwork and embedded narrative copy are retained. Earlier candidates left small English lettering remnants and broke long German words. The delivery candidate extends the lettering regions and shrinks labels to keep words intact.
- No WASM, native engine JavaScript, game-data payload or external-data manifest is changed. No data upload is required. Previous APKs/source, saves and prepared states are retained.

## Bounded checks and limits

`work/language-133/component-checks.json` records focused checks for all 41 catalogs, 36 explicit native language mappings present in the retained native source, core labels, French/German/Chinese mappings, config sections and unrelated settings, saved-language changes, Automatic, whitespace and unmodified example native/user names. A reset-to-Automatic failure was found and repaired before the later candidates.

Compilation and retained-certificate verification are recorded in `work/language-133/DELIVERY.json`. The ordinary release WebView does not expose a DevTools socket; the attempted CDP fixture stopped at discovery and did not execute its temporary HTML fixture. This is a test setup limitation, not a game failure.

Real APK checks used only owned emulator-5562, temporarily setting the app's Android locale to French without changing the PC/device-wide language. The exact delivery r6 APK hash matched the installed APK. French Home/Settings and Back return, plus German Home, showed translated controls. Original UI and Command Wheel labels were checked in French. Transient null accessibility roots during app startup settled within the bounded observation loop. The original empty per-app locale list was restored afterward, and the app was stopped. No gameplay/save/production/network state was seeded. Screenshots and XML are under `work/language-133`.

The French Guide screenshot showed translated matching labels and English fallback for custom text. It was captured during loading; it is not evidence of completed artwork/layout verification. Existing custom prose, translated typography/layout across every language, every mode's runtime behavior, audible narration and native-speaker accuracy remain unverified. This is a user-test build, not a claim of complete linguistic or gameplay verification.

The source fallback is `work/language-133/initial-source-fallback.zip`. The exact delivery and complete-source records are beside it. APK publication still requires approval of the exact user-tested build.
