# Feature status

Living record of what works, what does not, and what the engine refuses to do.
Update this whenever a feature lands or an issue is found or fixed.

Last updated after reverting the weapon to the IWAD pistol (chunk 2 open again).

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

  Window **24 tics** (~0.8 s) from the press, on both the shield key and the
  parry key. It is deliberately longer than a human tap: at 12 tics a normal
  300-400 ms tap had its own window expire as the button came up, so the held
  shield absorbed the bolt the player had meant to parry. The trade-off: for the
  first 0.8 s of a hold, absorption is suppressed (a bolt that is not on a parry
  course gives no cell, though the damage gate still blocks it). One parry per tap — enforced per *tic* (`parryDoneTic`), because
  the weapon's zero-duration frames can run the shield tick twice in one tic.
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
  of the player, the same floor-plane test the parry uses) is swapped for `RedPlasmaBall` (blue ramp
  192–207 → red ramp 176–191) and scaled to 1.9, so "red and big" means "incoming".
  Only plasma bolt classes are touched — an earlier version matched every missile
  and was silently converting imp fireballs into red plasma bolts.
- **Shield blast**: with the gauge full, primary fire while raised detonates a
  bolt 56 units in front. Short range, no self-damage, shove backwards, splash to
  enemies, costs the 4 charge. Delivered by the **engine's fire event**, not by
  polling: `ShieldHold` carries `A_WeaponReady`, and the `Fire` state diverts to
  `ShieldBlastFire` when the shield is up. Nothing reads buttons any more.
- **Breaking and regeneration**: an explosive bolt (`HeavyPlasmaBall`) stopped by
  the shield destroys it. This is caught in two places: the shield scan bursting
  the bolt, and the damage gate blocking explosive damage. `BreakShield()` on
  `PlasmaPlayer` drops the shield (`shieldHeld = false`, speed restored, parry
  window closed, pending parry dropped), gives the `ShieldBrokenToken` inventory
  marker and sets `shieldBrokenUntil = level.time + 105` — **3 seconds at 35
  tics/second**. Once that time has passed the shield regenerates for **15
  cells**, taken with `ScriptUtil.TakeInventory`; if fewer than 15 cells are held
  it stays broken and tries again every tic until they are. While broken the
  shield cannot be raised and absorption, parry, blast, rush, melee blocking and
  the colour cue are all off; the damage gate blocks nothing. Weapon states test
  the marker with `A_JumpIfInventory`, since a state expression cannot read a
  player field. `ShieldBrokenTick()` runs the timer, called from `ShieldTick` and
  from the battery-gauge overlay so it also ticks while firing. Status messages
  use `A_Print` ("Shield destroyed" / "Shield regenerated (-15 cells)"). Cleared
  at level start.

### Shield explosion rush (built)

With the shield raised and the battery full, the player **lunges** and lets the
explosive charge off. Bound to its own key, which the player assigns (the mod
declares the action and sets no binds).

- **Trigger**: the rush key, pressed while the shield is up and the gauge full.
  The press is **buffered for 40 tics** (~1.3 s): the two keys are separate
  presses and rarely land on the same tic, so the request waits and fires as
  soon as the shield is up and the charge is there. Order does not matter.
- **Movement**: the lunge moves the player in checked **32-unit steps**
  (`CheckMove` then `SetOrigin`), 12 steps to a cap of **384 units**. Velocity
  writes lose to movement input and `A_Warp` will not move a player at all; a
  checked teleport is the only method here that actually goes where it says.
- **Endings**, all three verified in the console log:
  - nothing reached → full **384 units** travelled, then the charge goes off;
  - enemy in reach (72 units, front arc) → stop and detonate on it;
  - something solid → `CheckMove` refuses the step, which counts as reaching a
    wall: stop and detonate.
- **Impact**: the reached enemy takes a **100 damage direct hit**, everything
  nearby takes the normal splash (64 within 112), and the player takes nothing —
  the shield is held up to take the backblast. A 3× bloom, the rocket crack and
  a shake play at the point of impact.
