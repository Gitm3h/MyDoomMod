# Feature status

Living record of what works, what does not, and what the engine refuses to do.
Update this whenever a feature lands or an issue is found or fixed.

Last updated after preserving the blue forearm wire and archiving obsolete art (2026-12-28); chunk 2 still open.

---

## Implemented and confirmed working

### Plasma pistol
- Starting weapon. Primary fire launches `FastPlasmaBall`, **double the vanilla
  speed** (50 units/tic instead of 25).
- Every **5th shot** is a `HeavyPlasmaBall`: 20 direct damage, splash 64 within
  112 units, orange-translated sprite, rocket-style decal.
- Battery gauge drawn as a psprite overlay (`BATT[A-E]0`), fixed to the screen
  (no bob, no weapon offset), showing 0–4 charge. Shown and hidden with the
  weapon.
- Charge resets on level change.

### Zombiemen
- Carry the same gun: plasma bolts instead of hitscan pistol shots, and the same
  every-fifth-shot explosive bolt.
- Drop a **SmallCell** (5 charge) on death, not the vanilla clip.
- Death frames repeated in our class so `A_NoBlocking` cannot leak the inherited
  clip drop.

### Shield (hold: right mouse by default; parry: **V** or a quick right-click)
- **No visual yet**: the shield is invisible while held. Its sprite is asset-plan
  chunk 16, owned by the shield and not by the weapon (roadmap decision 6), so
  the mechanic and the art land independently.
- **Input**: driven by `user int plp_shield` in `cvarinfo.txt`, set by the alias
  `+plp_shield` in `keyconf.txt`. Not the weapon's alt-fire — alt-fire makes the
  engine raise a weapon-fire noise alert, which woke monsters across the map.
  `plp_parry` is a one-shot flag set by the parry key (and by every shield
  press), consumed by the weapon to open the parry window; a flag rather than a
  held key so a click shorter than one game tic still registers.
- **Movement**: walking speed while the shield is actually held (actor `Speed`
  halved to 0.5, restored on release). Only while held — an earlier version kept
  the penalty during the post-release parry window and left the player crawling.
- **Damage gate**: a `ShieldGuard` inventory item overrides
  `Inventory::ModifyDamage`. It reads the live input (not a cached flag), finds
  the real attacker from `source`/`inflictor`, and zeroes the damage when that
  attacker is in front. Because it runs before damage resolves, a lethal frontal
  blow cannot kill. Blocked melee spawns a burst at the point of contact.
  A projectile that has already reached the player is judged by **the direction
  it was travelling** (`-att.vel`), not by its position: at contact its position
  equals the player's, the vector is zero, and a zero vector used to read as
  "not in front" and let the hit through.
- **Point-blank**: a bolt fired from touching range hits during its own first
  move and is never seen by the scan, so the damage gate pays it: a blocked
  point-blank bolt gives **1 cell** too (ScriptUtil.GiveInventory, usable
  outside an action context). Explosive bolts pay nothing at any range.
- **Projectile scan**: swept closest-approach test over the next tic, front face
  only. Absorb range 48 units; a plasma bolt gives **1 cell**. `HeavyPlasmaBall`
  is never absorbed — it detonates against the shield (shove, no self-damage,
  splash to everyone else).
- **Deflect**: two numbers, because one radius was doing two jobs:
  - `parryMiss = 28` — how near the bolt's *path* must come to the player, i.e.
    the shield's usable width. A bolt sweeping wider than this was never going to
    hit and cannot be parried. Measured **on the floor plane**: `me.pos` is the
    player's feet and bolts fly at chest height, so a 3D miss distance carries a
    ~40-unit vertical gap. Testing it in 3D made the parry impossible outright.
  - `parryCatch = 130` — how far away the bolt may be when the parry happens, the
    timing window (about two tics of bolt travel).

  Reflect timing: a press only enables a parry for **2–12 tics** after the
  press (~0.06–0.34 s at 35 tps), from both the shield key and the parry key.
  A parry only happens if the bolt comes within the **130-unit** catch range
  during that slice. The older 40-tic `shieldTapUntil` window is still opened by
  a press, but it now only keeps the scan alive and suppresses absorption while
  a tap is being judged; it no longer enables deflection. During that longer
  suppression a bolt that reaches the shield outside the 2–12 tic slice is not
  reflected or absorbed by the projectile scan (the damage gate still blocks it
  while the shield is held, and the point-blank cell rule still applies). One
  parry per tap — enforced per *tic* (`parryDoneTic`), because the weapon's
  zero-duration frames can run the shield tick twice in one tic.
  A parry also grants two tics of protection (`godUntil`).
  The return bolt is **conditional**: the parry is held for two tics and only
  launched if the player took no damage. "No damage" is judged from a hit log
  (`lastHitTic`, written by the damage gate whenever damage is allowed through),
  not from a health snapshot — damage in the same tic is already inside the
  snapshot, which made every parry look clean. If anything hurt the player at or
  after the parry tic, the parry is discarded and no bolt comes back.
- **Colour cue**: `ShieldCue` runs every tic **including while the weapon is
  firing** (it used to be called only from the idle and held states, so bolts
  arriving mid-shot never turned red). A bolt is marked when it is closing within
  **300 units** - not only when it is on course. An on-course gate was tried and
  reverted: it made bolts that were plainly heading at the player arrive
  unmarked, which felt worse than the false positives it removed. An explosive bolt is marked as
  `RedPlasmaBall`. **Explosive bolts are never marked**: they cannot be parried,
  so a cue would promise something that is not on offer, and their own orange
  colour already identifies them. A plasma bolt
  closing within **300 units** **and on course** (its path passing within 36 units
  of the player, the same floor-plane test the parry uses) is swapped for `RedPlasmaBall` (its own red
  truecolor sprite set) and scaled to 1.9, so "red and big" means "incoming".
  Only plasma bolt classes are touched — an earlier version matched every missile
  and was silently converting imp fireballs into red plasma bolts.
- **Shield blast**: with the gauge full, primary fire while raised detonates a
  bolt 56 units in front. Short range, no self-damage, shove backwards, splash to
  enemies, costs the 4 charge. The detonation also shatters the shield and starts
  its 3-second rebuild timer. A successful blast uses the 46-tic (~1.31 s at
  35 tics/second) no-`A_WeaponReady` window for its recoil/rearm animation.
  That is four tics longer than the heavy shot's 42-tic released-to-ready delay
  (the heavy release transition was halved to 4 tics): the gun snaps instantly
  to the glowing hold pose `PICB B` with a **+48 px** weapon-layer recoil for
  **4 tics**, then plays the uncharged ready/flick sequence once while the
  weapon-layer drop eases slowly from 48 to 0 over **32 recovery tics**:
  `PISG B` for **8 tics**, `PIRF C` for **4**, `PIRF D` for **4**, then
  `PISG B` for the remaining **16**. It rests on idle `PISG A` for the final
  **10 tics**. The weapon-layer recoil is tracked by `shieldBlastDrop` and
  returns to zero with the recovery, so the following idle is clean. The
  no-`A_WeaponReady` window still prevents the trigger pull that fired the blast
  from launching an immediate normal bolt.
  The sequence is only entered when the blast actually fires; a fire press with
  a non-full gauge falls back to `ShieldHold` with the shield still up. Delivered
  by the **engine's fire event**, not by polling: `ShieldHold` carries
  `A_WeaponReady`, and the `Fire` state diverts to `ShieldBlastFire` when the
  shield is up. Nothing reads buttons any more.
