# Changelog

Releases before this changelog existed were tagged `v0.1`, `v0.2` and `v0.3` by
commit; the sections below describe the mod's features, and the working rush
checkpoint carries its own tag.

## Player bolt spawns raised 10 map units and shifted 1 left (working, 2027-01-02)

**Changed**

- Both the normal and heavy bolts fired by the player now add a fixed **+10
  map units** to `spawnheight` and start **1 map unit left** through the
  lateral base, on top of the existing gun-bob terms. Projectile speed,
  autoaim, and splash behavior are unchanged.
- Enemy plasma-zombie bolts and already-flying/parried bolts keep their
  current spawn positions.

## Heavy-shot release transition halved (working, 2026-12-29)

**Changed**

- The heavy shot's release transition `PISG B` is now **4 tics** (was 8) in
  both the tap-fire and held-heavy release paths. The 32-tic heavy recoil, the
  final `C` tic, the `PISG A` 6-tic idle tail, and the normal-shot `B` 4 /
  `A` 5 tail are unchanged.
- The heavy shot's released-to-ready delay drops from **46 to 42 tics**. The
  held-fire interval remains 36 tics. The shield-blast rearm delay remains
  46 tics, now four tics longer than a released heavy shot.

## Shield-rush lunge bob and violent end recoil (working, 2026-12-29)

**Added**

- The shield-rush lunge now bobs the view at twice the engine's normal
  view-bob rate (36°/tic, 10-tic period, ±8 units) and the gun at twice its
  normal weapon-bob rate (11.25°/tic, 16-unit range, four-tic ramp-in). The
  charge orb follows the gun's additive weapon-layer bob through
  `PSPF_ADDWEAPON`, so the two stay locked together. The bob runs only during
  the lunge and stops at detonation.
- Every rush ending (full distance, enemy or wall) now starts a violent
  detonation recoil: the view snaps up 9° and rolls 7°, the gun kicks 8 px right
  and 38 px down, and a 12-intensity, 12-tic screen quake runs. The pitch, roll
  and weapon kick settle with a small rebound over eight tics, then normal aim
  and bobbing resume. The recoil tracks what it actually applied, so aim made
  during recovery is preserved and pitch clamping leaves no drift.

## Shield-rush button flick (working, 2026-12-29)

**Changed**

- The shield rush no longer lowers the gun off-screen or raises it through the
  old high-ready set. The rush key now plays a one-shot button flick: `PISR A`
  for 4 tics, then `PISR B` for 4 tics, then holds the highest high-ready pose
  `PISH L`. The flick does not loop, and the 40-tic window still runs from the
  initial key-down.
- The charge orb is hidden until the flick finishes. It then appears at the
  existing final high-ready offset (140,81) and stays there through the hold
  and lunge; it is not tied to a per-frame rise path.
- Added the owner's `this.jpeg`/`then this.jpeg` as `graphics/rush-flick-1.jpeg`
  and `graphics/rush-flick-2.jpeg`, plus `tools/install_rush_flick_frames.py`.
  The old `PISH A–K` rise frames remain in the asset set but are no longer
  referenced.
- The two flick frames are scaled 1.13× to match the gun size in `PISH L`, so
  the final pose no longer snaps larger. `PISR A/B` are 147×136 at grAb
  (+5,-78); `PISH L` and the orb position are unchanged.
- If V is still held when the 40-tic window expires, `PISR A/B` replay once
  with the orb hidden, then the gun returns to idle. This is not a new
  right-click window and does not loop further.

## Preserve the blue forearm wire (working, 2026-12-28)

**Changed**

- The charged blue-to-gold remap no longer recolors the bright cyan wire near
  the wrist end of the forearm gauntlet. `tools/make_forearm_wire_masks.py`
  derives per-pose masks in `graphics/source/forearm-wire/` from that bright
  blue component, and the
  installer keeps those pixels blue in charged idle (`PISG O`/`P–W`), charge
  transition (`PISG Y/Z`), charged hold (`PICB A`/`B`), the charged flick
  frames (`PICB C/D`), and the heavy-shot charged flashes (`PISG X`/`PIHF A`).
  The orange line beside the wire and the rest of the warm-gold palette are
  unchanged.

## Ready-pose flick pass and one-shot blast recovery (working, 2026-12-28)

**Added**

- The owner's new ready pose replaces the transition source in
  `graphics/5.png`; `PISG B`, `PICB A` and `PICB B` were regenerated from it.
  The two additional thumb-flick frames are stored as
  `graphics/ready.2.png` and `graphics/ready.3.png` (the owner's Desktop
  `6.png`/`7.png`). They produced the new charged `PICB C`/`PICB D` frames
  and uncharged `PIRF C`/`PIRF D` frames.
- `shieldChargedPoseActive` records that the charged hold pose was active so
  `ShieldOff` can choose the charged flick exit.

**Changed**

- The full-charge shield-hold introduction after the half-second hold
  detection now plays `PICB A` (4 tics) → `PICB C` (4) → `PICB D` (4), then
  settles into the existing 2-tic `PICB A`/`PICB B` glow pulse. The two new
  flick frames play once per hold.
- Leaving a charged hold without firing the blast (shield release, or a shield
  break while the shot is still charged) now exits through `PICB C` (4) →
  `PICB D` (4) into the charged idle loop. The exit starts immediately, plays
  the charged frames, and leaves the charge at 4.
- The successful-blast recovery now plays the uncharged ready/flick sequence
  once at 4 tics per frame while the 32-tic slow rise runs: `PISG B` for 8
  tics, `PIRF C` for 4, `PIRF D` for 4, then `PISG B` for the remaining 16
  recovery tics, followed by `PISG A` for 10 idle tics. The 46-tic rearm delay
  and no-`A_WeaponReady` lockout are unchanged.

## Shield-blast hand-feel pass and charged hold pulse (working, 2026-12-28)

**Changed**

