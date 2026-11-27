# Notification follow-up — 0.99.100

Status: partial verification. This is a local demo-ad test build, not an all-notifications pass. No publication, update-feed change, AAB or GitHub action.

## Fixes

- Maze/Quick persistent world-status text clears the Command Wheel launcher. The original UI retains its existing placement.
- Multiplayer native lobby feedback uses white text, black fill and a neutral outline. WarTable styling now respects the explicitly themed wt-notice text.
- Native victory/battle-ended reward receipts use monochrome panels, buttons and crystal icons. Reward transactions are unchanged.
- The command-centre-destroyed transition caption uses black and white. Start/loading artwork retains the approved design.
- Duel replay feedback uses the shared monochrome text/background instead of its amber exception. This last path is source-reviewed, not a real Duel end-state pass.

## Actual evidence and limits

| Path | Observed evidence | Limit |
| --- | --- | --- |
| Native info console | Real speed-increase command; screenshots05 and exact-candidate8 screenshot67 show the fitted black/white info message | Exact candidate8 screenshot67 also shows the real console-history view after Backquote; screenshot66 shows the active console before the toggle |
| Unit destruction | Native combat destroyed a prepared owned target; screenshot14-2 shows the real notice | Truck-loss event was recorded behind loading art; truck notice visibility is not passed |
| Research completion | Actual Medium Body - Cobra completion; screenshot23 | A full research tree was not replayed |
| Queue working/failure/retry | Real Assign queue transport deliberately failed; screenshots19/20, then actual successful retry ACK | Fault-injection fixture; screenshot21 does not itself show a success banner |
| Round transition | Real round-start packet observed | Screenshot22 missed its transient notice; visual round-banner pass is not claimed |
| Save success/failure | Real save pipeline; deliberately failed syncfs, screenshot25 shows storage-write error | Fault injection, not a physical full-disk test |
| Camera feedback | Real face-opponent action; screenshot26 shows View aligned to North | No fabricated notification DOM |
| Maze | Real native mission1 ambush/radio event; first actual radio screenshot02; candidate5 real packet contains LEAD TANK dialogue | Candidate5 screenshot48 missed the transient radio despite a real packet; not counted as final visual radio evidence |
| Mode status layout | Candidate5 actual phone screenshot47 and tablet screenshot50 show status clear of wheel | Black terrain predates this task; no graphics pass claimed |
| Victory/defeat receipts | Native victory/defeat conditions reached from labelled save boundaries; screenshots41,51,52 show monochrome receipts/caption | Prepared end-state fixtures, not full playthroughs. Both copies reused a logical session: displayed reward totals/wave history are NOT reward-math evidence |
| Multiplayer disconnect | Real owned host terminated; screenshots46/57 show readable white-on-black native status | Exact candidate5 passed this unchanged path |
| Campaign | Existing Alpha save resumed, actual Intelligence opened | No Campaign objective completion, campaign outcome, video failure or mission alert event pass |
| Multiplayer room/game | Owned native host connection and protocol/data checks succeeded | Physical room/game view remained black. A diagnostic layer toggle briefly displayed the room; production workaround failed fresh checks and was removed |
| Native notification cards | Native source/integration remains as delivered in0.99.99 | Role-change offers/votes/cards have NOT been visibly tested |
| Other app feedback | Shared app notice implementation source-reviewed | Individual ad/download/load failures, unavailable command/build feedback, Quick/Maze terminal outcomes and Duel replay have not all been triggered in this follow-up |

No all-fixed or fully-tested claim is made. The remaining cases above require additional work and real visual checks.

## Delivery consistency and recovery

Candidate8 is the delivery APK. Candidate7's unsuccessful MultiplayerActivity compositor workaround was removed. Offline notification assets/native payloads remain unchanged from the already exercised candidate5; candidate8 additionally contains the source-reviewed Duel text/background normalization. Installed hash, signature and paired payload/data checks are recorded separately. Candidate8 Home and actual native a_maze FFA launch were visually checked (65/66); native speed info/history was exercised and inspected (67). The existing black-terrain limitation remains.

All tests used owned emulator5562. No5558/5560/physical sessions were touched. Two original Towers saves and the original Campaign save were re-exported and their SHA-256 hashes matched the pre-test copies. Five newly created QA save slots were removed. Whitelisted game preferences were restored from the pre-outcome backup, removing seeded victory/reward/unlock effects. The backup was taken after ordinary combat testing had naturally completed two waves; it is not represented as the state before all QA activity. Raw app preferences, private host logs/configs and source save archives are excluded from delivery source packaging.

Testing cap: initial30 minutes, explicit15+20+15 minute extensions. Latest stop20:42:09UTC; approval wait excluded. See budget.json. Runtime stopped at20:40:56UTC. Normal display restored, app stopped and helper removed; see runtime-stop.json. Packaging/integrity checks occur after runtime testing stops.