- **Breaking and regeneration**: an explosive bolt (`HeavyPlasmaBall`) stopped by
  the shield destroys it; the shield's own blast and rush do the same. The
  enemy-bolt case is caught in two places: the shield scan bursting the bolt, and
  the damage gate blocking explosive damage. `BreakShield()` on
  `PlasmaPlayer` drops the shield (`shieldHeld = false`, speed restored, parry
  window closed, pending parry dropped), gives the `ShieldBrokenToken` inventory
  marker and sets `shieldBrokenUntil = level.time + 105` — **3 seconds at 35
  tics/second**. Once that time has passed the shield regenerates automatically;
  the rebuild costs no cells and has no ammo requirement. While broken the
  shield cannot be raised and absorption, parry, blast, rush, melee blocking and
  the colour cue are all off; the damage gate blocks nothing. Weapon states test
  the marker with `A_JumpIfInventory`, since a state expression cannot read a
  player field. `ShieldBrokenTick()` runs the timer, called from `ShieldTick` and
  from the battery-gauge overlay so it also ticks while firing. Status messages
  use `A_Print` ("Shield destroyed" / "Shield regenerated"). Cleared at level
  start.

### Shield explosion rush (built)

With the battery full, the player holds the rush key to flick the gun into the
high-ready pose, then right-clicks within the window to lunge and let the
explosive charge off. Bound to its own key, which the player assigns (the mod
declares the action and sets no binds).

- **Trigger**: press the rush key with four charges and a working shield. The
  rising edge starts a **40-tic window from the key-down** and immediately
  begins the one-shot button flick: `PISR A` for **4 tics**, then `PISR B` for
  **4 tics**. The flick always finishes, even on a tap. Releasing during it
  marks this cycle to return to idle when the flick ends. If the key is still
  held after 8 tics, the shield is intact and the window is open, the gun
  reaches `PISH L` high-ready and the charge orb appears. Releasing the key or
  losing the shield while held returns the gun to idle immediately. When the
  40-tic window expires while V is still held and the shield/charge are intact,
  the two flick frames (`PISR A` then `PISR B`) replay once with the orb hidden,
  then the gun returns to idle; there is no new window, no right-click commit
  and no further repeat. Repeated presses during either flick are ignored; a
  new press is needed after a completed or cancelled cycle. Right-click is
  ignored during both flicks; from `PISH L` onward it commits, raising the
  shield and calling `RushBegin`. Both the rush key and shield key have one-shot
  press flags. If the shield is already held, release and press it again inside
  the window.
- **Button-flick and high-ready art**: the owner supplied the two flick frames
  as Desktop `this.jpeg` and `then this.jpeg`, copied into
  `graphics/rush-flick-1.jpeg` and `graphics/rush-flick-2.jpeg`.
  `tools/install_rush_flick_frames.py` keys the green screen, fills the sight
  lens, scales both to the **120px** base height, then applies a measured 1.13×
  gun-match scale and right/top-aligns the gun to `PISH L`. They are `PISR A`
  and `PISR B`, each 147×136 at `grAb (+5,-78)`, and are shown for 4 tics each,
  once at the start of a cycle. There is no weapon-switch lower or rise in the
  rush; the only weapon-layer motion is the lunge bob and detonation recoil
  described below. The final/highest used high-ready frame remains `PISH L`
  (source frame 12 of the 16-frame arm extension; frames 13–16 are unused),
  139×120 at `grAb (-3,-78)`, the base pose through the hold and the lunge. The
  old `PISH A–K` rise frames are no longer referenced by the rush.
- **Aura and orb**: `RushGlow` starts on the rush-key down and is cleared when
  the arming cycle ends; the explosion takes over its light. The charge orb is
  a separate non-damaging **screen overlay** on layer 9 (`PLOR A–C`, the
  approved gold heavy-bolt frames copied with zero offsets). It is hidden
  during both PISR flick frames (and the one-time replay) and appears only when
  `PISH L` is reached, at the fixed existing final offset **140,81**
  weapon-relative; it does not have a per-frame rise path. The layer uses
  `PSPF_ADDWEAPON`, so the engine adds its **32 px `WEAPONTOP` baseline** and
  follows the gun's additive lunge-bob offset. The orb stays locked to the gun
  through the hold and lunge's bob and is cleared with the pose on release,
  expiry or explosion. The 40-tic expiry replay is silent (no orb). It is never
  a `FastPlasmaBall` and cannot be parried.
- **Movement**: the lunge moves the player in checked **32-unit steps**
  (`CheckMove` then `SetOrigin`), 12 steps to a cap of **384 units**. Velocity
  writes lose to movement input and `A_Warp` will not move a player at all; a
  checked teleport is the only method here that actually goes where it says.
  A `rushDoneTic` guard ensures one 32-unit step per tic even if two
  zero-duration `ShieldTick` calls land in the same game tic.
- **Running feel:** the lunge now bobs the view and gun at twice their normal
  engine rates; these are runtime offsets, not extra sprites. The camera uses
  the ordinary Doom view-bob shape at **36°/tic** (double the normal 18°/tic, a
  10-tic period) with the running amplitude of **±8 units**. The gun uses
  Doom's normal weapon-bob shape at **11.25°/tic** (double the normal
  5.625°/tic) with the normal **16-unit** range; a four-tic ramp-in avoids a
  sideways snap. Each doubles its own normal rate. The layer-9 orb has
  `PSPF_ADDWEAPON`, so it follows the gun's additive weapon-layer offsets and
  stays locked to it. The engine's automatic view and weapon bobs are cleared
  during the lunge so they do not stack. The bob starts with the first lunge
  step and stops on the detonation tic. There is no footfall quake.
- **Endings**, all three verified in the console log:
  - nothing reached → full **384 units** travelled, then the charge goes off;
  - enemy in reach (72 units, front arc) → stop and detonate on it;
  - something solid → `CheckMove` refuses the step, which counts as reaching a
    wall: stop and detonate.
- **Impact and end recoil**: the reached enemy takes a **100 damage direct
  hit**, everything nearby takes the normal splash (64 within 112), and the
  player takes nothing — the shield is held up to take the backblast. The
  detonation also shatters the shield and starts its 3-second rebuild timer. A
  3× bloom and the rocket crack play at the point of impact. Every ending
  (distance, enemy or wall) triggers the same violent recoil at detonation:
  the view snaps upward by **9°** and rolls **7°**, the gun jerks **8 px right
  and 38 px down**, and a **12-intensity, 12-tic** screen quake starts. The
  pitch, roll and weapon kick settle with a small rebound over eight tics; the
  recoil is additive and tracks the amount actually applied, so mouse aim
  during the recovery is preserved and pitch-limit clamping cannot leave
  drift. The screen quake outlasts the pose kick.
- **Order of the press**: the rush key **first**, then the right-click. The shield
  now comes up *with* the lunge at the right-click, so the high-ready window is
  an aiming beat rather than a buffered "press both" gesture. The old 40-tic
  request buffer is gone; it is the new 40-tic high-ready window.