- **Order of the press**: the rush key **first**, then the shield. That is the
  order that works in play (verified by the player), and the 40-tic buffer is
  what makes it possible: the press is remembered while the shield comes up.
  The reverse - holding the shield and then pressing the rush key - is not
  reliable, and is why the buffer exists rather than a same-tic check.

#### Animation notes (for the later pass)

Because the rush key is pressed first, the shield comes up *as* the lunge begins:
the animation should show the shield rising into the movement rather than already
being up and swinging. The lunge is 12 teleport steps of 32 units, so one sprite
frame per step lines up with the movement without any extra timing code. The three
endings (distance, enemy, wall) all detonate at the same point in the sequence, so
the same frames serve all three: shield up, steps, gun up, shield turns to take
the backblast.

- **Cost**: the full 4 charge, taken with `ScriptUtil.TakeInventory` (the action
  function `A_TakeInventory` silently failed outside an action context, which
  left the gauge full some of the time).

### Explosion visuals
- Heavy bolt impact and shield burst expand while fading: scale 0.7 → 3.4, alpha
  0.85 → 0.05 over ~16 tics.
- Additive render style switched on only at the burst, so bolts in flight look
  normal. `PlasmaBloom` uses the same orange explosion set (`PLSO`).
- **Palette match (2026-12-25):** all five plasma sprite sets
  (`PLSS`/`PLSE` blue, `PLSR` red cue, `PLSH`/`PLSO` fire) are snapped by
  `tools/make_bolt_sprites.py` to their matching energy ramps plus white/black;
  all 30 frames are exact `PLAYPAL` colors. They remain RGBA truecolour, so the
  separate colour sets are still needed and engine translations still do not
  apply.

### Weapon sprite set (asset-plan chunk 2) — owner's refined six-frame set (2026-12-25)
The pistol has six installed frames: idle, transition and aim/firing base, plus
three recoil frames (flash, peak, recovery) that are now part of the firing
cycle. The shot now resolves on the flash frame D. This is not the final weapon:
chunk 2 stays open.

| Raw (`graphics/`) | Source | Sprite frame | Source size | Role |
|---|---|---|---|---|
| `6.png` | `gun-03.png` | `PISG A` | 175×135 | idle / running (default) |
| `5.png` | `gun-02.png` | `PISG B` | 180×135 | transition when firing starts |
| `4.png` | `gun-01.png` | `PISG C` | 180×135 | aim / firing base |
| `2.png` | `gun-04.png` | `PISG D` | 180×135 | firing flash, mid recoil |
| `1.png` | `gun-05.png` | `PISG E` | 180×135 | recoil peak, higher than D/F |
| `3.png` | `gun-06.png` | `PISG F` | 180×135 | clean recovery, same height as D |

- **Install (2026-12-25):** `tools/install_gun_frames.py` anchors every frame by
  its visible art, not by the PNG canvas: all six put their visible left edge at
  x=18 in the 320x200 weapon field and their visible bottom at y=168. In the
  current window that leaves about 3 screen pixels between the gun and the
  health digits (health digits end at ~251 px, gun starts at ~254 px). The set
  uses `BASE = 0.85`; gun-02 is enlarged toward the viewer at ×1.12 of the idle
  frame, and the four firing frames C–F use ×1.20. Installed frames are PISG A
  149×115, B 171×129, C/D/E/F 184×138, with `grAb` (-10,-53), (-5,-39) and
  (-4,-30) for C–F. The tool scales in premultiplied alpha with LANCZOS and
  takes `--base`, `--left`, `--bottom`, `--depth2` and `--depth1`; the source
  PNGs are `graphics/gun-03/02/01/04/05/06.png`.
- **Palette-constrained install (2026-12-25):** after the LANCZOS scale, the
  installer snaps every non-transparent pixel to the nearest RGB entry in
  `mod/PLAYPAL` using `tools/palette/match_palette.py` (plain squared RGB
  distance, no dithering) and keeps the alpha channel unchanged. All six
  installed frames are now 100% exact PLAYPAL colors; they use 150–179 distinct
  entries each. They remain RGBA truecolour, not indexed, so engine
  `Translation` support still does not apply. Raw exports and processed
  `graphics/gun-*.png` sources stay full-colour, and the installed sizes and
  `grAb` offsets are unchanged.
