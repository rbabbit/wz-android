# Approved all-screen implementation

Baseline .87 reproduced before source edits: Home, Campaign, Towers, Survival, Quick Game, Maze and mission list, FFA, Challenge, Maps, Multiplayer, Guide, Hub, About, Saves, Rewards, Settings and Play Games. See before-*.png/XML. Original .87 APK/source preserved. Challenge start label is PLAY CHALLENGE; initial fixture expected START CHALLENGE, diagnosed from actual screen.

## Findings
- Wrong Black Ops stencil font versus approved condensed headings.
- Repeated hex plaques versus approved rectangular paper/metal controls.
- Shared fixed scene positions ignore compact phone and tablet usable bounds.
- Flat reader backgrounds and missing paper/metal framing.
- Source artwork for headers, campaign/maze illustrations and footer not retained.
- Existing live content, selection, locks, downloads, saves, wallet and networking must stay functional.

## Scope
14 subpage mocks map by filename to Campaign, Towers, Survival, Quick Game, Maze, FFA, Challenge, Maps, Multiplayer, Guide, Hub, About, Saves and Rewards. Source PNGs are exact approved reference atlases. Home .87 appearance/layout retained. User separately approved shared styling with current layouts for Settings, Play Games and music setup. Nested mission lists/readers/dialogs inherit the approved shared materials. Gameplay HUD/engine policy remains intact; verify relevant launch/save/resume/return journeys.

## Delivery gate
Compare real screenshots against references, fix P0/P1/P2 drift, retest failed affected paths and then verify the exact signed normal APK on owned5562. Phone, compact phone and tablet coverage, repeated Back/keyboard returns and early game starts. Preserve saved states and releases; no publication. Aim <=7200 emulator testing seconds, absolute limit10800. Do not call timing or unverified gameplay checks passed without evidence.