- The charged shield-hold pose now alternates every **2 tics** between the
  warm-gold `PICB A` and the glowing `PICB B` while the shield is held with a
  full battery (after the half-second hold-pose detection). The normal
  firing-transition lead-in still uses blue `PISG B`.
- `PICB B` is now generated from the hold pose's own charged-energy pixels
  (the pixels changed by the blue-to-gold charge remap), with a pose-native
  bloom around the coils/sight. The idle `Z.additive.png` overlays are no
  longer used on this pose.
- The shield-blast rearm delay now matches the heavy shot's
  released-to-ready **46 tics** instead of 18.
- The blast recoil is stronger: the glowing pose snaps to **+48 px** for
  **4 tics**, then the regular uncharged hold pose `PISG B` plays for **32
  recovery tics** while the weapon-layer drop eases from 48 to 0, followed by
  **10 idle tics** of `PISG A`. The total is still 46 tics with no
  `A_WeaponReady`.

## Shield-blast recoil animation (working, 2026-12-28)

**Added**

- `PICB B`: the charged hold pose plus the existing `Z.additive.png` coil glow
  (the stronger idle charge-up glow), used as the glowing shield-blast recoil
  art. Same geometry and anchor as `PISG B`/`PICB A`.
- `shieldBlastDrop`: a separate additive weapon-layer recoil offset for the
  blast sequence, returned to zero with the recovery.

**Changed**

- A successful shield blast no longer jumps to idle. Its 18-tic firing-lockout
  window now plays: instant switch to glowing `PICB B` at a strong **+32 px**
  recoil (**4 tics**), then the uncharged hold pose `PISG B` while the recoil
  eases 22 → 15 → 9 → 4 → 0 px (**5 tics**), then idle `PISG A` (**9 tics**),
  then the shield-off transition. The total lockout and no-`A_WeaponReady`
  guard are unchanged.
- The normal firing lead-in and heavy-shot lead-in still use blue `PISG B`.

## Charged shield-hold pose (working, 2026-12-28)

**Added**

- `PICB A`: a warm-gold charged remap of the transition frame `PISG B`,
  generated from `gun-02.png` by `install_gun_frames.py` with the same geometry
  and anchor as B.
- The half-second shield-hold pose now uses `PICB A` when the battery is full
  (`PlasmaPistolCharge >= 4`) and the blue `PISG B` otherwise; releasing still
  returns to the normal idle loop. The normal firing lead-in remains `PISG B`.

## Shield hold pose detected after half a second (working, 2026-12-28)

**Changed**

- The hold-pose detection is now **18 tics (~0.51s)** instead of waiting for
  the shield's 40-tic tap/judgement window. `PISG B` appears after about half a
  second of holding the shield and returns to the normal idle loop on release.
- This changes only the visual hold detection; the shield's own 40-tic
  tap/absorb window, parry timing and absorb behavior are unchanged. A quick
  tap still never shows `PISG B`, and a V parry while holding still does not
  reset the pose.

## Shield hold shows the idle-to-fire transition pose (working, 2026-12-28)

**Changed**

- Once the shield has been held through its existing **40-tic** tap/judgement
  window, `ShieldHoldLoop` jumps to `ShieldHoldPose` and holds `PISG B` (the
  idle-to-fire transition art) with `A_WeaponReady` until release. A quick tap
  never reaches this state; releasing returns through `ShieldOff` → `Ready` to
  the normal idle loop.
- The hold duration is tracked by `shieldHoldStartTic` (set in `RaiseShield`),
  not the parry-key tap window, so tapping V while holding the shield does not
  reset the pose. During the first 40 tics the normal shield-mirrored idle,
  charged and Y/Z transition loops still run and `ShieldCue`/`ShieldTick` keep
  running every tic as before.

## Rise art shrunk another 10% of the original size (working, 2026-12-28)

**Changed**

- Another 10% was removed from the **original** 150px rise-art target, not from
  the already-reduced 135px image: the high-ready target is now **120px**
  (80% of the original; 20% smaller in total). `PISH L` is 139×120 at
  `grAb (-3,-78)`.
- All twelve `PISH A-L` frames were regenerated at the new scale; the orb path
  follows the new upper-right corners (65,175 → 76,164 → 77,151 → 77,139 →
  81,130 → 106,120 → 115,113 → 123,106 → 128,102 → 136,92 → 140,85 → 140,81).
  The orb sprite still keeps its size.
- Timing/input behavior is unchanged.

## Rise art shrunk 10% (working, 2026-12-28)

**Changed**

- All selected `PISH A-L` rise sprites are now **10% smaller**: the high-ready
  height target dropped from 150px to **135px**. `PISH L` is 157×135 at
  `grAb (-3,-63)`; the fast lower and recovery use the unchanged `PISG O` art.
- The derived orb path is recomputed for the new upper-right corners:
  74,172 → 85,160 → 87,145 → 87,132 → 91,121 → 119,110 → 130,102 → 138,95 →
  144,89 → 153,78 → 157,71 → 158,66. The orb sprite itself keeps its size.
- Timing and input behavior are unchanged: 12 frames × 2 tics, high-ready at
  32 tics from the initial press, 8 tics left in the 40-tic window.

## Remade 16-frame arm-extension rise, stop at frame 12 (working, 2026-12-28)

**Changed**

- Replaced the four-frame `PISH` rise with **frames 1–12 of the owner's remade
  16-frame whole-arm extension** (`high-ready-raise.ase`, 1200×1024 frames).
  Source frame 12 is the high-ready endpoint; frames 13–16 (the full-arm tail)
  are not used. `PISH` is now `A–L`, pointing at the real remade drawings—the
  generated blend frames from the rejected attempt remain removed.
- Frame 12 is scaled to the locked **150px** high-ready height and all selected
  frames share that scale. The complete left arm is kept, anchored lower-left.
  `PISH L` is 174×150 at `grAb (-3,-48)`.