- **Raw sources and processing (2026-12-25):** the owner's six high-res exports
  are `graphics/4.png` (aim, 1152×864), `5.png` (transition, 1152×864), `6.png`
  (idle, 1152×888), `2.png` (flash, 1152×864), `1.png` (recoil peak, 1152×864)
  and `3.png` (recovery, 1152×864). The numbers are not chronological:
  `4 → 2 → 1 → 3` is the intended recoil order. `tools/process_gun_raw.py`
  clears faint alpha dust below 8, resamples each to 135 px tall in
  premultiplied alpha with LANCZOS (width follows the aspect: 175 for `6.png`,
  180 for the rest), and writes `gun-03/02/01/04/05/06.png`; `gun.png` equals
  `gun-03.png`. The previous raw idle export `graphics/gun-03-hires.png` has
  been removed from the working tree; it remains in git history and is
  superseded by `6.png`. The old high-res
  eight-frame animation sets (`gun-0001..3.ase`, `PISC`/`PISE`,
  `install_gun_animations.py`) were removed from the repo on 2026-12-25; the
  `.ase` originals are still in the owner's Brainstorming folder and in git
  history. The new recoil frames reuse the PISG D–F letters.
- **State wiring (A–F):** Ready, Select, Deselect and the shield states use
  `PISG A`. `FireShoot` shows `PISG B` for 4 tics, resolves the shot on `PISG D`
  with the charge change on the same zero-duration state, then shows `D` for 1
  tic, `E` for 2 (3 heavy), `F` for 2 (3 heavy) and `C` for 5 (7 heavy). At the
  end of the final C, `A_ReFire` is checked on a zero-duration state: if the
  trigger is held it enters `Hold`/`HeavyHold`; if released the tail plays
  `PISG B` for 4 tics then `PISG A` for 5 tics. `Hold` waits `C 4`, resolves its
  shot on `D`, and runs the same D/E/F/C cycle; `HeavyHold` does the same without
  the wait. `A_GunFlash` is not used; the flash is baked into D, with fading
  smoke/sparks in E and a clean F.
- **Charged gun:** the old orange charged idle loop is gone with
  `PISC`/`plp_gunframe`. The gun stays blue at every charge; the battery gauge
  still shows the charge. A charged version of the new art is not in yet.
- **Timing:** ordinary: B 4 lead-in, the shot resolves on D0, then D 1, E 2,
  F 2, C 5, then `A_ReFire`; on release B 4 and A 5 follow. The held-fire
  interval stays 14 tics (Hold's C 4 wait plus the 10-tic D/E/F/C cycle).
  Explosive: B 4 lead-in, the shot resolves on D0, then D 1, E 3, F 3, C 7,
  then `A_ReFire`; on release B 4 and A 5. The held interval stays 18 tics.
- **Bolt origin:** the firing helper's base lateral offset stays -10.5 now that
  the shot resolves on the flash frame D (raw `2.png`). D's sight/flash axis is
  within about one weapon pixel of C (raw `4.png`) left-to-right, so the lateral
  base did not move. The history of the base: -13.6, then -12.5, then -12.0 after
  the owner asked for 5 screen pixels right, then -10.5 when C's art put its
  sight/bore about 4.9 weapon pixels further right relative to the visible-left
  anchor than the earlier firing frame. At the bolt's first visible frame (about
  50 units out, FOV 90) one weapon-layer x unit is 0.3125 world units, so that
  art shift adds about 1.5 world units. The recalibration here was lateral only;
  the existing bob-only height term is unchanged. The old +7.5 value (meant for
  an earlier gun position) was the cause of the bolts appearing right of the
  pistol. In-flight offsets are unchanged; enemy bolts and parried bolts are
  untouched. If the window or FOV changes a lot, this value may need retuning.
