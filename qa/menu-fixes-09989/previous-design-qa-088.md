# 0.99.88 design QA

final result: passed

This is the visual/menu design gate, with functional test limits stated below. It is not a claim that all gameplay, external services or all final-candidate permutations passed.

Exact visual targets: all fifteen original approved PNGs in qa/war-table-09985/approved. Full reference sheets and real screenshots were opened for comparison. Accepted Home was preserved: final8-delivery-home.png and before-home.png are pixel-identical at2400×1080 (home-preservation.json).

Corrected P1/P2 findings: wrong cut-out stencil replaced with condensed headings; generic hex plaques replaced with rectangular cream/orange reference materials; printed page titles/Back and original Campaign/Maze illustrations retained; duplicated background props removed using clean underlying desk; small detail copy increased; Guide research heading crop corrected and native reader backing made transparent; Settings adapter text given readable ink; short canonical rows no longer enlarged into their neighbours; dynamic Campaign/Maze text placed in wrapping native readers; Campaign download has its full48dp visible target; compact nested vertical scroll ownership fixed after a real unreachable-action failure. The final scroll-fix screenshot shows Continue and Select Mission, and Select Mission/Start/briefing/live2x/Back were exercised on the exact delivery.

Visual comparison evidence: delivery6-* covers all requested main/nested screens with the stable shared appearance. final8-* covers retained Home/saves, Campaign, compact Maze actions, mission selector and actual Maze game/return. The final candidate changes only nested menu touch interception from the broadly exercised candidate7. No new illustration/layout guesses were introduced in that last fix.

Remaining visual differences: live maps use actual selected geometry with a sepia menu treatment, not the illustrative battlefield art in the mocks; live room/match/save data and available map counts differ from example mock values. Native containers scroll on smaller phones and preserve image aspect. The game HUDs remain their existing interface.

Functional limits: replay playback was not verified. Full matches, every variant, all15 mission completions, account authentication and commerce were not verified. Earlier tablet captures are retained; a complete final-candidate8 tablet/all-screen repeat was not completed before the3-hour limit. The failed final fast Campaign assertion was a readiness timing fixture; the actual Campaign ready controls were inspected afterward. No all-fixed/fully-tested claim is made. RUNTIME.json distinguishes exact-delivery observations from prior candidate checks.

Environment was restored, old saves retained, prior APK/source releases preserved, and nothing published.