- The 12 frames play at **2 tics each** over a **24-tic** rise; the weapon-layer
  drop still ramps 105 → 0. High-ready now lands **32 tics** after the initial V
  press, leaving 8 tics in the 40-tic window. The fast lower, tap recovery and
  abort/recovery timings are unchanged.
- The remade frames have no white markers. The orb path reuses the previous
  tuned final relation (orb top-left two pixels left of and three below the gun
  art's upper-right corner); offsets are 82,169 → 94,155 → 96,139 → 96,124 →
  101,112 → 132,100 → 144,91 → 154,83 → 160,77 → 170,64 → 175,56 → 175,51.

## Orb moved further right and up (working, 2026-12-28)

**Changed**

- The charge orb moves **3 px right and 5 px up** from the previous position:
  weapon-relative offsets are now 114,83 → 133,68 → 140,56 → 147,51. Relative
  to the Aseprite markers the total nudge is now +8 right and 0 vertically.
  The tool's nudge constants use the same values. The weapon-layer baseline
  and automatic drop are unchanged; no timing or input behavior changed.

## Orb moved away from the muzzle (working, 2026-12-28)

**Changed**

- The charge orb moves **3 px right and 3 px up** from the previous position:
  weapon-relative offsets are now 111,88 → 130,73 → 137,61 → 144,56. Relative
  to the Aseprite markers the total nudge is now +5 right / +5 down (it was
  +2 right / +8 down). The tool's nudge constants use the same values. The
  weapon-layer baseline and automatic drop are unchanged; no timing or input
  behavior changed.

## Orb anchored to the weapon-layer baseline (working, 2026-12-28)

**Fixed**

- The charge orb was still floating above the muzzle because layer 9 had
  `PSPF_ADDWEAPON` disabled while positioned with 2D screen offsets. That skipped
  the weapon layer's **32 px `WEAPONTOP` baseline**, so the +2/+8 nudge did not
  solve the apparent off-position. Layer 9 now uses `PSPF_ADDWEAPON`, and the
  manual Y-drop addition is removed: the engine adds the baseline and the
  `A_WeaponOffset` rise/drop itself. The existing 2 px right / 8 px down nudge
  is retained. No timing or input behavior changed.

## Charge orb nudged right/down (working, 2026-12-28)

**Changed**

- The charge orb is now **2 px right and 8 px down** for every rise, hold and
  lunge frame: the nudge moves the overlay offset values to 108,91 → 127,76 →
  134,64 → 141,59. The Aseprite installation tool applies the same nudge to its
  printed marker offsets, so regenerating the frames preserves the placement.
  (The missing weapon-layer baseline was fixed separately in the entry above.)
  No gameplay, timing or input behavior changed.

## Switch-style rush lower, forced tap, slow off-screen rise (working, 2026-12-28)

**Changed**

- The shield rush now opens with the normal weapon-switch style lower: the
  charged idle `PISG O` slides straight down and off-screen at **2.5x** the
  stock lower speed (15 px/tic; 7 increments; weapon-layer `Y` ends at 137).
  This is driven by `A_WeaponOffset` on the weapon layer, not by a new wind-up
  sprite.
- A tap still completes that lower. If V is released during it, the cycle
  commits to recovery; even a re-press during the lower/recovery cannot start
  a new rush, and a held V after recovery needs release/re-press before it can
  arm again. The idle gun recovers off-screen at the same 2.5x speed.
- If V is held through the lower, the slow high-ready rise begins from
  off-screen: the four Aseprite frames run at 5 tics each while a 105 px
  weapon-layer drop ramps to zero over 20 tics, with the charge orb following
  the white marker positions plus the drop. `PISH` is now A–D and D is the
  static hold/lunge pose.
- The 40-tic window still starts on the initial key-down. Right-click is
  ignored during the forced lower, abort drop and recovery; it commits during
  the rise or hold. Release or window expiry during the rise/hold starts a
  quick drop of the high-ready art back off-screen, then the idle recovery.
- The engine weapon/view bob and footfall/explosion quakes remain removed; no
  new shake or stretch is added by the lower/recovery.

## High-ready raise anchored at the pull-down, marked plasma, no bob/shake (working, 2026-12-28)

**Changed**

- The owner's white discs in `graphics/high-ready-raise.ase` are now treated as
  plasma-position markers: the tool strips them from the gun frames and the
  charge orb is visible for the whole hold, moving to each frame's marked
  position (106,83 → 125,68 → 132,56 → 139,51; the wind-up/first Aseprite frame
  share the first offset and E/lunge use the last).
- The raise is anchored at the pull-down position (15px left / 30px down)
  instead of the normal high-ready footprint, so the arm exits the bottom of
  the view and the under-arm gap is gone. The high-ready pose is now lower-left
  while keeping the same 150px art size.
- `PISH` is trimmed to A–E: A is the 2-tic idle pull-down, B–E are the four
  Aseprite frames at 5 tics each, and E is the static hold/lunge pose. The
  high-ready bob, lunge bob/tilt frames and every extra stretch variant are
  removed.
- The rush footfall view/weapon bob, footfall quake and explosion quake are
  removed; the lunge moves at 32-unit steps with the gun and camera steady.
- The previous 3-tic-per-frame raise and A-H/B-E/F-H/I-K mapping are retired.

## High-ready raise from the idle wind-up and Aseprite frames (working, 2026-12-27)

**Changed**

- Rebuilt the shield-rush raise: frame 1 is the current gold charged idle gun
  shifted **15 px left and 30 px down**, then the four frames from
  `graphics/high-ready-raise.ase` (exported as
  `graphics/high-ready-raise-0..3.png`) play in order. Each raise frame is held
  for **three tics** for now. The last Aseprite frame is the new 146×150
  high-ready base.
- `PISH` is remapped: A is the wind-up, B–E the Aseprite frames, F–H the
  high-ready bob variants, and I–K the lunge variants. The 40-tic window is
  unchanged (the raise now takes 15 tics). The charge orb appears when the last
  raise frame starts and stays through the lunge.
- This supersedes the previous rotate/grow raise built from the high-ready
  render alone.

## High-ready shield rush (working, 2026-12-27)

**Added**

- The approved 150px high-ready render (`graphics/high-ready.jpeg`) is keyed,
  lens-filled and installed as `PISH A–H` raise/lower frames, `I–K` high-ready
  bob variants and `L–N` lunge variants by
  `tools/install_high_ready_frames.py`.
- The shield rush is now armed by **holding** the rush key at full charge. A
  40-tic window starts on key-down; right-click (the shield key) commits the
  lunge, including during the raise. Release or window expiry plays the reverse
  transition and cancels; after an expiry the rush key must be released and
  pressed again.
- A one-shot rush-key press flag catches taps shorter than a game tic. A tap
  only catches the start/reverse and never reaches the high-ready pose.
- The gold charge orb is a non-damaging layer-9 overlay (`PLOR A–C`, the gold
  heavy-bolt frames with zero offsets) above the high-ready muzzle. It appears
  when the raise completes, stays through the lunge, and clears with the aura
  when the arm is cancelled or the lunge explodes.
- The high-ready and lunge states stay muzzle-up; normal left-click fire is
  suppressed while those states run.

**Changed**

- Removed the old 40-tic rush request/auto-launch behaviour. The aura now
  follows the held rush key and clears on release/expiry; it still hands off to
  the explosion light after a committed lunge.

## Warmer-gold charged gun idle (working, 2026-12-27)

**Changed**

- Recolored the charged idle set `PISG O` / `PISG P–W` to a warmer gold with
  deeper red-orange darks and brighter highlights, matching the shield
  blast/rush palette more closely. The `PISG Y`/`Z` charge-up mixes use the same
  gold base. The heavy-shot firing flashes `PISG X` / `PIHF A` keep the previous
  orange remap.

## Shield hold keeps the gun idle animation (working, 2026-12-27)

**Changed**

- While the shield is held, the weapon no longer loops static `PISG A`/`PISG O`
  frames. `ShieldHoldLoop` now mirrors the normal idle, full-charge and Y/Z
  transition loops through shield-specific labels that return to `ShieldHoldLoop`
  instead of `Ready`, keeping the gun animation running without resetting the
  shield tap window. `A_WeaponReady` is still present on every displayed frame,
  so the shield blast fire event keeps working.

## Rush aura arms on the key press (working, 2026-12-27)

**Changed**

- A full-charge shield-rush key press now arms the player `RushGlow` aura
  immediately, before `RushBegin`. The 40-tic request buffer keeps it alive;
  pressing the key again refreshes the buffer and restarts the aura if it had
  expired. A press without a full battery does not arm it.
- `RushBegin` extends the aura through the lunge, and `RushExplode` hands off to
  the radius-144 shield-rush bloom light as before.

## Shield rush player aura (working, 2026-12-27)

**Changed**

- `RushBegin` now spawns an invisible `RushGlow` follower carrying a radius-96
  warm-gold GLDEFS light at the player's center. It follows the player for the
  lunge; `RushExplode` destroys it as the radius-144 shield-rush bloom light
  takes over.

## GLDEFS frame lights for bolts and shields (working, 2026-12-27)

**Changed**

- Replaced the runtime `A_AttachLight` calls with a root `GLDEFS` lump, the same
  mechanism UZDoom uses for vanilla plasma and rocket lights. It binds blue,
  warm-orange and red lights to the travel frame sets and a warm-gold light to
  the shield bloom frames.
- The shield light has a 24-unit height offset (its actors are
  `+NOINTERACTION`) and a larger 144-unit radius.

## Dynamic lights on shield blast and rush (working, 2026-12-27)

**Changed**

- `ShieldBlastBloom` and `ShieldRushBloom` now attach a warm orange-gold dynamic
  point light at spawn (RGB 255/170/80, radius 112, attenuated) and remove it
  after their final 20-tic frame, so both detonations light nearby geometry.

## Restore normal in-flight blending (working, 2026-12-27)

**Changed**

- `FastPlasmaBall` again renders flight with `RenderStyle "Normal"` and
  `Alpha 1.0`, restoring the authored travel-sprite colors after the temporary
  additive-style experiment. The attached blue/orange/red dynamic lights stay;
  death states remain additive at alpha 1.0.

## Dynamic lights on plasma bolts (working, 2026-12-27)

**Changed**

- Each plasma projectile now attaches a real dynamic point light at spawn with
  `A_AttachLight`: blue (128,128,255, matching the vanilla `PLASMABALL` light)
  for ordinary bolts, warm orange (255,160,70) for heavy bolts and red
  (255,64,64) for parry cues, all radius 84 and attenuated. The lights follow
  the bolts and are removed at the end of their impact animations.

## Restore the in-flight plasma glow (working, 2026-12-27)

**Changed**

- Removed the `FastPlasmaBall` normal-blend/alpha-1.0 override so pistol bolts
  inherit the engine `PlasmaBall`'s additive glow at alpha 0.75 again. Death
  states still use additive at alpha 1.0. The travel sprites and their
  dark/bright alpha split are unchanged.

## Restore plasma-bolts.png red (working, 2026-12-27)

**Changed**

- Removed the red-lightning ramp from `PLSR`; the parry travel row now uses the
  original red colors from `graphics/plasma-bolts.png`. Blue and heavy-orange
  rows, the dark/bright alpha split, 27×27 size, offsets and frame order are
  unchanged.

## Red lightning color ramp for parry bolts (working, 2026-12-27)

**Changed**

- Replaced the red-row hue clamp with a luminance ramp sampled from the owner's
  red-lightning reference (black backdrop excluded): deep crimson shadows,
  saturated red midtones, orange hot rims and warm-white cores. Only `PLSR` is
  remapped; blue and orange rows and the dark-alpha split are unchanged.

## Red-corrected parry travel bolts (working, 2026-12-27)

**Changed**

- Remapped the `PLSR` travel row's 330–360° magenta/purple hues into true red
  (0–5°) before the dark-alpha split. Blue and orange rows are unchanged.

## Smaller travel bolts (working, 2026-12-27)

**Changed**

- Reduced the in-flight travel sprites from 32×32 to 27×27 (about 15% smaller)
  with `grAb` (13,13). Frame order, timing, the dark/bright alpha split and
  normal in-flight blending are unchanged.

## Translucent dark travel-bolt colors (working, 2026-12-27)

**Changed**

- Each travel-bolt color row is split into dark and bright pixels with an Otsu
  luminance threshold (blue 139, orange 151, red 132). Dark pixels get 40%
  alpha; bright pixels keep the sheet alpha. Frame order, 32×32 size, offsets
  and normal in-flight blending are unchanged.

## Travel bolts from plasma-bolts.png (working, 2026-12-27)

**Changed**

- Replaced the death-sheet travel crops with the owner's `graphics/plasma-bolts.png`
  3×3 sheet: rows are blue `PLSS`, heavy-orange `PLSH`, parry-red `PLSR`;
  columns A–C are the travel loop. Each cell becomes a 32×32 sprite at
  `grAb` (16,16), using the sheet's own alpha.
- In-flight normal blending at alpha 1.0 remains; death states still switch to
  additive. The old death-sheet travel tool path and unused extra frames are
  removed.

## Crisper in-flight plasma bolts (working, 2026-12-27)

**Changed**

- In-flight plasma bolts now override the engine `PlasmaBall` default: they
  render **normal-blended at alpha 1.0** instead of additive at alpha 0.75.
  Death states still switch to additive for impact glow.
- Trimmed low-intensity halo from the three travel frames (alpha threshold 48)
  so the 32×32 starbursts stay crisp. Time-in-flight colors, frame order,
  sizes and offsets are unchanged.

## True-red parry-cue travel bolts (working, 2026-12-27)

**Changed**

- Rotated the `PLSR` travel frames from the old magenta-leaning hue to a true
  red (hue shift 153°). `PLSS` blue and `PLSH` heavy-orange are unchanged.

## Larger travel bolt frames (working, 2026-12-27)

**Changed**

- Enlarged the `PLSS`/`PLSH`/`PLSR` travel frames from 13×13 to 32×32 and
  recentred them at `grAb` (16,16) so the starburst rays and ring structure
  remain visible in flight. The three-frame order and 2-tic timing are
  unchanged.

## Three-frame plasma travel loop (working, 2026-12-27)

**Changed**

- Replaced the six-frame in-flight bolt animation with a three-frame loop in
  the owner's order: `plasma-death.1` frame 7, `plasma-death.2` frame 6,
  `plasma-death.2` frame 7. `PLSS` (blue), `PLSH` (heavy orange) and `PLSR`
  (parry red) all use this sequence at 13×13 with `grAb` (8,11), 2 tics per
  frame.
- Removed the old D–F travel frames. `make_bolt_sprites.py` now only builds the
  blocked-melee `PLSO`; `make_bolt_travel_sprites.py` builds the new loop sets.
- `PLSO`, the impact animations, heavy A_Explode and shield effects are
  unchanged.

## Heavy impact bloom (working, 2026-12-27)

**Changed**

- The full-size orange explosive impacts now scale up and fade over their
  frames: both `PLSP` and `PLSQ` start at 1.10×, grow to 1.25× and lower alpha
  toward the end. `A_Explode(64, 112)`, the independent heavy-impact
  alternation and the full-size sprites are unchanged; ordinary impacts and
  the shield effects are untouched.

## Full-size orange explosive impacts (working, 2026-12-27)

**Changed**

- Explosive bolt impacts now use full-size recolours of the two plasma-death
  animations: `PLSP` A–F at 80×80 and `PLSQ` A–G at 80×135, alternated
  independently of ordinary impacts via a new `heavyImpactCount` on
  `PlasmaPlayer`. The orange is rotated to the heavy bolt's hue target.
- `HeavyPlasmaBall`'s Death state no longer applies the old PLSO scale/alpha
  sequence; it preserves `A_Explode(64, 112)` on the first frame of either
  branch and switches to additive blending.
- `PLSO` remains the blocked-melee `PlasmaBloom` effect. The shield effects are
  untouched.

## Smaller ordinary plasma impacts (working, 2026-12-27)

**Changed**

- Reduced both ordinary plasma impact animations by 40% (linear): `PLSE` is now
  48×48 with `grAb` (24,24) and `PLSD` is 48×81 with `grAb` (24,40). Their
  frame counts, timing, additive blending, and PLSE/PLSD alternation are
  unchanged. Heavy `PLSO` and the shield effects are untouched.

## Alternating ordinary plasma impacts (working, 2026-12-27)

**Changed**

- Added `PLSD` A–G: the seven frames 6–12 of `graphics/plasma-death.2.jpeg`,
  80×135 with `grAb` (40,67), played additively. Frames 1–5 of that sheet are not
  used.
- Ordinary `FastPlasmaBall` deaths now alternate: first death uses `PLSE`
  (six frames, 80×80), second uses `PLSD` (seven frames, 80×135), then repeats.
  The running count is stored on `PlasmaPlayer` and advances for every ordinary
  plasma-bolt death, including enemy bolts; `HeavyPlasmaBall` keeps its own
  orange `PLSO` death and does not advance it. `RedPlasmaBall` inherits the
  alternation.

## Ordinary plasma impact from plasma-death sheet (working, 2026-12-27)

**Changed**

- Replaced the ordinary blue impact set `PLSE` with the six-frame bottom row of
  `graphics/plasma-death.1.jpeg`; the top row is ignored because its side-on
  projectile perspective is wrong for an impact. The new frames are 80×80 at
  `grAb` (40,40), still six frames × 3 tics.
- `FastPlasmaBall`'s Death state now switches to additive blending before frame
  A so the sheet's black background drops out and its glow survives.
  `RedPlasmaBall` inherits the same death art. Heavy `PLSO` and both shield
  effects are unchanged.
- Added `tools/make_plasma_death_sprites.py`; `tools/make_bolt_sprites.py` no
  longer writes `PLSE`.

## Dedicated shield-rush sheet (working, 2026-12-27)

**Changed**

- The shield rush now uses the owner's `graphics/shield-rush.jpeg` 5×2 sheet
  instead of the shield-blast frames. It is sliced row-major to ten frames,
  scaled to 144 px inside 160×160 sprites, and the lower half is masked so the
  flat base sits at the ground detonation.
- The shield blast remains on `graphics/shield-blast.jpeg`; its `PLSB` sprites
  were not changed. Both effects keep additive blending and the 10×2-tic
  expand/implode/fade timing.

## Updated shield-blast sheet (working, 2026-12-27)

**Changed**

- Replaced the cel-shaded shield sets with the owner's updated
  `graphics/shield-blast.jpeg` 5×2 sheet, sliced row-major into ten frames.
  `PLSB` is the full blast and `PLSG` masks the lower half for the ground rush;
  both return to additive blending so the sheet's glow survives. The outer 7%
  of each cell is faded before the 144 px / 160 px downscale.
- The earlier smooth-orb, first-sheet and cel-shaded passes are superseded.

## Cel-shaded red-plasma shield explosions (working, 2026-12-27)

**Changed**

- Rebuilt both shield effects in a cel-shaded red-plasma style: hard color
  bands, dark outlines, an irregular energy silhouette, hard-edged plasma
  filaments and angular shards. Both remain 10 frames x 2 tics and retain the
  expand-then-implode/fade motion; the rush is the same frames clipped to the
  upper hemisphere.
- Switched `ShieldBlastBloom` and `ShieldRushBloom` from additive blending to
  normal blending so the outlines and flat color bands stay visible.
- The owner-supplied `graphics/shield-blast.jpeg` sheet pass is superseded and
  kept only as reference.

## Chaotic shield blast from owner sprite sheet (working, 2026-12-27)

**Changed**

- Replaced the procedural `PLSB` sphere with the owner's 5×2
  `graphics/shield-blast.jpeg` sheet, sliced row-major into 10 frames. Each
  320×320 cell is scaled to 144 px inside a 160×160 sprite and receives a soft
  radial edge fade; the 10 frames still play at two tics each.
- The shield rush remains on the generated orange hemisphere until a dedicated
  ground sheet is supplied.

## Shield blast sphere and rush ground hemisphere (working, 2026-12-27)

**Added**

- `ShieldBlastBloom` / `PLSB`: a full orange sphere in 10 frames of 2 tics
  (20 tics). It expands from a small core, contracts inward and fades out.
- `ShieldRushBloom` / `PLSG`: the same orange color, texture and radius curve,
  masked to the upper half so the flat base sits at the ground detonation.
- `tools/make_shield_explosions.py` builds both truecolor 160×160 sets with
  centered `grAb` (80,80).

**Changed**

- `ShieldBurstAt` now chooses the sphere or ground hemisphere with a `ground`
  flag; shield blast and heavy-bolt shield hits use the sphere, the rush uses
  the hemisphere. The rush's extra scaled `PlasmaBloom` spawn is removed.
- Blocked-melee feedback still uses the existing small `PlasmaBloom` (`PLSO`).

## Full-glow heavy electricity redo (working, 2026-12-27)

**Changed**

- Rebuilt the heavy arc overlays from the seven unique panels of
  `graphics/source/electricity-8panel.png`, taking the complete 336×378 grid
  cells at 28% scale (94×106) so the full glow is retained while the effects are
  much smaller. Panels 4 and 5 are the same bolt layout, so panel 5 is dropped.
  The crop-derived six-arc pass and the interim all-eight-panel pass are
  superseded.
- `PISG X` and `PIHF A` carry `first.png`/`first2.png` over the firing flashes;
  `big1`–`big3` use panels 3, 4 and 6 under the gun; `PIHR B`/`PIHR C` stay
  clean; the smaller over-gun surges are `small1`/`small2` (panels 7 and 8) on
  `PIHS A`/`PIHS B`. The 9-tic C hold is split 4/4/1, leaving the 32-tic
  recovery and the 36/46-tic delay unchanged.

## Layered heavy-shot electricity from the 8-panel grid (working, 2026-12-27)

**Added**

- The owner's new 8-panel electricity grid as
  `graphics/source/electricity-8panel.png`, with six extracted full-frame arc
  overlays in `graphics/source/heavy-arcs/`: `first`, `big1`–`big3` and
  `small1`–`small2`.
- Two heavy C-pose surge frames, `PIHS A` and `PIHS B`, which show the small
  arcs over the gun.

**Changed**

- Both heavy firing flashes (`PISG X`, `PIHF A`) now carry the first electricity
  arc over the gun.
- The three biggest surges are layered **under** the gun on `PISG [`, `PIHR A`
  and `PISG ]`; `PIHR B`/`PIHR C` are clean; the two smaller surges are layered
  **over** the gun on `PIHS A`/`PIHS B` before the final C tic.
- The 9-tic heavy C hold is split 4/4/1 without changing the total. Heavy
  recovery stays 32 tics and the 36/46-tic delay is unchanged. The earlier baked
  4-stage electricity overlays are superseded.

## Heavy second flash and post-shot electricity (working, 2026-12-26)

**Added**

- `PIHF A`, a one-tic second heavy muzzle flash built from the orange firing
  pose plus the owner's `2nd.flash.png`.
- Four post-shot electricity stages from the owner's `electricity.png` sheet,
  composited around the bore/optic of `PISG [`, `PIHR A`, `PISG ]` and `PIHR B`.

**Changed**

- The heavy firing sequence now reads X 1, PIHF 1, `[` 5, `PIHR A` 4, `]` 4,
  `PIHR B` 4, `PIHR C` 4, C 9. The second flash takes one tic from the old
  6-tic peak hold, so the 32-tic heavy recovery and its 36/46-tic delay are
  unchanged. Normal firing is untouched.

## Heavy recoil return and doubled shot delay (working, 2026-12-26)

**Added**

- Three heavy-return frames, `PIHR A`, `PIHR B` and `PIHR C`, use the heavy
  E/F art at 16, 8 and 4 px drops. Together with the existing 12 px `PISG ]`
  frame they bridge the 20 px peak to the 0 px aim pose.

**Changed**

- The explosive shot's return now passes through 16, 12, 8 and 4 px drops
  around the older `]` frame, and its recovery is much slower. The delay from
  the explosive shot to the next shot is doubled in both cases: held fire
  18 → 36 tics, release-to-ready 23 → 46 tics. Normal firing timing is
  unchanged.

## Heavy-shot kickback (working, 2026-12-26)

**Added**

- Two heavy-only recoil frames, `PISG [` and `PISG ]` (the last two usable
  frame letters), reuse the E/F art at deeper vertical offsets.

**Changed**

- The explosive shot now kicks the gun down harder than an ordinary shot: X
  drops 16 px, the heavy peak `[` drops 20 px and the heavy recovery `]` drops
  12 px, against the normal D/E/F drop of 4 px. C still resets the weapon, and
  the firing timing is unchanged.

## Explosive-shot pulse and idle charge fade (working, 2026-12-26)

**Added**

- `PISG X`: a one-tic orange pulse frame for the explosive shot. It replaces
  D's displayed tic only on heavy shots, so the firing cycle keeps its old
  length and returns to the normal E/F/C frames.
- `PISG Y` and `PISG Z`: a two-frame idle transition from blue to orange. When
  a player reaches full charge and does not fire the explosive shot, the idle
  gun plays Y, Y, Z, Z and then the orange loop. A one-shot latch prevents the
  fade from replaying on every idle tick.
- The owner's additive glow layers (`graphics/source/orange.pulse.png`,
  `Y.additive.png`, `Z.additive.png`) are composited into the new frames by the
  gun installer.