- **Bolt follows the gun bob:** the weapon layer's bob is a render-time offset;
  it does not move the world spawn. When a burst starts `A_WeaponReady` stops
  being called, so the layer's bob decays to centre over several tics while the
  bolt still leaves the fixed spawn. The first shots of a burst can therefore
  sit at a different spot relative to the pistol than later shots. The new
  `FirePlayerBolt` helper reads `PlayerPawn.BobWeapon(0)` at each shot and
  offsets `spawnofs_xy` and `spawnheight` by the current bob. At the bolt's
  first visible frame (about 50 units out, FOV 90), one weapon-layer x unit is
  0.3125 world units and one y unit is 0.375; the ratios are independent of
  resolution and aspect. Enemy and parried bolts are untouched. Autoaim is
  unchanged.
- **Verified:** the six-frame set and the A–F firing wiring compile and load
  clean. All visible pixels in the six installed frames were checked as exact
  PLAYPAL colors; the sizes and offsets still match the install. The shot now
  resolves on D, and D's muzzle/flash axis was compared with C before retaining
  the -10.5 lateral base. The owner playtest confirmed the D-frame projectile
  looks right (2026-12-25); the recoil/bob/Hold behavior with a real held
  trigger and the bob-following helper still need confirmation.

### Palette (asset-plan chunk 1)
- The PK3 carries **its own `PLAYPAL`**: `mod/PLAYPAL`, 768 bytes, 256 RGB
  triples, no header, at the archive root. Ours loads after the IWAD's, so it
  replaces it for every paletted texture, sprite and piece of UI.
- Authored rather than sampled. The 192 free indices are a cold industrial set
  (steel greys, oxide reds, ochres, olive, violet) laid out on Doom's functional
  index ranges, so borrowed art still shades correctly in the meantime. The 64
  reserved indices keep the energy ramps the colour trick already claimed:
  **176–191 red cue, 192–207 blue bolt, 208–223 fire, 232–239 dark ramp,
  240–247 dark rim**.
- Each ramp runs bright → dark with rising index, 16 steps (8 for the two dark
  ramps), so a translation keeps the step it came from. The blue and fire ramps
  are brightness-matched step for step; the separate blue and fire energy sets
  are each snapped to those same ladders.
- Generated by `tools/palette/make-playpal.py`. `--check` fails if a reserved
  range moves, if any ramp stops shading bright → dark, if index 0/4/168/247
  lose their special meaning, or if blue and fire drift apart in brightness.
- **Truecolour art keeps its own colours in the engine** — the `BATT` gauge is
  RGBA with colours sampled from this palette. The installed weapon frames and
  all five plasma bolt/explosion sets are also RGBA, but `install_gun_frames.py`
  and `make_bolt_sprites.py` snap every visible pixel to exact PLAYPAL entries;
  a sprite that needs a `Translation` still has to be indexed with this palette
  embedded.
- **Palette checks (2026-12-25):** all six `PISG` frames and all 30 plasma
  bolt/explosion frames were scanned; every visible pixel is an exact PLAYPAL
  entry, with each bolt set restricted to its energy family. Alpha and sprite
  offsets are unchanged.
- Looks like: borrowed Doom geometry re-tinted to the industrial set — the art
  direction previewed before the chunks that replace that geometry.
- Verified: an all-magenta control palette turned the whole world magenta, so the
  lump really is read from the PK3 root; MAP01 renders in our colours with
  `test.ps1` clean; a bolt in flight and the muzzle flash were seen together on
  MAP01 during the weapon chunk, so the energy ramps are live in the world.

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
| `mod/PLAYPAL` | Our 256-colour palette, 768 bytes at the PK3 root (chunk 1). |
| `graphics/gun.png` | Same frame as `gun-03.png` (the idle source); not itself in the build. |
| `tools/palette/make-playpal.py` | Generates and validates `mod/PLAYPAL`. |
| `tools/palette/match_palette.py` | Snaps an RGBA image to exact PLAYPAL colors, preserving alpha; optional index subset. |
| `tools/make_bolt_sprites.py` | Builds the five bolt/explosion sets, derives colours and snaps them to their energy ramps. |
| `tools/process_gun_raw.py` | Cleans/resamples raw `4/5/6/2/1/3.png` into `gun-01..06.png` sources. |
| `tools/install_gun_sprite.py` | Installs a single weapon PNG as the `PISG` frames. |
| `tools/install_gun_frames.py` | Installs `gun-03/02/01/04/05/06.png` as palette-matched `PISG` A–F with offsets. |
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
