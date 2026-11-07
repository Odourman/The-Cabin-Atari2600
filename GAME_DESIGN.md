# THE CABIN – COMPLETE GAMEPLAY & DESIGN SPECIFICATION

**Contributor-facing guide | English | Compiled 7 November 2026**

**Purpose.** Describe the intended **complete game**, how a player will play it, every established gameplay rule, visual target, and the remaining unresolved details. This is a faithful English reading guide derived from the original Swedish canon and later express decisions; it is **not a new design decision, not a substitute for the originals, and not permission to implement unassigned features.**

> **IMPORTANT: The playable ALFA-1 ROM is only a limited combat sandbox.** Doors, two monsters, dynamic vines, the MM:SS clock, audio, difficulty, and the final graphics described below are mostly **not implemented** in that ROM. See [Current vs. planned](#18-what-is-implemented-now-versus-planned). Do not report their absence as an ALFA-1 bug.

## Contents

1. [Status words and source authority](#1-status-words-and-source-authority)
2. [The game in one minute](#2-the-game-in-one-minute)
3. [A complete round, from start to finish](#3-a-complete-round-from-start-to-finish)
4. [The fixed cabin and its openings](#4-the-fixed-cabin-and-its-openings)
5. [Controls, movement, aiming and facing](#5-controls-movement-aiming-and-facing)
6. [Axe attacks and target priority](#6-axe-attacks-and-target-priority)
7. [Monsters, combat, AI and progression](#7-monsters-combat-ai-and-progression)
8. [Doors: complete state and timer rules](#8-doors-complete-state-and-timer-rules)
9. [Vines: roots, growth, collisions and cutting](#9-vines-roots-growth-collisions-and-cutting)
10. [Vine capture and three-button escape](#10-vine-capture-and-three-button-escape)
11. [Score, death, game reset and end of round](#11-score-death-game-reset-and-end-of-round)
12. [Difficulty A/B and how challenge increases](#12-difficulty-ab-and-how-challenge-increases)
13. [Target visual design and animation](#13-target-visual-design-and-animation)
14. [Sound](#14-sound)
15. [Fairness, priority and example scenarios](#15-fairness-priority-and-example-scenarios)
16. [Hardware constraints and implementation cautions](#16-hardware-constraints-and-implementation-cautions)
17. [Unresolved details – do not invent canon](#17-unresolved-details--do-not-invent-canon)
18. [Current implementation versus final game](#18-what-is-implemented-now-versus-planned)
19. [Contributor checklist and source documents](#19-contributor-checklist-and-source-documents)

---

## 1. Status words and source authority

Rules below are tagged by meaning, not by how easy they are to program:

- **DECIDED / CANON:** the user explicitly chose the rule in the original specification, questions 1–50, or a later express MAIN decision.
- **VISUAL TARGET:** the intended look or behavior that still needs to be made to work on real Atari 2600 graphics hardware.
- **OPEN:** a numeric value, detailed ordering, or implementation-dependent edge case **not yet chosen** by the user. An experiment may use clearly labeled temporary values, never silently convert them into canon.
- **EXAMPLE / TEST VALUE:** useful starting number, **not** an approved final balance setting.
- **IMPLEMENTED / TESTED:** statement about an identified ROM and the evidence available for it; distinct from design canon.

**Precedence:** later explicit MAIN/user design decisions supersede the specific earlier rules they modify; otherwise the [original Master Spec v1.1](docs/canon/sources/01_MASTER_SPEC_v1_1_sv.md), [full Q1–Q50 decision audit](docs/canon/sources/02_DECISION_AUDIT_01_50_sv.md), and [original open questions](docs/canon/sources/03_OPEN_QUESTIONS_sv.md) govern. Later specific visual decisions about doors and flicker are mirrored in [docs/canon/sources/](docs/canon/sources/). For current working status and code approval, see [README.md](README.md), [AGENTS.md](AGENTS.md), [docs/CURRENT_STATUS.md](docs/CURRENT_STATUS.md), and actual dated MAIN decisions on Drive. **This English explanation must yield to the Swedish primary source if an ambiguity remains.**

## 2. The game in one minute

**DECIDED.** *The Cabin* is a **single-player, one-screen survival arcade game for a real Atari 2600**.

A little girl with an axe is trapped inside a small, fixed wooden cabin. Purple monsters force their way through **two side doors**. The player tries to survive by moving, striking monsters, and **closing open doors simply by touching them**, delaying the next intrusion.

Two green vines slowly enter through the **upper and lower windows**. Their bodies act as walls; their **light-green growing tips** can capture the girl. She can cut vines with her axe and escape capture by pressing FIRE **three separate times** under the rules below.

**The only score is survival time in MM:SS.** As time passes, monsters on average become more capable, while the doors do not start opening ever faster. The girl has one life in the round. Touching a living monster kills her immediately. After death, the frozen survival time blinks on the same game screen until the console's **GAME RESET** switch begins a new round.

There are **no stages, waves, title screen, menu, two-player mode, extra rooms or swarms**. The cabin's floor plan remains constant.

## 3. A complete round, from start to finish

### New round: the canonical starting state

1. The cabin is immediately on screen, with its walls, two side doors and two window openings.
2. The girl begins **at the center** of the cabin.
3. **Both side doors are closed. No monsters are inside.**
4. The west and east door each receive an **independently randomized closed-door countdown**; neither is guaranteed to activate first. Both may later activate in the same instant by chance.
5. The vine rooted at the upper window and the vine rooted at the lower window **both start growing very slowly from the beginning**. Their growth rates vary slightly and independently.
6. The timer starts at **00:00** and advances once per second. A/B difficulty is selected with the console's **left difficulty switch**, not an on-screen menu.

### Ongoing play

- Walk in eight directions, dodge monsters, approach door openings to shut doors and buy time, and use the axe both for monsters and for cutting back vines.
- A side-door countdown reaching zero **immediately** opens that door and introduces its monster; there is **no advance warning or door-opening animation**.
- A door's countdown is suspended/nonexistent while that **specific door's** monster remains alive. Its next countdown starts **after that monster dies**.
- A living monster can pursue the girl even after she has shut the door it entered through.
- Vines grow in independent, angular, meandering paths. They become persistent obstacles; only their advancing tips grab the girl.
- A successful hit can push and briefly stun a monster; a monster takes a randomly assigned number of hits (1–5), independent of its speed.

### Round end

- A living monster touching the girl kills her immediately, even during an axe swing. Death freezes movement, monster action and vine growth; a short collapse animation is intended.
- The clock stops and the final **MM:SS blinks** continuously on the same cabin screen.
- **FIRE never restarts the game. Only console GAME RESET starts another round.**

### An illustrative scenario – NOT an exact event schedule

The west countdown happens to finish; its door opens and a purple monster enters. The girl may touch the open door to close it **while that monster is still pursuing her**. She defeats it with the necessary number of hits. Because its door is now closed, a new **long** west-door timer starts. Meanwhile, the independent east-door timer may still be counting, a second monster may already be alive, and both window vines continue growing. Later, an open door whose timer is counting can be shut to **add** time to its remaining countdown. This describes the rules without claiming predetermined seconds.

## 4. The fixed cabin and its openings

### Geometry – DECIDED

- **Exactly four walls**: north (top), south (bottom), west (left), east (right). They are broad, dark-brown, plank-like timber shapes inspired by the original prototype video; the brown blocks **are the walls**, not pieces of furniture.
- **Exactly two monster doors**, centered approximately in **the west and east walls**. No north/south monster door.
- **Exactly two windows**, near the centers of the **north and south walls**. They appear black or very dark, and are the **only places from which vines originate**.
- **Light-brown interior floor/background** is the chosen final target. Historical prototype footage had a dark/black room interior; that old footage is **not** authority for the final floor color.
- One constant room layout and proportions every round. No map randomization and no walking off screen.
- Normal walls and the appropriate physical door elements are solid obstacles; exact visual/collision coordinates remain subject to hardware implementation.

### You cannot leave through an open door – DECIDED

The side doors only introduce monsters and can be closed. **The player cannot exit the cabin even through a visibly open door.** There is no outdoor level.

### Door drawings – LATER EXPLICIT VISUAL DECISIONS

The original Master Spec settled door placement and functional state, but not how open/closed should look. Later decisions now establish:

| State | Intended visual appearance |
|---|---|
| **Closed** | A **vertical brown/dark-brown door leaf or bar** visibly occupies the doorway. |
| **Open** | The doorway is visibly **clear**; a **short horizontal brown leaf/bar** extends **inward from the hinge edge** to signal that the door is swung open. |

The state changes **immediately** when gameplay changes it. **No gradual rotation, interpolation, warning or opening animation.** Each door's graphic reflects its own independent state.

**Both doors are left-hinged as seen by a person standing inside the cabin looking out through that door.** In fixed screen/map coordinates this means:

- **West/left door hinge:** at the **lower/southern side** of its doorway.
- **East/right door hinge:** at the **upper/northern side** of its doorway.
- Both swing **inward**. They are **not simply mirrored around the vertical map axis** in a way that moves the hinge to the wrong edge.

Exact hinge pixels, width, brown shades, collision boundaries and whether a dark opening can be drawn against a light-brown floor are **OPEN technical details**. Historical v0.2 pixel coordinates are candidates only, not fixed collision canon. Sources: [visual decision 10](docs/canon/sources/10_DOOR_VISUAL_sv.md) and [hinge decision 11](docs/canon/sources/11_DOOR_HINGES_sv.md).

## 5. Controls, movement, aiming and facing

### One joystick and one FIRE button – DECIDED

| Input | Final game effect |
|---|---|
| Up/down/left/right | Walk in that direction; also select the corresponding **axe attack direction**. |
| Any diagonal | Move diagonally; attack direction is the **horizontal** component (up-right/down-right = right, up-left/down-left = left). |
| Neutral joystick + FIRE | Attack using the **most recently selected attack direction**. |
| Press FIRE | Perform the first axe swing **immediately**, if alive and otherwise able to attack. |
| Hold FIRE | Automatically repeat **normal** axe swings in a short H.E.R.O.-like rhythm. |
| Touch an **open side door** | Close it **automatically**, no FIRE press needed. |
| Caught by a vine tip | Movement stops; escaping requires **three distinct valid FIRE presses**, not simply holding FIRE. |
| Console GAME RESET | Start a fresh round; after death, this is the **only** restart method. |
| Left DIFFICULTY switch B/A | Select Normal/easier or Expert/harder. |

There is **no separate aim button or aim-only mode**. The same joystick controls both movement and axe direction.

### Movement rules – DECIDED

- The girl moves in **eight directions**, with **constant immediate speed**: no acceleration or inertia.
- **Diagonal movement is normalized**: total speed across the room must be the same as pure horizontal/vertical speed, not roughly 41% faster.
- Movement **continues during axe swings**; the girl may also **stand still and swing**.
- The body sprite only needs **left/right-facing** versions, not separate up/down body art. The exact side to face while walking purely up/down is **OPEN**.
- She cannot walk through walls, solid vine bodies or outside the cabin. A door never provides an escape route.
- The desired walking animation uses an idle stance and walking poses for each of the two side-facing silhouettes. The frozen Steg 3B implementation provides **six current body poses** (left/right: idle, StepA, StepB), but that is not a final gameplay animation-rate decision.

### Direction edge cases

- Current up/down selects vertical axe swing, even though the girl's torso may still be shown side-facing.
- Diagonals always select horizontal swing. There is no diagonal axe direction.
- Neutral preserves last selected attack direction.
- **OPEN:** the initial direction if FIRE is pressed immediately after reset, before any directional input. A prototype may default to right; do not label that as a final chosen rule.

## 6. Axe attacks and target priority

### The visible weapon – VISUAL TARGET

The axe should be a **small readable pixel axe with a handle and a broader head**, not an anonymous line or block in the final game. It must indicate a swing **left, right, up or down**. This is a very short-lived attack effect; the user explicitly accepted a brief visible presentation instead of a long persistent weapon graphic, but did **not** waive the recognizability requirement.

Approximate effective reach: **about one player-sprite width beyond her body**, comparable in all four directions. Roughly 8 Atari color-clock pixels is an *illustrative starting value*, not fixed end coordinates. The **visible swipe and real logical hit area must agree**; no invisible long-range hits.

### Attack timing – DECIDED PRINCIPLE / OPEN NUMBERS

- **First press = immediate swing.**
- **Holding FIRE repeats ordinary swings automatically**, H.E.R.O.-like.
- Attacking does **not freeze walking**.
- Exact repetition interval, active frames, cooldown and attack animation duration are **OPEN** and need balancing.
- A miss is an ordinary swing with no target effect. No bonus points for hits.

### What can one swing hit? – DECIDED

**At most one target per swing.** If a monster and a vine are both legally within the axe's attack area, the **monster takes priority even if the vine is closer**. If no monster can be hit, the vine may be cut. If neither can be hit, the swing misses.

If **two living monsters** both qualify for the same hit, the tie-break selection is **OPEN**. Implementers must not quietly reintroduce the old general "nearest object" rule over monster priority.

### Hitting a monster

Every valid hit:

- Reduces its remaining hit requirement by one.
- Causes a **small push/knockback away from the girl** and a **very brief stun**; both stay at constant effect with difficulty progression.
- Must not push it through cabin walls or solid vines.
- Must not create an infinite autoattack stun lock that trivializes the game.

Example-only starting values: **2–4 TIA color pixels** of knockback and around **0.1 second** of stun. These are NOT final numbers. On the final required hit, the monster **disappears** and frees its owning door to start the next timer. A separate monster death animation was not chosen.

### Monster contact and attack in the same instant

The girl has **no attack invulnerability**. Contact with a living monster is lethal even while swinging. Exact same-period update ordering between last-hit and touch detection is **OPEN** and must be designed/tested fairly; do not alter the underlying lethality rule.

### Interaction with trapped state

When held by a vine tip, the three-press escape is governed by [section 10](#10-vine-capture-and-three-button-escape). A hit that goes to a reachable monster **does not also count toward escape**.

## 7. Monsters, combat, AI and progression

### Population and doors – DECIDED

- At most **two living monsters** in the entire cabin.
- Each door owns **at most one living monster**. An open door cannot send another until its previous monster has died. Shutting a door does not delete or return the monster that entered through it.
- The two doors can activate simultaneously **by chance**, not because the system synchronizes them.
- Monster entry is **immediate** when that door's countdown finishes. No telegraph, warning or separate door-opening animation.

### Movement and pursuit – DECIDED

- Monsters pursue the girl with a **noticeable but short direction-change/reaction delay**, which makes dodging and misleading them possible.
- Monster **movement is cardinal only**: north, south, east or west. **Never diagonal.**
- They cannot cross normal walls or solid vine body. They must get around obstacles. They are not captured by a vine tip, and the growing tip should treat a monster as a **temporary obstruction** rather than growing straight through it.
- The monster art only needs left/right-facing silhouette directions.
- Every monster's speed remains **below the girl's constant speed**, even at high difficulty and late survival time.

### Strength/speed and slow escalation – DECIDED

- Each monster independently draws **speed** and **health/hit requirement**. A fast one may be weak; a slow one may be tough.
- Health requires **1, 2, 3, 4 or 5 successful axe hits**. **ALL five values are possible from the very beginning**, but **4- and 5-hit monsters must be exceptionally rare early**.
- Over survival time, **average** speed and average hit requirement grow **very slowly**, continuously or smoothly rather than in sudden level jumps.
- Even very late, weak/slow or **one-hit** monsters remain possible.
- Never increase monster speed past the girl; don't create large waves or swarms.
- The **door intervals do not become shorter** as monsters become stronger.
- Monster AI's exact target-selection/pathfinding, turn-delay, distributions and curves remain **OPEN** for balancing and implementation.

### Visual monster design – VISUAL TARGET

- Small **solid purple, angular pixel creature**, with a large irregular head, simple legs and around **2–3 walking poses**, based on the early video reference.
- A **green prototype monster** appears in some old footage, but **purple is the chosen final color**.
- Three related silhouette variants may help communicate durability: **1–2 hits**, **3 hits**, **4–5 hits**. Their subtle differences are a visual target, not yet proven against sprite/ROM constraints. Monster speed does not require its own appearance.
- Controlled, modest monster flicker is allowed when TIA makes it necessary; minimizing unnecessary flicker remains preferred (see section 13).

## 8. Doors: complete state and timer rules

This is one of the game's key survival systems. **These are the decided logical rules; the numerical durations are not locked.**

### Each door maintains its own state

For **each** of west and east, track: open/closed, whether **its own** monster is alive, and **one countdown** that is active only while that monster is absent.

The active countdown does **not** continue behind a living monster.

| Situation for a particular door | Required behavior |
|---|---|
| New round | Closed, no monster, independently randomized **long closed-door** timer active. |
| Countdown reaches zero | Door switches **open immediately** and **that door's** monster enters immediately. Timer becomes inactive. |
| Monster alive and door open | May touch the door to **close it**, even with the monster still inside. Timer stays inactive during monster life. |
| Monster alive and door closed | No new monster can enter; timer still inactive. |
| Monster dies while door **closed** | Start a new randomized **long closed-door** timer. |
| Monster dies while door **open** | Start a new randomized **short open-door** timer. |
| Door is **open with an active countdown**, then player touches it to close | **Add extra waiting time to the remaining countdown**. Do **not** replace it with a brand-new full long interval. |
| Already closed door touched again | Do not repeatedly add bonus time. |
| Both door timers reach zero together | Both doors may open and introduce their monsters simultaneously. No artificial spacing rule. |

An open door takes less time before the next monster than a closed door, **but opening does not trigger instantaneous recurring spawns**: there is time to close it. Shutting it has tactical value. Each door reacts independently, with **no global synchronization**.

**No second timer per door**, no advance arrival countdown while a live monster is still inside, no "warning state", no spawn cancellation via door contact on the entry instant. Door graphic changes simultaneously with the logical state, no opening animation.

### Difficulty-dependent example timer windows – NOT FINAL

| Timer when its monster is absent | B / Normal (easier) | A / Expert (harder) |
|---|---:|---:|
| **Door open** | about **6–10 s** | about **4–7 s** |
| **Door closed** | about **18–30 s** | about **14–22 s** |

These ranges were **proposed**, not approved as exact values. The amount of **added** time from closing an open door during a live countdown is also **OPEN**. Their intended ordering and the add-to-remaining rule **are** decided.

### Important door tests in the eventual full game

- Each door's closed/open picture corresponds to its logical open/closed state.
- The hinge is correct on each side; no mistaken left/right mirroring.
- Touch closes an open door without FIRE, including while its monster lives.
- A closed door cannot be used to exit.
- Killing the monster starts the correct long/short timer based on **current door state**.
- Closing during a running timer **extends remaining time once** rather than resetting it.
- Timers remain independent and do not count under their own living monster.
- Monster enters at the same moment the timer completes, without telegraphing.

## 9. Vines: roots, growth, collisions and cutting

### Exactly two anchored vines – DECIDED

- **Upper vine** is anchored to the single **north/top window**.
- **Lower vine** is anchored to the single **south/bottom window**.
- **One vine per window, at most two; no splitting or branches.** Neither door is a vine source.
- Both start **very slowly** at the beginning of each round.
- Their growth has **small independent random timing variation**. **Neither becomes faster or stronger** merely because survival time increases.

### Shape and movement – DECIDED

A vine grows by adding **relatively long straight, angular/pixelated segments**, with occasional randomly chosen **90-degree turns**. It should **prefer going straight**. The path is meandering, **not an AI actively pursuing the player**.

If the growing tip reaches an obstacle it must **try a different free direction**. If no path is possible, it can pause until something changes. The tip may not pass through live monsters.

A vine does **not** have a predetermined short maximum length as a gameplay rule. Its potential growth is limited by remaining space and real hardware storage, but a programmer may not silently convert a small RAM array limit into an approved rule.

### Space and path fairness – DECIDED GOALS

There must remain **generous traversable space**:

- Between the two vines.
- Between a vine and cabin walls.
- Between a vine and either door opening.
- Between a vine and its own older segments.
- Enough space for the girl's eight-way movement and the monsters' **four-way** movement.
- The vine's **own window anchor** is an obvious exception to the wall-clearance rule.

Vines should **not seal doorway access, trap the girl in a corner, or create permanently safe regions inaccessible to monsters**. A shape may also need to pause or turn if constrained.

**Technical warning, not new gameplay canon:** local clearance rules alone cannot mathematically guarantee global connectivity of every possible random arrangement. Test the produced maps and report counterexamples. A new compulsory global pathfinding design would need a later explicit decision; it is **not** already approved.

### Vine body versus tip – DECIDED

- The **green body is a solid wall** to **both girl and monsters**. Neither may pass or push through it.
- **Only the advancing light-green tip can capture the girl**. The entire green length is **not** equally dangerous in that way.
- Monsters are **not captured** by the tip. The tip treats them as obstacles.
- Body and tip must remain distinguishable visually and in collision logic. The graphic should not show a harmless segment as a capture zone, or vice versa.

### Cutting a free vine – DECIDED

- A **single valid axe hit** can cut a free vine at the point struck.
- **Only the portion farther from the window root than the cut disappears**.
- The still-rooted segment, attached to its window, **remains**; its new tip can slowly grow again along a **new randomized path**, not simply replay the old route.
- A valid monster hit takes priority if a monster and vine are in the same axe hit area.

### Color – VISUAL TARGET

Vine **body green**, the potentially capturing **tip light green** with some additional shape distinction. Avoid needless flicker. Precise coexistence of wall brown, floor light brown and both greens is an **unresolved Atari TIA raster problem**, not a finished implementation merely because an isolated static test could draw certain cases.

## 10. Vine capture and three-button escape

This is a special input mode, distinct from ordinary held-FIRE autoattacking.

### On first contact with the tip – DECIDED

1. The light-green **tip** touches the girl, and she becomes **captured**.
2. She **cannot move** until released.
3. **The capturing vine stops growing.** The other vine continues normally.
4. Live monsters **keep moving and remain lethal**; capture does not make the girl invulnerable.

### Escape – DECIDED

- The girl must make **exactly three distinct valid FIRE presses**.
- **Holding FIRE is NOT three escape presses**. The player must release and press again between qualifying escape actions.
- The direction the axe faces **does not matter** for the release itself.
- **Monster priority still applies:** if a monster is reachable in the current attack direction, the relevant press/hit goes to the monster and **does not count toward the three escape presses**.
- When no monster takes the attack, a separate press can count toward the vine release.
- **After the third valid press**, the vine is **cut at the girl's capture point**, its distal portion disappears, and she is freed. She should not be immediately recaptured by the same just-cut tip.
- The rooted remainder can resume its slow growth in a new path.

**OPEN edge case:** exactly how a held button might continue delivering *monster* attacks while captured, without ever granting automatic vine escape. Never let that open question override the decided three distinct escape presses.

## 11. Score, death, game reset and end of round

### Score and clock – DECIDED

- **Only survival time counts.** No points for monsters killed, doors shut, vines cut, or other actions.
- Upper HUD reads **MM:SS**, such as **02:34**. Advance by one real second; not tenths, milliseconds, a raw second counter, or just minutes.
- Death freezes the clock at that exact survival time.
- After the intended brief collapse animation, **the final MM:SS flashes/blinks on the SAME playfield indefinitely**.
- No high-score table, saved score, bonus life or separate Game Over screen has been decided; don't add them silently.
- What happens after the display's apparent limit, such as **99:59**, is **OPEN**.

### Death – DECIDED

- **One life for the round.**
- **Physical contact with a living monster instantly kills**, including during an attack.
- The scene stops updating game movement and vine growth; a **short collapse/fall animation** plays for the girl, then the final time flashes.
- Approximate 0.4 seconds and 2–3 poses were **working ideas**, not locked numbers.
- Death does **not** open a menu or a new Game Over page.

### Restart – DECIDED

- **Only the console's GAME RESET switch** starts a fresh round and reinitializes player, doors, independent countdowns, monsters, vines and the clock.
- **FIRE must never restart the round.**
- In emulator interfaces the keyboard key mapped to GAME RESET can vary (Stella conventionally F2, OpenEmu may expose its own console-switch binding). The game rule is the hardware switch, not an emulator-specific key.
- Any dynamic display cache must be reset in synchrony with its logical state. This last sentence is an **implementation safety lesson**, not a new gameplay mechanic.

## 12. Difficulty A/B and how challenge increases

### Player-selected difficulty – DECIDED

The **LEFT Atari DIFFICULTY switch** selects:

- **B = Normal / easier.**
- **A = Expert / harder.**

There is **one human player**, not a 2-player duel; the right switch is **not** a secret second-player mode. No on-screen difficulty menu.

The **primary intended difference** is the open/closed **door countdown intervals**: Expert has shorter intervals. Exact final intervals and whether changing the switch mid-round takes effect immediately or only after a reset remain **OPEN**.

### Survival-time escalation – DECIDED

As the survival clock accumulates, the **average monster speed** and **average required hits** grow **very slowly**, with randomness always allowing weak enemies. There is no fixed wave transition, no increasing enemy cap, no shortened door timers over time, and no faster vines. All monsters still move more slowly than the girl.

The final distributions, curves, per-second logic, and attack rates need balancing; values printed in an experimental ROM are **not automatically final**.

## 13. Target visual design and animation

**All this is final visual intent unless explicitly marked as a candidate; it is NOT a claim of combined TIA feasibility.**

| Element | Visual target |
|---|---|
| Girl | Very small pale-yellow/yellow-white pixel silhouette, recognizable **skirt**; two body-facing directions, idle plus walking poses; stable and easy to track. |
| Monsters | **Purple** angular silhouette, irregular broad head, simple walk motion; possible three subtle appearance groups based on HP 1–2 / 3 / 4–5. |
| Axe | Clearly recognizable tiny **handle + broader axe head**, directional left/right/up/down, fast short swing; visible reach corresponds to actual hitbox. |
| Cabin walls | Four fixed broad, dark-brown horizontal/vertical **timber/plank segments**, following early video's proportions. |
| Interior floor/background | **Light brown**, superseding old black prototype interior. |
| Windows | One dark/black opening centered approximately at top and one at bottom, vine origins. |
| Doors | At mid-west and mid-east walls. **Closed vertical leaf, open horizontal leaf**, open inward, both left-hinged from interior viewpoint; west hinge southern, east hinge northern. |
| Vine body | Green, angular, long mostly straight segments with occasional right-angle turns; solid obstacle. |
| Vine capture tip | **Light green** with distinct shape if possible; clearly signals the only grabbing part. |
| HUD | Clear **MM:SS** near top, blinks after death; no separate death page. |

### Flicker – important later clarifications, 5 November 2026

The player explicitly clarified that **some visible traditional Atari-style flicker is acceptable**, especially on monsters, and the very fast axe need not stay drawn for a long time. However the **goal is still to minimize disturbing flicker where reasonably possible**.

Therefore:

- **Not zero-flicker at any cost**. Don't sacrifice two monsters, readable tips, correct collision logic or other fixed gameplay rules just to eliminate all flicker.
- **Also not "flicker as much as you like"**. Given otherwise equivalent methods, choose the one with less distracting flicker.
- **The girl must remain visible and trackable**. The axe must not cause the girl to vanish as an intentional tradeoff.
- **Dangerous light-green tips must remain readable**.
- Brief monster time-sharing/flicker can be used where hardware requires it.
- **Axe exposure can be brief**, but its visual shape still needs to read as an axe in all four directions.
- Hit/damage/capture logic **must not disappear on frames when a sprite is visually hidden**.

Sources: [decision 17](docs/canon/sources/17_FLICKER_TOLERANCE_sv.md), [decision 18 (clarifies 17)](docs/canon/sources/18_MINIMIZE_FLICKER_sv.md), [decision 19 (adds axe/monster guidance)](docs/canon/sources/19_MONSTER_FLICKER_AND_AXE_sv.md). Defender/NES comparisons are qualitative inspirations, **not a numeric flicker target**.

### Visual prototype evidence versus finished art

Historical videos show recognizable elements but **do not prove final gameplay, colors, sprites or interactions**. Static graphics Step 1/2 and door PoC trials each validated only their own narrower scenarios; they do not establish the full dynamic graphics kernel.

## 14. Sound

**DECIDED:** sound effects only; **no background music**.

Effects may communicate axe swings, hits and brief monster knockback/stun, door break-in, door closing, death and vine interactions. Exact sound cues, waveforms, durations and priority between simultaneous events remain **OPEN**. Atari 2600 has two TIA sound channels; there is no approved complete audio engine yet.

## 15. Fairness, priority and example scenarios

These are examples of the rules above, not additional canon.

### When monster and vine are both within the axe swing

**Monster wins.** The swing damages **only that one monster**. It neither cuts the vine nor simultaneously frees a trapped player.

### When two monsters are within the axe swing

**Only one may be hit**. Which one takes the hit is an **OPEN tie-break**. An unchosen nearest/timing policy must be labeled temporary.

### When the girl is trapped but keeps FIRE held

Continuous FIRE **must not automatically count to three escapes**. Three valid **separate presses** are required. If a reachable monster is struck, that event does **not** count toward escape.

### When the girl touches a monster during a swing

She can die immediately. The weapon is **not a shield**. Exact same-frame collision sequencing requires a fair, tested decision and is not silently set here.

### When a door is shut while its monster still lives

That monster continues its pursuit; the closed door remains visually shut. The **door timer stays inactive** until the monster is killed; only then does a **long closed-door timer** begin.

### When a door is shut during its short countdown

Shutting an **open** door adds time to the **remaining** open-door countdown, **without resetting** it to a whole randomized long countdown. You cannot repeatedly touch an already shut door to farm extra time.

### When a monster dies and does not come back immediately

The **complete game** waits for that door's next independently randomized countdown before another monster can enter. The **ALFA-1 sandbox**, by contrast, has **no door timers or automatic respawn at all**; use GAME RESET there for a new test encounter.

### When a vine is cut halfway

The segment from the window to the cut remains; only the farther portion vanishes. The rooted vine resumes growth by choosing **a new random path**. It is not deleted completely and not reset to its full old shape.

### When both door countdowns finish together

Two monsters can enter concurrently. There is **no mandatory inter-spawn spacing**; the total alive monster limit is still **two**, one per door.

### When vines seem to block all routes

This is **not an acceptable intended level configuration**; broad passage is part of the design. Yet specific geometric and memory algorithms are not finalized, and existing local clearance rules by themselves do **not prove** all random paths are connected. It is a test risk, not permission to secretly rewrite the game.

## 16. Hardware constraints and implementation cautions

The target is **real Atari 2600 / 6507 / TIA**, not a generic high-resolution retro renderer.

- **128 bytes of RIOT RAM**, shared with variables and CPU stack; there is no ordinary framebuffer.
- TIA renders one scanline at a time with **76 6507 CPU cycles per scanline**. Hardware register writes must meet the *correct horizontal pixel deadlines*; an average count is not enough.
- Only two general player sprites (**P0/P1**), two missiles (**M0/M1**), ball and playfield. Objects share color registers. For example **P0 and M0 share COLUP0**; **P1 and M1 share COLUP1**. Weapon and enemy display can require multiplexing.
- **NUSIZ0** has bits affecting both P0 copies/size and M0 width; don't accidentally duplicate the girl while widening a missile axe.
- The entire room, up to two monsters, a 4-direction visible axe, two color-distinct long growing vines and a clock are a difficult combined kernel problem **not yet solved/verified**.
- A future hybrid renderer with specialized HUD and scene bands, and compressed vine paths, is a **research hypothesis**, not an approved architecture.
- Additional ROM banks do **not** add sprites or RAM. **Standard 8K F8 was authorized for the isolated ALFA-1 sandbox** after genuine 4K capacity pressure; this does **not** choose the final cartridge format. **F8SC/Superchip extra RAM is not decided**.
- PAL vs NTSC palette/timing, actual physical cartridge and hardware evidence remain **future verification** matters. No hardware pass can be inferred from a Stella screenshot.
- Logical world/attack/capture physics should remain correct even when objects alternate render frames. The exact TIA object allocation is an engineering design, **not fixed gameplay canon**.

Research links: [technical lessons](docs/TECHNICAL_LESSONS_2026-11-07.md), [research source bundle on Drive](https://drive.google.com/drive/folders/1Updy9So7vCYsuDl9cFybJFSR_2HwqiYa).

## 17. Unresolved details – do not invent canon

Everything below is **OPEN** despite strong established high-level rules.

| Area | Open or provisional detail | What IS already decided |
|---|---|---|
| Door time numbers | Exact ranges, distributions, and **added** closure-bonus length | Independent timers; open short, shut long; add to remaining on transition |
| Randomness | PRNG algorithm and seeding | Independent door timers, random independent monster attributes |
| Difficulty change mid-round | Whether A/B is sampled at reset or live | Left switch B Normal / A Expert; mostly door intervals |
| Overlong clock | What to display beyond e.g. 99:59 | MM:SS, one-second ticks, blink final |
| Initial attack direction | First FIRE before directional input | Later neutral = last direction |
| Swing timing | Cooldown, repetition speed, duration, exact collision frame | Immediate first press; held autoattack; movement allowed |
| Hit geometry | Exact range/hitbox pixels and object-update ordering on simultaneous killing hit/contact | Readable axe, one target, monster priority, body contact lethal |
| Two monsters at once | Which takes a valid one-target hit | Only one hit target; monsters outrank vines |
| Captured FIRE holding | Whether held fire can still deliver repeated *monster* hits while captured | Three **distinct presses** for escape; no auto-release |
| Monster movement | Detailed obstacle navigation, turning latency, tracking algorithm | Pursuit, cardinal only, delayed turns, obstacles solid |
| Monster balancing | HP/speed distributions, very slow evolution curves | 1–5 all possible from start, 4–5 rare early; speed always under girl |
| Knockback | Exact push distance and stun length | Small push + brief stun on each hit; no wall clipping |
| Vine growth rates | Pixels/seconds, random turns and obstacle choice probabilities | Very slow; independent; long straight parts, rare right-angle turns |
| Vine spacing & memory | Exact separation margin, route guarantee, packing, full-capacity handling | Generous routes; no gameplay-fixed short max; roots retained on cut |
| Complex vine captures | Several tips/objects colliding simultaneously | Tip captures only girl; capturing vine pauses; other continues |
| Visual pixels | Coordinates/colors/cycle-safe rendering, axe art, three monster variants, distinct tip | Visual targets and two doors' hinge directions decided |
| Audio details | Sound effect palette and mixing/priorities | Effects only, **no background music** |
| Platform | Final PAL/NTSC versions, mapper/cart size, physical testing | Genuine Atari 2600; 8K F8 allowed only for ALFA sandbox |
| Start/death art | Exact pose timings, up/down body-side preference | Center start; collapse and blinking clock; left/right body art |

**Test values are not final rules.** In ALFA-1 the initial monster position, one-hit durability, 16-period attack repeat, 6-period swing, x/y clamps, simplified axe block and 8KB F8 are *experiment-specific choices*. Don't carry them into full gameplay as if a user chose them.

See the complete [original open questions](docs/canon/sources/03_OPEN_QUESTIONS_sv.md) for additional edge cases.

## 18. What is implemented now versus planned

**Version snapshot: 7 November 2026.** Update status only after actual identified code/testing evidence. This table is informative, **not canon or a promotion decision**.

| Component | Current evidence | Intended full-game state |
|---|---|---|
| Static cabin | Early static steps and frozen Steg 3B show cabin/PF layout | Permanent cabin with correct doors and windows |
| Girl movement/walking | Frozen 3B + ALFA-1 copy; 8-way movement, left/right gait poses developer-tested | Refined final movement and fair walls |
| One monster | **ALFA-1** developer-built P1 monster chases girl | Up to two independent door-owned monsters |
| Axe | **ALFA-1** developer-built four-direction provisional **8×8 M0 block** and logical hit area; not final artwork | Four-way tiny readable axe with handle/head, fair range |
| Monster HP and respawn | **ALFA-1 one-hit test monster**; removed on hit, no automatic respawn until reset | Random 1–5 HP, independent speed, hit stun/knockback; timed door respawn |
| Death/reset | **ALFA-1** developer tests contact death/freeze/F2; independent CPU subsets PASS, full Stella L3 not yet PASS | Brief collapse, MM:SS final blinking; only GAME RESET restart |
| Door visuals | Isolated **door PoC1** exists; original failed independent normal F2 reset; **not** integrated | Both door states + correct hinges and timers, independent |
| Two growing vines | Historical static green/light-green graphics tests only | Full growth, collision, cutting, capture, three-press escape |
| MM:SS HUD | **Not implemented** in ALFA-1 | Live seconds and blinking final time |
| A/B difficulty | **Not implemented** in ALFA-1 | Left switch B Normal/A Expert |
| Sound effects | **Not implemented** in ALFA-1 | SFX only; no background music |
| PAL and physical cartridge | **Not verified** for ALFA-1 | Later decision/testing needed |

**Exact ALFA-1 candidate:** [draft PR #11](https://github.com/Odourman/The-Cabin-Atari2600/pull/11), commit **f7994201c3ec661e1e1a1efaf3aec87ac5f82f70**, [developer README](https://github.com/Odourman/The-Cabin-Atari2600/blob/f7994201c3ec661e1e1a1efaf3aec87ac5f82f70/experiments/alpha1-combat-sandbox/README.md), 8,192-byte NTSC/F8 ROM, reported/independently checked SHA-256 **aba2842dd4bf5919a00c0fe3480ebdb321380e13e3ce064fcc4d3abc4c0d18c6**. **The draft PR is not merged or officially promoted.**

**Independent verification as of this snapshot:** ROM identity and several CPU logic tests passed, but the full independent Stella/DASM functionality test was **PARTIAL / environment-blocked**. The public code is not therefore a completed or independently approved full game. [Independent partial report on Drive](https://drive.google.com/file/d/1Z9-v6ue9cFxcIV73j7b_gvjrsRAyqf1P/view).

**Contributor observation:** On Mac/OpenEmu, the monster can reportedly be defeated with the axe; it does not automatically respawn, which is expected for ALFA-1. **Vibration/jitter near the east wall was reported but is not confirmed as a ROM bug or diagnosed.** It is tracked in [PR #11 discussion](https://github.com/Odourman/The-Cabin-Atari2600/pull/11#issuecomment-6708131984). No rule change or correction is authorized by this observation.

## 19. Contributor checklist and source documents

### If you are a contributor testing the existing build

1. **Check the exact ROM/commit**; the frozen 3B movement build is **not** ALFA-1. ALFA-1 is in [draft PR #11](https://github.com/Odourman/The-Cabin-Atari2600/pull/11), **not main**.
2. Report **what is observed**, the emulator name/version, console setting, steps to reproduce, and whether the same behavior happens after GAME RESET.
3. Do **not** report missing full-game systems (doors/timers, two monsters, vines, final axe, MM:SS, audio) as ALFA-1 bugs.
4. Report collision/timing/jitter issues with short reproducible recordings. Do not equate an OpenEmu playtest with an independent Stella PASS.
5. Do not modify frozen baselines, merge a draft PR or implement later steps without a separate explicit MAIN authorization. The full-game design document describes the destination, **not an instruction to build it all immediately**.

### Complete source texts – now available inside this repository

| Source | What it establishes | GitHub copy |
|---|---|---|
| Read-first authority (4 Nov) | How to evaluate later changes | [00_READ_FIRST_sv](docs/canon/sources/00_READ_FIRST_sv.md) |
| Original Master Spec v1.1 (4 Nov) | All major world/gameplay/visual rules | [01_MASTER_SPEC_v1.1_sv](docs/canon/sources/01_MASTER_SPEC_v1_1_sv.md) |
| Complete original decision audit Q1–Q50 | Every question, answer and supersession | [02_DECISION_AUDIT_01_50_sv](docs/canon/sources/02_DECISION_AUDIT_01_50_sv.md) |
| Original open details | Edge cases and non-final numbers | [03_OPEN_QUESTIONS_sv](docs/canon/sources/03_OPEN_QUESTIONS_sv.md) |
| Later door visual decision 10 | Vertical closed, horizontal open, no animation | [10_DOOR_VISUAL_sv](docs/canon/sources/10_DOOR_VISUAL_sv.md) |
| Later door hinge decision 11 | Both inward, left-hinged from room | [11_DOOR_HINGES_sv](docs/canon/sources/11_DOOR_HINGES_sv.md) |
| Later flicker decisions 17/18/19 | Accept but minimize flicker; fast recognizable axe | [17](docs/canon/sources/17_FLICKER_TOLERANCE_sv.md), [18](docs/canon/sources/18_MINIMIZE_FLICKER_sv.md), [19](docs/canon/sources/19_MONSTER_FLICKER_AND_AXE_sv.md) |

**Original authoritative files on Google Drive:**
- [Master Spec v1.1](https://drive.google.com/file/d/1ZIA4H784vfvYRlkN-x5nFxulKv--ANry/view)
- [Q1–Q50 audit](https://drive.google.com/file/d/16_plohQ03Vaouj-5VTSN1YQH_--d4scb/view)
- [Open questions](https://drive.google.com/file/d/1eHxXG40P94E433Aijd4ly1KIWKh4gq_N/view)
- [Door visual decision 10](https://drive.google.com/file/d/1V6zCflzbjqRY8awQ5kcuxI3UfLKwZKi6/view)
- [Door hinge decision 11](https://drive.google.com/file/d/18oxaI2fyrs9V78SJw3tsYGjdCxC7zDNL/view)
- [Flicker decisions 17](https://drive.google.com/file/d/1w1vsxffziby8JjRbIndYWXcHkbcLmzHO/view), [18](https://drive.google.com/file/d/13n5OWdoaV23AC1OnpeKvNXIxvZBbFIlA/view), [19](https://drive.google.com/file/d/1Y5zWtwLfijonc1szXzsLXDZqvjHiGJy3/view)

**Separate development and verification authorities:** [ALFA-1 implementation decision 51](https://drive.google.com/file/d/145oBr-nuj-72FGzp15uzak-9yVAzbfmk/view), [PoC1-specific repair decision 52](https://drive.google.com/file/d/15mMKYRXyCw2X_7URxxfTtecTnZF4GNqH/view), [ALFA-1 independent verification decision 53](https://drive.google.com/file/d/1xHxifMmPotLStJPSNtHX9tQ3_oMu7LL0/view). None authorizes full-game implementation on this branch.

**Maintaining this guide:** when a later express design decision changes the rules, preserve the old source and add a dated amendment or update this derived English reading guide with the exact authority. Do not silently turn technical research or temporary sandbox choices into user decisions.