**Changed**

- Full charge no longer snaps the idle gun straight from blue to orange; the
  Y/Z fade plays first. The heavy-shot X pulse uses the same heavy-shot timing.

## Orange idle gun at full charge (working, 2026-12-26)

**Added**

- A full-charge idle set (`PISG O` and `PISG P–W`) turns the gun's saturated blue
  parts orange. `ReadyIdle` uses the orange loop when the next shot is the
  explosive one, and the shield hold uses the orange static frame. The firing
  frames and the rest of the weapon stay blue.

**Changed**

- `tools/install_gun_frames.py` derives the orange idle frames from the same
  idle sources using a selective blue-to-orange hue remap, preserving the
  existing geometry and offsets.

## Firing pose under the crosshair (working, 2026-12-26)

**Changed**

- The C–F firing sprites are anchored 34 virtual pixels further right, so the
  bore and optic sit under the crosshair instead of to its left. Idle frames
  keep the left-hand anchor; transition frame B now sits midway between the
  idle and firing anchors (x=35), smoothing both the lead-in and the return.
- The player bolt now uses a bob-only lateral spawn and leaves on the
  crosshair line; the old -10.5 world-unit lateral base is gone.

## Graphics folder cleanup (working, 2026-12-26)

**Changed**

- The `graphics/` top level now contains only the raw owner exports:
  `1..6.png` and `idle.1..8.png`. The Desktop idle PNGs were moved into that
  set and removed from the Desktop.