- **Cost**: the full 4 charge, taken with `ScriptUtil.TakeInventory` (the action
  function `A_TakeInventory` silently failed outside an action context, which
  left the gauge full some of the time).

### Bolt travel visuals
- The in-flight bolt now comes from the owner-supplied `graphics/plasma-bolts.png`
  3×3 sheet. Rows are blue `PLSS`, heavy-orange `PLSH` and parry-red `PLSR`;
  columns A–C are the looped animation, 2 tics per frame. Each color row is
  split into dark and bright pixels by an Otsu luminance threshold (blue 139,
  orange 151, red 132); dark pixels get 40% alpha while bright pixels keep the
  source alpha. The red row keeps the sheet's original red; no hue/ramp remap is
  applied. Each cell is resized to 27×27 (about 15% smaller) with the burst
  centred at `grAb` (13,13).
- The sheet's red row is a true red, and its orange row is the heavy-bolt orange;
  no hue rotation is applied. All three sets use the same A-B-C order.
- In-flight bolts use `RenderStyle "Normal"` at alpha 1.0 so the authored
  travel-sprite colors stay crisp. The real glow comes from the attached
  dynamic point light. Death states use additive at alpha 1.0 for impact glow.
  The old death-sheet crops, six-frame travel sets and unused D–F frames were
  removed. `PLSO` remains the blocked-melee bloom.
- `FastPlasmaBall`, `HeavyPlasmaBall` and `RedPlasmaBall` Spawn states now play
  `ABC` loops; the heavy-impact and ordinary-impact death sets are unchanged.
- `mod/GLDEFS` defines the custom dynamic lights and binds them by actor class
  and frame: blue (128,128,255) on `PLSS` A–C, warm orange (255,160,70) on
  `PLSH` A–C and red (255,64,64) on `PLSR` A–C, all radius 84 and attenuated.
  The engine's `lights.pk3` binds its lights to the exact `PlasmaBall` class and
  frames, which these subclasses do not inherit. Frame-bound lights turn off
  automatically when the flight state ends.

### Explosion visuals
- Ordinary plasma impacts and parryable-bolt deaths alternate between two sets:
  - **First death → `PLSE` A–F:** six frames from the **bottom row** of
    `graphics/plasma-death.1.jpeg` (frames 7–12), 48×48 with `grAb` (24,24),
    3 tics each (18 tics). The top row is ignored for its wrong side-on
    perspective.
  - **Second death → `PLSD` A–G:** seven frames 6–12 of
    `graphics/plasma-death.2.jpeg` (its top-right starburst followed by the
    bottom row), 48×81 with `grAb` (24,40), 3 tics each (21 tics).
  `PlasmaPlayer.NextPlasmaImpactAlternate()` advances `plasmaImpactCount` on
  each ordinary `FastPlasmaBall` death; the counter starts at 0, so the first
  impact takes `PLSE` and the second `PLSD`. The count is on the player and is
  saved with the game. It advances for every ordinary plasma bolt, including
  enemy bolts and parried-bolt deaths. `RedPlasmaBall` inherits this Death
  state. `HeavyPlasmaBall` overrides Death with its own `PLSP`/`PLSQ` state and
  does not advance this count. Both branches use additive blending.
- Explosive bolt impacts use the same two burst shapes recolored warm orange at
  **full size**: first heavy impact → `PLSP` A–F (six frames, 80×80, `grAb`
  (40,40)), second → `PLSQ` A–G (seven frames, 80×135, `grAb` (40,67)), 3 tics
  per frame. A separate `heavyImpactCount` on `PlasmaPlayer` starts at 0, so
  heavy impacts alternate `PLSP → PLSQ` independently of ordinary impacts.
  On top of the frame art, both branches add a slight bloom: they start at
  scale 1.10, grow to 1.25, and walk alpha down (to 0.45 on the last `PLSP`
  frame and 0.40 on the last `PLSQ` frame), so the heavy blast keeps expanding
  and fades out. Ordinary impacts stay at scale 1.0.
  `A_Explode(64, 112)` still runs on the first frame of either branch. The
  orange tint is the same hue target as the heavy bolt; the old scaled `PLSO`
  sequence is no longer used by heavy bolts. `PLSO` remains for the
  blocked-melee `PlasmaBloom` reaction.
- Shield blast bursts use `ShieldBlastBloom` / `PLSB`: the owner's updated
  `graphics/shield-blast.jpeg` is sliced row-major into 10 frames of 2 tics
  (20 tics total). Each 320×320 cell is scaled to 144 px inside a 160×160 canvas
  with the outer 7% of the radius faded to black, then played with additive
  blending so the black background drops out and the glow survives.
- Shield rushes use `ShieldRushBloom` / `PLSG`: the owner's dedicated
  `graphics/shield-rush.jpeg` is processed the same way (5×2, 144 px in a
  160×160 canvas, outer 7% fade) and its lower half is masked away, so the
  grounded hemisphere has a flat base at the detonation. The blast sheet is not
  used for the rush. The old extra scaled `PlasmaBloom` spawn at the rush site
  remains removed.
- `ShieldBurstAt` takes a ground flag: heavy-bolt shield hits and the shield's
  own blast use the full sphere, while the rush uses the upper hemisphere.
  Blocked-melee reactions keep the small `PlasmaBloom` / `PLSO` burst.
- Both sets are truecolor 160×160 with `grAb` (80,80), built by
  `tools/make_shield_explosions.py`. The earlier smooth-orb, first-sheet and
  cel-shaded passes are superseded.
- `ShieldBlastBloom` and `ShieldRushBloom` use a warm orange-gold GLDEFS light
  (RGB 255/170/80, radius 144, attenuated) on every `PLSB`/`PLSG` frame. Its
  24-unit height offset is required because these actors are `+NOINTERACTION`,
  which tells UZDoom to skip its usual lift-light-off-the-floor correction.
  The light turns off with the final frame.
- Holding the shield-rush key with a full battery (four charges) arms
  `RushGlow` immediately, before the lunge has started. It is an invisible
  follower at the player's center (+32 height), lit by the warm-gold
  `PLP_RUSH_AURA` GLDEFS light (radius 96, attenuated). The aura is tied to the
  held rush key: releasing it or letting the 40-tic window expire lowers the
  gun and clears the aura. `RushBegin` extends it through a committed lunge,
  and `RushExplode` destroys it after spawning the `ShieldRushBloom`, so the
  carried glow stops as the larger 144-radius blast light takes over. A hold
  without a full battery does not arm the aura. The separate gold charge orb
  appears over the muzzle once the raise completes (see the rush trigger
  bullet above) and is also cleared on the same cancellation paths.

