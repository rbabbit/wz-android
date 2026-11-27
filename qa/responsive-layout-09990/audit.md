# 0.99.89 responsive screen audit — before edits

Audit captured the installed app in this run, before app/source edits. Native Android screenshots and fresh UI hierarchies were used; no seeded gameplay or external account actions.

Viewports: 2400x1080 at440dpi (phone aspect ratio / denser controls),1280x720 at320dpi (small landscape phone),2048x1536 at240dpi (4:3 tablet). Actual screenshot and root bounds were checked after profile changes. The physical phone density is unverified; these cover a useful range.

## Steps and findings

1. **Home baseline — needs layout correction.** Navigation is visible; preserve accepted Home. [Current capture](audit-01-phone-home.png).
2. **Towers / Survival / FFA / Challenge / Quick — needs layout correction.** Fixed coordinate slots force cards to bottom edge and amplify control height; small text/details clip or ellipsize. [Current capture](audit-02-phone-towers.png).
3. **Campaign / Maze — needs layout correction.** Fixed picture/dossier split, rigid text placement and no bottom breathing room; Maze actions fall below initial small-phone view. [Current capture](audit-19-small-maze.png).
4. **Mission list — needs layout correction.** Selected mission text is scattered over a tall panel; rows and start control tied to scaled coordinates. [Current capture](audit-10-phone-missions.png).
5. **Rewards — needs layout correction.** Oversized list thumbnails and text; huge preview panel; page-sized paper masks bottom rail. [Current capture](audit-03-phone-rewards.png).
6. **Maps — needs layout correction.** Filter label ellipsizes, attribution clips at bottom, tiny preview sits in a large fixed slot. [Current capture](audit-06-phone-maps.png).
7. **Guide — needs layout correction.** Large decorative research image occupies nearly all phone content; useful research entries start below the fold. [Current capture](audit-08-phone-guide.png).
8. **Hub — needs layout correction.** Oversized stacked controls leave only one to two visible match rows. [Current capture](audit-12-phone-hub.png).
9. **Multiplayer — needs layout correction.** Fixed decorative aside consumes width; Hide empty wraps; controls/list crowd the panel. [Current capture](audit-11-phone-multiplayer.png).
10. **About — needs layout correction.** Rigid three-column positions leave little edge spacing and large gaps. [Current capture](audit-13-phone-about.png).
11. **Saved Games / Play Games — needs layout correction.** Empty states stretch one paper frame over nearly the whole display. [Current capture](audit-27-tablet-play-games.png).
12. **Smaller phone — needs layout correction.** Narrow right column cuts description; difficulty ellipsizes; Maze actions require scrolling. [Current capture](audit-18-small-towers.png).
13. **Tablet — needs layout correction.** Controls become tall slabs while labels remain small; excessive internal gaps and full-height paper. [Current capture](audit-21-tablet-towers.png).

## Root causes

- WarTableScene applies sx=viewportWidth/1672 and sy=viewportHeight/canonicalHeight to nearly every rectangle. These are independent scales, not responsive flow.
- Text size follows a different rule while some inner child rows retain native dp sizes. This mismatch causes small text inside tall controls on tablets and cramped copy on phones.
- Content paper ends at the viewport bottom with no consistent gutter. Desk material uses center-cover cropping, cutting its lower metal rail on wide displays.
- Fixed individual text slots replace natural wrapping/measurement. Some semantic groups were also split apart when views were reparented into coordinate slots.

## Required corrections before delivery

1. Replace the coordinate engine with native measured columns, wrapping rows, scrollable text/list sections and fixed-size primary actions. No independent x/y page scaling.
2. Use consistent dp spacing, sp text and48dp action targets. Change column proportions for compact screens and reflow vertically at genuinely narrow widths.
3. Bound the content block on tablets; do not enlarge every button to consume height. Preserve the desk frame via fixed edge bands and keep content above the bottom rail.
4. Restore semantic page groups and readable Maps filters/attribution; retain real previews, selection, progress, locks, saves and networking.
5. Keep Guide/Hub/About/updates on Home only. Add no header Back control; test Android Back/keyboard returns.
6. Keep the accepted Home artwork and layout. Check phone, small phone and tablet visually before packaging.

## Evidence limits

These are emulator captures, not a physical-device accessibility or gameplay certification. Screenshots show proportions, clipping and spacing; interaction checks and the exact delivery APK still need verification after fixes. Native engine/HUD, account services and full matches are outside the layout change. The known dark emulator terrain is not part of this repair.