- Processed gun sources moved to `graphics/generated/`; editable/reference art
  moved to `graphics/source/`. The duplicate `gun.png` was removed.
- Tool inputs and README links now point at the new locations.

## Shield rush running feel (working, 2026-12-26)

**Added**

- The lunge now simulates running with up to three visual steps: a
  running-strength weapon bob, a ±3-unit view bob per step, and a short
  1.5-intensity quake at each footfall. The stepping continues while the rush
  moves, until the enemy, wall or 384-unit ending stops it. A `rushDoneTic`
  guard keeps it to one 32-unit step per tic even when `ShieldTick` is called
  twice in one tic; no new sprites yet.

## Parry timing window (working, 2026-12-26)

**Changed**

- A shield or parry press now enables a reflect only for **2–12 tics** after
  the press (~0.06–0.34 s at 35 tps), still requiring the 130-unit catch range.
  The longer 40-tic tap window remains for tap-vs-hold detection and absorption
  suppression, but it no longer leaves the deflect active for a late bolt. This
  stops a press made almost a second early from reflecting a bolt that arrives
  later.

## Shield changes (working, 2026-12-26)

**Changed**

- A broken shield still rebuilds after its 3-second downtime, but no longer
  costs 15 cells. The "Shield regenerated" message no longer shows a cell
  deduction.