### Weapon sprite set (asset-plan chunk 2) — owner's refined gun set + eight-frame idle loop (2026-12-26; ready/flick frames 2026-12-28)
The pistol has fourteen blue base installed frames: idle, transition, aim/firing
base, three recoil frames (flash, peak, recovery), plus eight idle-loop frames
built from `6.png`. The new ready pose in `5.png` drives `PISG B`, `PICB A` and
`PICB B`. The two additional owner flick frames (`ready.2.png`/`ready.3.png`)
add two blue frames, `PIRF C`/`PIRF D`, and two charged gold frames,
`PICB C`/`PICB D`. It also has nine warm-gold full-charge idle variants (`PISG O`
and `PISG P–W`), the warm-gold charged hold-pose variant `PICB A` and its
pose-native glowing variant `PICB B` (both from transition frame B, used for
the charged hold pulse, charged flick exit and blast recoil), three transition
frames (`PISG X`, `PISG Y`, `PISG Z`), two
heavy-only recoil frames (`PISG [` and `PISG ]`), three heavy-return frames
under the separate `PIHR` sprite name (`A`–`C`), the heavy second-flash frame
`PIHF A`, and two heavy C-pose surge frames under `PIHS` (`A`/`B`), all derived
from the same art by the installer. The first two electricity arcs appear on
the firing flashes; the three biggest surges sit under the gun on the peak and
early return frames; two clean return frames follow; then two smaller surges
sit over the gun on the C pose before the heavy recovery ends. The shot resolves
on the flash frame D, or on the orange pulse X for a heavy shot. This is not the
final weapon: chunk 2 stays open.

| Raw (`graphics/`) | Source (`graphics/generated/`) | Sprite frame | Source size | Role |
|---|---|---|---|---|
| `6.png` | `gun-03.png` | `PISG A` | 175×135 | idle / running (default) |
| `5.png` | `gun-02.png` | `PISG B` | 180×135 | transition when firing starts (new thumb-pressed ready pose) |
| `5.png` | `gun-02.png` | `PICB A` | 180×135 | warm-gold charged hold-pose variant of B |
| `5.png` | `gun-02.png` | `PICB B` | 180×135 | glowing charged hold pose used for the charged hold pulse and shield-blast recoil (`PICB A` + pose-native bloom) |
| `ready.2.png` | `gun-ready-02.png` | `PICB C` | 180×135 | charged ready/flick frame 1 (charged hold intro and charged release exit) |
| `ready.2.png` | `gun-ready-02.png` | `PIRF C` | 180×135 | uncharged ready/flick frame 1 (blast recovery) |
| `ready.3.png` | `gun-ready-03.png` | `PICB D` | 180×135 | charged ready/flick frame 2 (charged hold intro and charged release exit) |
| `ready.3.png` | `gun-ready-03.png` | `PIRF D` | 180×135 | uncharged ready/flick frame 2 (blast recovery) |
| `4.png` | `gun-01.png` | `PISG C` | 180×135 | aim / firing base |
| `2.png` | `gun-04.png` | `PISG D` | 180×135 | firing flash, mid recoil |
| `1.png` | `gun-05.png` | `PISG E` | 180×135 | recoil peak, higher than D/F |
| `3.png` | `gun-06.png` | `PISG F` | 180×135 | clean recovery, same height as D |
| `idle.1.png` | `gun-idle-01.png` | `PISG G` | 175×135 | idle loop frame 1, based on `6.png` |
| `idle.2.png` | `gun-idle-02.png` | `PISG H` | 175×135 | idle loop frame 2 |
| `idle.3.png` | `gun-idle-03.png` | `PISG I` | 175×135 | idle loop frame 3 |
| `idle.4.png` | `gun-idle-04.png` | `PISG J` | 175×135 | idle loop frame 4 |
| `idle.5.png` | `gun-idle-05.png` | `PISG K` | 175×135 | idle loop frame 5 |
| `idle.6.png` | `gun-idle-06.png` | `PISG L` | 175×135 | idle loop frame 6 |
| `idle.7.png` | `gun-idle-07.png` | `PISG M` | 175×135 | idle loop frame 7 |
| `idle.8.png` | `gun-idle-08.png` | `PISG N` | 175×135 | idle loop frame 8 |

- **Install (2026-12-25; idle extended 2026-12-26; firing pose centred 2026-12-26):** `tools/install_gun_frames.py`
  anchors every frame by its visible art, not by the PNG canvas. Idle frames
  put their visible left edge at x=18 in the 320x200 weapon field; the firing
  pose C–F uses a separate x=52 anchor so its bore sits under the crosshair at
  x=160; the transition frame B sits at the midpoint, x=35, so the gun moves in
  two steps each way. The normal anchor is a visible bottom at y=168; the
  recoil frames are dropped below that. In the current window the idle edge
  leaves about 3 screen pixels between the gun and the health digits (health
  digits end at ~251 px, gun starts at ~254 px). The set uses `BASE = 0.85`;
  gun-02 is enlarged toward the viewer at ×1.12 of the idle frame, and the four
  firing frames C–F use ×1.20. Installed frames are PISG A 149×115, B 171×129,
  C/D/E/F 184×138 and G–N 149×115. C uses `grAb` (-38,-30), D/E/F use
  (-38,-34), A/G–N use (-10,-53), and B uses (-22,-39). `PICB A` is the
  charged-gold remap of `gun-02.png` and shares B's geometry and anchor;
  `PICB B` is built from that pose's own charged-energy pixels, with a glow
  bloom around the coil/sight changes rather than the idle-pose additive
  layers. `gun-ready-02.png` and `gun-ready-03.png` use the same transition
  depth and anchor; their uncharged remaps install as `PIRF C`/`PIRF D` and
  their charged remaps as `PICB C`/`PICB D`, all 171×129 with `grAb (-22,-39)`.
  The heavy frames are X
  (-38,-46), `[` (-38,-50) and `]` (-38,-42); the heavy-return `PIHR` frames are
  A `(-38,-46)`, B `(-38,-38)` and C `(-38,-34)`; the second-flash `PIHF A` is
  `(-38,-46)`, the same 16 px drop as X; the C-pose surge frames `PIHS A` and
  `PIHS B` use C's `(-38,-30)` anchor. The
  tool scales in premultiplied alpha with LANCZOS and takes `--base`, `--left`,
  `--fire-left`, `--bottom`, `--depth2`, `--depth1` and `--recoil-drop`; the
  source PNGs are `graphics/generated/gun-03/02/01/04/05/06.png`
  and `gun-idle-01..08.png`. The installed frames are truecolor RGBA and are not
  palette-constrained.
- **Recoil drop (2026-12-25; heavy kick 2026-12-26):** `install_gun_frames.py`
  pulls the normal firing frames D/E/F down 4 virtual pixels via
  `--recoil-drop` (default 4), while C remains at its normal height and resets
  the weapon when the firing cycle returns to it. The heavy shot gets its own
  deeper recoil: X (the heavy flash) and the one-tic second flash `PIHF A` drop
  16 px, and the heavy peak `[` drops 20 px. The return then climbs through
  `PIHR A` at 16 px, `]` at 12 px, `PIHR B` at 8 px, `PIHR C` at 4 px and finally
  C at 0. These are vertical sprite `grAb` offsets only, not repaints of the PNG
  pixels. The projectile spawn offsets are unchanged.