- The player's own shield blast and rush now also shatter the shield and start
  its 3-second rebuild timer.
- A successful shield blast now has an 18-tic (~0.51 s) no-fire window before
  the weapon can enter its normal firing states again; firing with a non-full
  gauge does not enter the cooldown.

## Refined pistol art and recoil (working, 2026-12-25)

**Added**

- Six-frame first-person pistol set installed as `PISG A–F`: idle, transition,
  aim/firing base, firing flash, recoil peak and recovery. The blue-white muzzle
  flash and its glow on the gun, glove and forearm are baked into the firing
  frames rather than drawn as a separate sprite.
- The firing states now play the recoil cycle `C → D → E → F → C` and resolve
  the shot on the flash frame `D`: flash 1 tic, peak 2 tics (3 tics heavy),
  recovery 2 tics (3 tics heavy), then the aim pose for the rest of the hold.
  The existing 14/18-tic held-fire intervals are unchanged.
- Eight idle-loop frames based on `6.png` are installed as `PISG G–N`
  (`idle.1.png`–`idle.8.png`). The owner hand-cleaned AI drift and supplied
  direct Aseprite PNG exports; those Desktop exports are the active idle input,
  and `graphics/source/idle.ase` is kept only as a reference. The `Ready` state cycles
  `G → H → I → J → K → L → M → N` on a 2-tic clock, keeping the original 16-tic
  loop length while halving each frame's hold. The blue energy glow, revolver
  cylinder and beam animate while the gun, glove, armor and framing stay put.
  Each frame is a one-tic `A_WeaponReady` state so the per-tic shield work still
  runs.

**Changed**

- All fourteen frames are anchored by visible art at left 18 / bottom 168 and
  installed behind the same `0.85` base scale; the four firing frames share the
  `1.20` pull.
- The firing frames D/E/F are pulled down 4 virtual pixels for extra recoil and
  reset at the aim frame C. This is a sprite-offset-only pass in the gun
  installer; the art pixels are unchanged.
- The bolt now resolves on the flash frame `D` and keeps the `-10.5` lateral
  base: D's sight/flash axis is within about one weapon pixel of `C`
  horizontally. The recalibration was lateral only; the existing bob-only
  height term is unchanged.
- The owner rejected the first authored `PLAYPAL` (2026-12-25). The override,
  generator, matching tool and the palette snaps on the gun and plasma art were
  removed: borrowed paletted assets use the stock Doom palette, and owner-made
  gun/bolt art is truecolor again. The palette decision is reopened as
  owner-led; the rejected design remains only in git history.
- Removed obsolete gun studies `draft-0008.aseprite` and
  `graphics/Sprite-0001.aseprite`. The old charged-shot (`PISC`/`PISE`) art was
  already gone; new charged frames will match the current set.

**Open**

- Owner playtest of the new eight-frame idle loop; any final hand adjustments to
  the idle frames remain owner work.
- Owner playtest of the 4 px recoil drop, recoil/bob behavior and the
  `Hold`/`HeavyHold` loops with a real held trigger.