- **Heavy-shot effect layers (2026-12-27, rebuilt from the full grid):** the
  owner's new electricity grid is `graphics/source/electricity-8panel.png`
  (eight panels in four columns by two rows). Panels 4 and 5 are the same bolt
  layout, so panel 5 is dropped; all seven unique panels are active. The
  full-frame 184×138 overlay sources in `graphics/source/heavy-arcs/` were
  rebuilt from the whole 336×378 grid cells at 28% scale (94×106) so the
  complete glow is retained while the effects are much smaller:
  `first.png` (panel 1), `first2.png` (panel 2), `big1.png`–`big3.png` (panels
  3, 4 and 6) and `small1.png`–`small2.png` (panels 7 and 8). `first.png` is
  over `PISG X`, `first2.png` over `PIHF A`; `big1`–`big3` are **under** the gun
  on `PISG [`, `PIHR A` and `PISG ]`; `PIHR B`/`PIHR C` are clean; and
  `small1`/`small2` are **over** the gun in the `PIHS A`/`PIHS B` C-pose frames.
  The earlier 4-panel `electricity.png` is no longer used by the installer; it
  is archived in the Desktop `Brainstorming/Repo Archive/2026-12-28` cleanup.
  The owner supplied `graphics/source/2nd.flash.png` for the second flash. The
  convenience copy `full-recoil.png` moved to that same archive in the
  2026-12-28 cleanup; the installed heavy peak sprite remains the reference.
- **Raw sources and processing (2026-12-25; ready/flick frames 2026-12-28):** the
  owner's six high-res pose exports are `graphics/4.png` (aim, 1152×864),
  `5.png` (the current thumb-pressed ready pose, 1152×864), `6.png` (idle,
  1152×888), `2.png` (flash, 1152×864), `1.png` (recoil peak, 1152×864) and
  `3.png` (recovery, 1152×864); the two additional ready-flick frames supplied
  as Desktop `6.png`/`7.png` are `ready.2.png` and `ready.3.png` (both
  1152×864). The old `5.png` art is only in git history. The eight idle-loop
  frames are direct Aseprite PNG exports supplied by the owner as
  `idle.1.png`–`idle.8.png` (all 1152×888, based on `6.png`). The owner copied
  those idle exports into `graphics/` on 2026-12-26 after hand-cleaning AI drift;
  those PNGs are the active idle input. `graphics/source/idle.ase` is
  kept only as an editable reference and is not part of the active pipeline.
  The numbers are not chronological: `4 → 2 → 1 → 3` is the intended recoil
  order. `tools/process_gun_raw.py` clears faint alpha dust below 8, resamples
  each to 135 px tall in premultiplied alpha with LANCZOS (width follows the
  aspect: 175 for `6.png` and the idle frames, 180 for the rest), and writes
  `graphics/generated/gun-03/02/01/04/05/06.png`,
  `graphics/generated/gun-ready-02.png`, `graphics/generated/gun-ready-03.png`
  and `graphics/generated/gun-idle-01..08.png`. The previous raw idle export `graphics/gun-03-hires.png` has
  been removed from the working tree; it remains in git history and is
  superseded by `6.png`. The old high-res
  eight-frame animation sets (`gun-0001..3.ase`, `PISC`/`PISE`,
  `install_gun_animations.py`) were removed from the repo on 2026-12-25; the
  `.ase` originals are still in the owner's Brainstorming folder and in git
  history. The new recoil frames reuse the PISG D–F letters.
- **State wiring (A–Z plus `[`/`]`, `PIHR`, `PIHF`):** `Select` and `Deselect` show `PISG A`. `Ready` runs the
  per-tic shield work and jumps to `ReadyIdle`, which cycles
  `PISG G/H/I/J/K/L/M/N` on a 2-tic clock. With full charge `ReadyIdle` jumps to
  `ChargedIdle`; when the charge has just become full, `UpdateChargeTransition`
  plays `PISG Y` for two idle tics and `PISG Z` for two, then `ChargedIdle`
  cycles the orange `PISG P–W` loop. Both loops use `UpdateGunIdleFrame` via the
  `plp_gunframe` cvar; the transition is latched once by `plp_chargeprev` and
  `plp_chargefade` and is cleared by `ClearChargeOnNewLevel`. Each normal idle
  state is one tic and returns through `Ready`, so the per-tic shield work still
  runs. While the shield is held, `ShieldHoldLoop` runs `ShieldCue`/`ShieldTick`
  and mirrors the same idle, charged and Y/Z transition labels via the
  shield-specific `ShieldIdleFrame*`, `ShieldChargedFrame*` and
  `ShieldIdleTransition*` states for the first **half second** (18 tics at
  35 tps, ~0.51s); those return to `ShieldHoldLoop` instead of `Ready`, which
  avoids calling `RaiseShield` every frame. After that detection, `ShieldHoldLoop`
  jumps to `ShieldHoldPoseCheck`. With a full battery it enters
  `ShieldHoldChargedPoseCheck`, which plays `PICB A` (4 tics), `PICB C` (4) and
  `PICB D` (4), then alternates every 2 tics between `ShieldHoldChargedPose`
  (`PICB A`) and `ShieldHoldChargedGlow` (`PICB B`); with a partial battery it
  enters `ShieldHoldPose` (`PISG B`). The chosen state holds the idle-to-fire
  transition art with `A_WeaponReady` until the shield is released.
  `ShieldHoldVisualReady` uses `shieldHoldStartTic` (set by `RaiseShield`, not
  by a V parry), so a quick tap never shows the pose and a parry while holding
  does not reset it. The shield's own 40-tic tap/absorb window is unchanged;
  this half-second delay is pose detection only. On release, `ShieldOff`
  normally goes `LowerShield()` → `Ready`. If the charged hold pose had been
  active and the shot is still full, `ShieldOff` instead branches to
  `ShieldChargedOff`, which plays `PICB C` for 4 tics → `PICB D` for 4 tics
  (no initial ready delay) and returns to `Ready` at the charged idle loop;
  the charge remains full. This exit runs on a normal release or a shield break
  while the charged pose was active. `shieldChargedPoseActive` records that
  state and is cleared by `LowerShield`/`RaiseShield` and in `ShieldBlastNow`.
  A plain, uncharged or short hold keeps the normal exit. Each shield frame
  still carries `A_WeaponReady` so the blast fire event keeps working.
  `PISG A` remains the static blue idle fallback used by shield entry/cooldown
  and the firing-return tails. `PISG O` (the static warm-gold idle) and the old
  `PISH A–K` rise frames are no longer referenced by the rush. `FireShoot` shows
  `PISG B` for 4 tics, resolves the shot on
  `PISG D` (or `PISG X` for a heavy shot) with the charge change on the same
  zero-duration state. A normal shot then shows `D` 1, `E` 2, `F` 2 and `C` 5.
  A heavy shot shows `X` 1, `PIHF A` 1, `[` 5, `PIHR A` 4, `]` 4, `PIHR B` 4,
  `PIHR C` 4, `PIHS A` 4, `PIHS B` 4 and a final `C` 1. `first.png` sits over X
  and `first2.png` over PIHF; `big1`–`big3` are under the gun on `[`, `PIHR A`
  and `]`; `PIHR B`/`PIHR C` are clean; and `PIHS A`/`PIHS B` are the C pose
  with `small1`/`small2` over the gun. The last C tic is clean. At the end of
  it, `A_ReFire` is checked on a zero-duration C state: if the trigger is held
  it enters `Hold`/`HeavyHold`; if released the normal tail plays `PISG B` for
  4 tics then `PISG A` for 5, while the heavy tail plays B 4 (halved from 8)
  and A 6. `Hold` waits `C 4`, resolves its shot
  on `D` (or `X` for `HeavyHold`), and runs the D/E/F/C cycle (or the heavy
  cycle). `A_GunFlash` is not used; the flash is baked into D, with fading
  smoke/sparks in E and a clean F.
- **Charged gun (warm-gold idle + heavy-shot pulse):** the old orange charged art
  (`PISC`/`PISE`) is gone. `install_gun_frames.py` remaps saturated blue hues to
  a warmer gold matched to the shield blast/rush palette — deeper red-orange in
  the dark channels and gold highlights, with saturation raised toward the
  explosion's hot filaments. The blue wire on the forearm gauntlet is hardware,
  not plasma, and is excluded from that remap: `tools/make_forearm_wire_masks.py`
  builds per-source masks in `graphics/source/forearm-wire/` from the bright
  cyan wrist-end component, and the installer leaves those pixels blue in the charged
  idle, `Y/Z`, hold, flick, and heavy-shot frames. This derives `PISG O` (static fallback) and
  `PISG P–W` (the eight loop frames) from the blue idle sources. At charge 4 the
  next shot is explosive: `ReadyIdle` fades `Y → Y → Z → Z` then runs the gold
  loop, and the charged shield hold uses that same transition and gold loop
  during the initial half-second pose detection. After it, the full-charge hold
  plays `PICB A`/`PICB C`/`PICB D` at 4 tics each, then alternates every 2 tics
  between `PICB A` and the pose-native glowing `PICB B` (or blue `PISG B` if
  the charge is not full). Releasing or breaking the charged hold without the
  blast plays `PICB C` 4 tics and `PICB D` 4 tics, then returns to charged idle
  with the charge retained. A successful shield blast switches instantly to the
  glowing `PICB B` at +48 px recoil, plays the uncharged ready/flick sequence
  once during the 32-tic slow rise (`PISG B` 8, `PIRF C` 4, `PIRF D` 4, then
  `PISG B`), and returns to idle with a 10-tic tail, four tics longer than the
  heavy shot's 42-tic released-to-ready delay. The shield's own 40-tic tap
  window still applies. The heavy shot swaps the one-tic D display for `PISG X`,
  an orange D remap plus the owner's additive `orange.pulse.png` layer, and
  follows it with `PIHF A`; the flashes now carry the first two grid arcs over
  the gun and keep the previous orange remap. `PISG Y`/`Z` add the owner's
  `Y.additive.png` and `Z.additive.png` layers over one-third and two-thirds
  gold idle mixes.
  Normal firing frames B–F stay blue, and the battery gauge still shows the
  charge. The `plp_gunframe` cvar drives the same eight-frame clock for both idle
  loops. Additional hand-painted charged variants remain future owner-led work.