- No charged-colour version of the new art yet; the owner will make new charged
  frames matching the current set, and chunk 2 remains open.
- Replacement palette is wanted but owner-led and deferred; the stock Doom
  palette is the interim fallback for borrowed art.

## Explosion rush (checkpoint tag `v0.3-rush`)

Lunge with the shield up and the battery full, and let the explosive charge off
on whatever you reach.

**Added**

- Shield explosion rush on its own key: 384 units of checked movement, ending on
  an enemy (72-unit front arc), on something solid, or at the distance cap, with
  the charge detonating there. The enemy reached takes a 100 damage direct hit,
  everything nearby takes the splash, the player takes nothing.
- The rush press is buffered for 40 tics, so pressing the rush key and raising
  the shield no longer have to land on the same game tic.

**Changed**

- The mod no longer sets default key binds: it declares the actions and the
  player assigns the keys.

**Fixed**

- The shield blast stopped working when the shield moved off the alt-fire state:
  it polled `GetPlayerInput` for the fire button, which is a bot interface and
  returns a constant for the local player. It now runs from the engine's own fire
  event - `A_WeaponReady` in the shield state, and the `Fire` state diverts to
  the blast while the shield is up.
- The rush request could linger in the config and fire on a later, unrelated
  press; it is now consumed on the press that makes it.
- The charge was sometimes not spent (A_TakeInventory silently fails outside an
  action context; ScriptUtil.TakeInventory does not).

**Notes**

- Movement: velocity writes lose to player input and A_Warp will not move a
  player, so the lunge is a checked teleport in 32-unit steps. See
  docs/feature-status.md.

## The shield

Secondary fire is now a shield rather than a second trigger. Held on the right
mouse button, parried with V, both rebindable.

**Added**

- Shield hold: absorbs plasma bolts for 1 cell each; explosive bolts detonate
  against it instead (shove, no self-damage, splash to others); blocks melee,
  hitscan and imp fireballs arriving at the front face; walking speed while
  raised.
- Parry: sends a bolt back the way it came, with a red-and-swelling cue as it
  comes into range. One parry per tap, and a parry is discarded if it fails to
  protect the player.
- Shield blast: with the battery full, primary fire while raised detonates a bolt
  in front of you.
- Damage gate (`ShieldGuard`), built on `Inventory::ModifyDamage`: sees the real
  attacker, so protection is directional and a lethal frontal blow cannot kill.

**Changed**

- The shield is driven by a key alias setting a CVar instead of the weapon's
  alt-fire. Alt-fire makes the engine raise a weapon-fire noise alert, which woke
  monsters across the level whenever the shield went up.
- Absorb and parry ranges reworked: swept closest-approach tests instead of a
  plain radius, so bolts cannot jump the radius between scans.
- Zombiemen drop a small cell charge instead of the vanilla clip.

**Fixed**

- Point-blank bolts paid no cell: they hit during their own first move, before
  the shield's scan could see them. The damage gate now pays the cell.
- Damage from behind was blocked; damage from the front sometimes was not (a
  projectile at contact has no meaningful position, so it is now judged by the
  direction it travelled).
- The shield could latch "held" and silently eat hits after a quick tap.
- A single tap could return several bolts, because zero-duration weapon frames
  run the shield tick twice in one game tic.
- The colour cue was converting imp fireballs into plasma bolts, because it
  matched every missile rather than only the bolt classes.

**Notes**

- Right mouse must be bound once to `+plp_shield`; a default bind cannot override
  an existing one. See the README.
- Known gaps are listed in `docs/feature-status.md`: point-blank bolts pay no
  cell, deflections aim straight back rather than at the shooter, and bolts
  arriving at the shield's side are not caught.

## The plasma pistol (first version)

- The pistol fires `FastPlasmaBall` at double the plasma rifle's speed, drawing
  on cells.
- Every 5th bolt is a `HeavyPlasmaBall`: 20 direct damage, `A_Explode(64, 112)`,
  fire-coloured, rocket decal.
- Battery gauge psprite showing the charge toward the next explosive bolt.
- Zombiemen carry the same gun with the same every-fifth-shot rule.