- **Timing:** ordinary: B 4 lead-in, the shot resolves on D0, then D 1, E 2,
  F 2, C 5, then `A_ReFire`; on release B 4 and A 5 follow. The held-fire
  interval stays 14 tics (Hold's C 4 wait plus the 10-tic D/E/F/C cycle).
  Explosive: B 4 lead-in, the shot resolves on X0, then X 1, `PIHF A` 1, `[` 5,
  `PIHR A` 4, `]` 4, `PIHR B` 4, `PIHR C` 4, `PIHS A` 4, `PIHS B` 4, C 1, then
  `A_ReFire`. The 9-tic C hold is split 4/4/1 without changing its total. The
  second flash takes one tic from the old 6-tic peak hold, so the heavy recovery
  stays 32 tics. On release the heavy tail runs B 4 (halved from 8) and A 6; if
  held, Hold's C 4 follows. The held interval to fire again remains 36 tics;
  the released delay falls from 46 to 42 tics. A 2026-12-29 harness verified the
  B 4 and 42-tic release on both the tap-fire and held-heavy paths; owner
  playtest is pending.
- **Bolt origin (centred 2026-12-26; offsets adjusted 2027-01-02):**
  `FirePlayerBolt` uses a fixed **-1 map-unit lateral base** plus the current
  bob, so horizontally the shot starts 1 map unit left of the firing pose's
  bore. That base was zero from the 2026-12-26 centring and was set to -1 on
  2027-01-02. The earlier base history was -13.6, then -12.5, then -12.0 after
  the owner asked for 5 screen pixels right, then -10.5 when C's art moved its
  sight/bore further right; those offsets compensated for the off-centre firing
  pose and are gone. The old +7.5 height value, meant for an earlier gun
  position, also remains gone. In-flight offsets are unchanged; enemy bolts and
  parried bolts are untouched. If the window or FOV changes a lot, the alignment
  may need retuning.
- **Bolt follows the gun bob:** the weapon layer's bob is a render-time offset;
  it does not move the world spawn. When a burst starts `A_WeaponReady` stops
  being called, so the layer's bob decays to centre over several tics while the
  bolt still leaves the fixed spawn. The first shots of a burst can therefore
  sit at a different spot relative to the pistol than later shots. The new
  `FirePlayerBolt` helper reads `PlayerPawn.BobWeapon(0)` at each shot and adds
  the current bob to both `spawnofs_xy` and `spawnheight`, on top of their fixed
  bases. At the bolt's first visible frame (about 50 units out, FOV 90), one
  weapon-layer x unit is 0.3125 world units and one y unit is 0.375; the ratios
  are independent of resolution and aspect. Enemy and parried bolts are
  untouched. Autoaim is unchanged.
- **Player bolt spawn offsets (2027-01-02):** both the normal and heavy player
  bolts add **+10 map units** to `spawnheight` and start **1 map unit left**
  through the lateral base, on top of the existing bob terms. Projectile speed,
  autoaim, splash, enemy plasma-zombie bolts and already-flying/parried bolts
  are unchanged. A harness logged `lateral=-1.000` and `height=10.000` with
  `bobx`/`boby` zero for both normal and heavy shots; owner playtest is pending.
- **Verified:** the 28-frame `PISG` set, the three `PIHR` heavy-return frames,
  the `PIHF A` second heavy flash, the `PIHS A`/`PIHS B` C-pose surge frames, the
  under/over heavy electricity frames, the new 8-panel electricity grid and the
  seven active full-glow arc overlays (panel 5's duplicate omitted), the new
  current owner-sheet shield blast and dedicated rush-sheet upper-hemisphere sets, the three-frame travel loop `PLSS`/`PLSH`/`PLSR` from `plasma-bolts.png`, the alternating ordinary-plasma `PLSE`/`PLSD` sets from `plasma-death.1.jpeg` and frames 6–12 of `plasma-death.2.jpeg`, the full-size orange heavy `PLSP`/`PLSQ` sets, the `PISH` high-ready raise/hold set and `PLOR` orb overlay, the orange
  charged idle variants, the
  X/Y/Z transition frames, the heavy `[`/`]` recoil frames, the firing anchor
  and the A–Z plus `[`/`]` wiring compile and load clean (2026-12-27). A local 2026-12-26
  gameplay capture with the centred firing pose shows the crosshair inside the
  optic and the muzzle directly under it. The owner confirmed the D-frame projectile and the original four-frame idle
  loop on 2026-12-25, supplied the remaining four idle frames, and on 2026-12-26
  hand-cleaned AI drift and supplied direct Aseprite PNG exports; those PNGs are
  the active idle input. The centered firing pose, the warm-gold idle pulse/fade,
  the cleaned eight-frame loop, the 4 px recoil drop, recoil/bob/Hold behavior
  and the bob-following helper still need a playtest with a real trigger. The
  ready-pose flick pass was verified in-engine on 2026-12-28 by frame logging and
  owner playtest: full-charge hold plays 4-tic `PICB A`/`PICB C`/`PICB D` then
  the 2-tic pulse; charged release plays `PICB C`/`PICB D` with the charge still
  at 4; and blast recovery plays the uncharged sequence once, no loop.

### Palette (asset-plan chunk 1; reopened)
- The owner rejected the authored `PLAYPAL` on 2026-12-25. The PK3 no longer
  ships a custom palette: borrowed paletted textures, sprites and UI use the
  IWAD's stock Doom palette. Owner-made sprites are RGBA truecolor and render
  their own colours.
- The previous palette file, generator, matching tool and the palette snaps on
  the gun and plasma art were removed from the working tree. They remain in git
  history (`e306b63` through `909cfa5`); do not restore that design.
- A replacement palette is still wanted for a standalone release. It is
  owner-led and deferred; no new reserved ranges or palette design are assumed
  until the owner defines one.
- **Verified (2026-12-25):** the rebuilt PK3 contains no `PLAYPAL` and loads
  MAP01 clean with the IWAD palette. The restored `PISG` and plasma sprites are
  back to full truecolor RGBA.

---

## Known issues / not working

| Issue | Status |
|---|---|
| Shield blast has no line-of-sight check | It can detonate through a thin wall edge. |
| Parry grants two tics of full immunity | Short enough to be imperceptible, but it is a guarantee layered on top of the directional test rather than a clean directional result. |
| Parry cancellation is conservative | If a *different* enemy damages the player during the two-tic resolve window, the parry is cancelled and no bolt is returned, even though that parry itself was fine. |

Two former entries here were not bugs and have moved to where they belong:

- **Deflection aims straight back** — parked, not open: `docs/parking-lot.md`,
  "Aim deflection at the shooter".
- **Blocked by the front-face test only** — intended behaviour, not a defect:
  `docs/roadmap.md` decision 2 ("blocking is front-face only, so the way to die is
  to be surrounded").


---

## Engine constraints discovered (all verified the hard way)

1. **Virtual overrides hang actor loading in some cases.** Overriding `Tick` or
   `DamageMobj` on our `PlayerPawn`, and `PostBeginPlay` on a projectile, freeze
   the engine at `LoadActors: Load actor definitions` with no error message. The
   same functions exist and `ModifyDamage` overrides fine, so the hang is about
   how they are declared or called, not about the functions being unavailable.
2. **`SpecialMissileHit` exists**: `virtual int SpecialMissileHit(Actor victim)`.
   The earlier "does not exist" note was a probe declared with `bool`.
3. **`ModifyDamage` exists**: `virtual void ModifyDamage(int damage, Name
   damageType, out int newdamage, bool passive, Actor inflictor, Actor source,
   int flags, double angle)` in `zscript/actors/inventory/inventory.zs`.
   `passive` means "this actor is taking damage". This is the only working way to
   see the real attacker and to stop a lethal blow.
4. **`A_ReFire` in an alt-fire loop freezes the engine** once the button is
   genuinely held (~700 tics in). Poll `GetPlayerInput(MODINPUT_BUTTONS, -1)`.
5. **`A_GiveInventory` crashes outside `Fire`/`AltHold`** — it works from `Fire`
   and the shield's held state, not from `Ready`, `Select` or `AltFire`.
6. **Weapon state functions do not originate at the player**: `Spawn` inside them
   puts the actor at the weapon's origin.
7. **Writing `player.cmd.forwardmove` has no effect** (the struct is copied);
   halving `mo.speed` is what actually slows the player.
8. **Zero-duration weapon frames can execute twice within one game tic** when a
   `Loop` returns to them. Any per-tic action must be idempotent per *tic*.
9. **`Actor.Translation` is a `TranslationID`, not a string**, so a projectile
   cannot simply be recoloured at runtime; swapping in a variant class is the
   practical route.
10. **Bound keys can drive behaviour without the alt-fire penalty**: an alias
    bound to a key can `set` a CVar (`user int` in `cvarinfo.txt`), which the
    weapon polls. This avoids the engine's weapon-fire noise alert.
11. **`user` CVars persist between sessions**, so a shield left held on quit
    starts the next session held.
12. **No damage-direction API for the shield's own state**: `DamageSource` and
    `DamageAngle` are internal names, not ZScript identifiers. `ModifyDamage`'s
    `source`/`inflictor`/`angle` parameters are the supported route.
13. **`GetPlayerInput(MODINPUT_BUTTONS, -1)` is a bot interface.** For the local
    player it returned a constant, `33554432` (bit 25), which contains neither
    `BT_ATTACK` (bit 0) nor `BT_ALTATTACK` (bit 5), so polling for the fire
    button can never work. The reliable route is to let the engine deliver the
    press: put `A_WeaponReady` in the state and branch from the `Fire` state.
14. **`player.cmd.buttons` returned the same constant**, so it is not a
    substitute for a real fire event either.
15. **`Loop` returns to the most recent state label, not to the start of the
    state.** `ShieldHold:` followed by `ShieldHoldLoop:` means `Loop` re-enters
    `ShieldHoldLoop`, skipping everything above it. The shield's per-tic work was
    written under `ShieldHold`, so it ran **once** when the shield was raised and
    never again: the colour cue stopped updating, and absorb, parry and the shield
    scan all stopped running while the shield was held. Everything that must tick
    every frame belongs under the label `Loop` actually returns to.
    `tools/check_states.py` prints what each `Loop` will return to - read it after
    adding or moving any state. This bit twice: the shield's tick, and the test
    zombie's `ZombieHeavyShot`, which returned to itself and fired explosive bolts
    forever.
16. `BlockThingsIterator` from a weapon state returns nothing useful; use
    `ThinkerIterator` plus explicit distance tests. Never `Destroy()` or `Spawn()`
    inside a `ThinkerIterator` loop — collect first, then act.
16. **Command-line `+` commands run before initialisation finishes**, so they
    cannot be used to observe the running game: `+map map01` defers the level
    load, but `+quit` and `+screenshot` execute at once and the process is gone
    ~2 s in, long before MAP01 exists. `+wait` does not defer them either.
    Capture or measure by starting the game normally and grabbing the window.
    Two traps on the way: a config directory the process cannot write makes it
    open a modal "UZDoom configuration not saved" dialog that blocks shutdown
    (pass `-config <path>` inside the repo), and a fullscreen Vulkan window
    screen-captures as a stale frame — run it windowed
    (`-width 800 -height 500 +set vid_fullscreen 0`).

---

## Pending requests


- Absorb point-blank bolts for a cell. *(done - see above)*
- Aim deflections at the shooter once bolts carry a shooter pointer.
- Line-of-sight check on the shield blast.
- Consider a side-arc absorption so bolts at the shield's edge count.

---

## Debugging

Diagnostics are compiled in but silent. Nothing prints during normal play; turn
them on when investigating:

```
set plp_debug 1
```

Lines are prefixed `DBG` and cover the things that took longest to diagnose:
damage entering the gate and what blocked it, rush start and which ending fired
(with distances), parry cancellation, deflection, the shield blast, and level
resets.

The value of this is procedural, not cosmetic: during the work on this mod almost
every wrong turn came from theorising instead of measuring, and the two bugs that
were actually solved (the rushed explosion's distance, the blast's trigger) were
solved within two rounds of having numbers in the log. Diagnostics that had to be
added and removed by hand cost a build cycle each time, which discouraged using
them. Now they cost nothing.

Two related findings worth remembering, both recorded above as constraints:
`GetPlayerInput(MODINPUT_BUTTONS)` and `player.cmd.buttons` do not report the
local player's buttons, so anything input-related has to come from the engine's
own events.

## Where everything lives

| Path | Contents |
|---|---|
| `mod/zscript.txt` | The whole mod: actors, weapon, shield, HUD gauge. |
| `mod/keyconf.txt`, `mod/cvarinfo.txt` | Shield and parry bindings, CVars. |
| `mod/mapinfo.txt` | Player class. |
| `mod/sprites/BATT[A-E]0.png` | Battery gauge frames. |
| `graphics/` | Raw owner exports at the top level: `1..6.png` (gun poses; `5.png` is the current thumb-pressed ready pose), `ready.2.png`/`ready.3.png` (the new ready-flick frames, from Desktop `6.png`/`7.png`), `idle.1..8.png` (idle frames), `shield-blast.jpeg` (5×2 blast sheet), `shield-rush.jpeg` (5×2 rush sheet), `plasma-death.1.jpeg` (6×2; bottom row is `PLSE`), `plasma-death.2.jpeg` (6×2; frames 6–12 are the `PLSD` alternate), `plasma-bolts.png` (3×3 travel sheet: rows blue/orange/red, columns A–C), `high-ready.jpeg` (accepted Gemini high-ready render), `high-ready-raise.ase` (owner's remade 16-frame whole-arm extension; the rush uses frame 12 as `PISH L`), `high-ready-raise-0..15.png` (its exported frames; no white markers), and `rush-flick-1.jpeg`/`rush-flick-2.jpeg` (button-flick inputs from Desktop `this.jpeg`/`then this.jpeg`). |
| `graphics/generated/` | Processed gun sources `gun-01..06.png`, `gun-ready-02/03.png` and `gun-idle-01..08.png` installed by the tools. |
| `graphics/source/` | Editable/reference art: battery and bolt `.aseprite` files, `idle.ase`, `battery-layers.png`, the old palette `preview.png`, the active glow/arc layers, and the forearm-wire masks in `forearm-wire/`. |
| `tools/make_bolt_sprites.py` | Builds only `PLSO A–E` (blocked-melee bloom) now; travel bolts are cut from `plasma-bolts.png` and the ordinary/heavy impact sets from the plasma-death sheets by the other tools. |
| `tools/make_bolt_travel_sprites.py` | Cuts the 3×3 `graphics/plasma-bolts.png` sheet into `PLSS`, `PLSH` and `PLSR` A–C at 27×27 (rows: blue/orange/red; columns: A–C). |
| `tools/make_plasma_death_sprites.py` | Builds `PLSE` A–F (48×48) and full-size orange `PLSP` A–F (80×80) from the bottom row of `graphics/plasma-death.1.jpeg`, plus `PLSD` A–G (48×81) and full-size orange `PLSQ` A–G (80×135) from frames 6–12 of `graphics/plasma-death.2.jpeg`. |
| `tools/make_shield_explosions.py` | Slices `graphics/shield-blast.jpeg` into `PLSB` and `graphics/shield-rush.jpeg` into the upper-hemisphere `PLSG` sets used by `ShieldBlastBloom` and `ShieldRushBloom`. |
| `tools/process_gun_raw.py` | Cleans/resamples raw `4/5/6/2/1/3.png`, `ready.2/3.png` and `idle.1..8.png` into `graphics/generated/gun-01..06.png`, `gun-ready-02/03.png` and `gun-idle-01..08.png`. |
| `tools/install_gun_sprite.py` | Installs a single weapon PNG as the `PISG` frames. |
| `tools/make_forearm_wire_masks.py` | Builds the per-source forearm-wire masks from the raw gun exports so the blue forearm wire stays blue in charged and heavy-shot art. |
| `tools/install_gun_frames.py` | Installs the `graphics/generated` sources as truecolor `PISG` A–N, derives the warm-gold charged idle set `PISG O/P–W`, the charged hold-pose variant `PICB A`, its pose-native glowing variant `PICB B`, and the two flick variants `PICB C/D` and `PIRF C/D` from ready frames B and `gun-ready-02/03`, preserves the blue forearm wire through the forearm-wire masks, and transition frames `PISG X/Y/Z` from `graphics/source` glow layers, adds the heavy-only `PISG [`/`]` frames, `PIHR A–C` return steps and `PIHS A`/`PIHS B` C-pose surges at the appropriate layers, composites the second flash and heavy under/over arcs, and applies the normal 4 px firing-frame drop. |
| `tools/install_high_ready_frames.py` | Builds the `PISH` high-ready frames from the exported `graphics/high-ready-raise-0..15.png` remade frames: keys the green, fills the sight lens, removes border strips, selects source frames 1–12 and scales them together so frame 12 is the locked 120px high-ready height, and writes A–L. The current shield rush uses only `PISH L` (source frame 12, 139×120, grAb (-3,-78)); `PISH A–K` are retained from the old rise and are no longer referenced. Frames 13–16 are not used. Also copies the gold heavy-bolt frames to offset-zero `PLOR A–C` for the charge-orb overlay. |
| `tools/install_rush_flick_frames.py` | Builds the two rush button-flick sprites from `graphics/rush-flick-1.jpeg`/`rush-flick-2.jpeg`: keys the green, fills the sight lens, scales to the 120px base height, applies the 1.13× gun-match scale and right/top-aligns the gun to PISH L. Writes `PISR A`/`PISR B` (147×136, grAb (+5,-78)). Run after `install_high_ready_frames.py`. |
| `docs/feature-status.md` | This file. |
| `docs/roadmap.md` | Long-term plan and phase gates. |
| `docs/asset-plan.md` | Every borrowed asset, split into workable chunks. |
| `docs/test-actors.md` | Test-only actors (`test-zombie`), and that they must not ship. |
| `docs/references.md` | Reference library and default-script extraction. |
| `docs/uzdoom-research.md` | Engine research notes. |
| `docs/shield-deconstruction.md` | Shield design notes. |
| `build.ps1`, `test.ps1`, `run.ps1` | Build, headless load test, run. |
| `docs/process.md` | How we work: rituals, done criteria, what not to do. |
| `docs/parking-lot.md` | Ideas deliberately not being built yet. |
| `docs/regression-checklist.md` | The ten checks to run before a tag. |
| `tools/status.ps1` | One-screen project status. |
| `dist/` | Build output (gitignored). |
