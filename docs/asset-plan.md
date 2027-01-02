# Asset replacement plan

Everything the game borrows from Doom, broken into chunks small enough to finish
in one or two sittings. Work top to bottom; each chunk is "done" only when it is
in the PK3 and seen working in game.

**Rule for this project:** one chunk at a time, and no chunk starts before the
one above it is ticked. The temptation is to start three art tasks at once and
finish none. The palette chunk (1) is the current exception: the owner rejected
the first authored palette, so it is reopened and deferred while truecolor art
continues against the stock Doom palette.

**Current state:** the mod ships the owner's truecolor pistol set, including eight
idle-loop frames (chunk 2 open), bolt and explosion sets (chunk 3), plus the
five `BATT` gauge frames. It
ships **no custom palette**: borrowed paletted art uses the stock Doom palette,
the palette chunk is reopened and owner-led, and owner-made art stays truecolor.
Every other visual, sound and font comes from the IWAD or the engine.

---

## How the borrowing actually happens

Three mechanisms, and it matters which one applies because the fix differs:

| Mechanism | Example | How to replace |
|---|---|---|
| **Named directly in our code** | `PISG A 4`, `"weapons/rocklx"` | draw/animate our own sprite or sound under the same name |
| **Inherited from a parent actor** | `PlasmaZombie : Zombieman` uses `POSS`; `SmallCell : Cell` uses the cell sprite; `FastPlasmaBall : PlasmaBall` uses `PLSS`/`PLSE` | override the sprite/sound in our class, or replace the name in the PK3 |
| **Engine furniture** | status bar, fonts, menus, title, intermission, palette, map textures | replace per lump, not per actor |

The engine's own `uzdoom.pk3` / `game_support.pk3` / `brightmaps.pk3` /
`lights.pk3` ship with the engine and are redistributable as part of it — they do
not need replacing for a licence reason, only where they are visibly Doom.

---

## Inventory: what is borrowed or replaced today

| # | Asset | Source today | Used by | Chunk |
|---|---|---|---|---|
| 1 | Pistol sprite set `PISG` | Owner art (truecolor) | our weapon | **2** |
| 2 | Bolt projectile `PLSS`/`PLSR`/`PLSH` | Owner `plasma-bolts.png` 3×3 sheet: rows blue/orange/red, columns A–C; 27×27 travel loop | `FastPlasmaBall`, `RedPlasmaBall`, `HeavyPlasmaBall` | **3** |
| 3 | Plasma explosion `PLSE`/`PLSD`/`PLSP`/`PLSQ`/`PLSO`; shield explosion `PLSB`/`PLSG` | `PLSE`/`PLSD` from the plasma-death sheets; full-size orange `PLSP`/`PLSQ` recolours of those two; `PLSO` owner art (blocked-melee bloom only); `PLSB`/`PLSG` from the owner's shield sheets | ordinary alternating impacts, explosive alternating impacts, blocked-melee bloom, shield blast sphere, rush hemisphere | **3** |
| 4 | Zombieman `POSS` set | Doom | `PlasmaZombie`, 18 frames | **4** |
| 5 | Ammo pickup sprite (cell) | Doom | `SmallCell` | **5** |
| 6 | Health/armour pickups | Doom | maps | **5** |
| 7 | Plasma fire sound | Doom | bolt launch | **6** |
| 8 | Plasma impact sound | Doom | bolt death | **6** |
| 9 | `weapons/rocklx` | Doom | heavy bolt, shield blast, rush | **6** |
| 10 | Zombieman sounds (sight, pain, death) | Doom | `PlasmaZombie` | **6** |
| 11 | Pickup sounds | Doom | ammo, health | **6** |
| 12 | Player pain/death sounds | Doom | player | **9** |
| 13 | HUD / status bar | Engine | always visible | **7** |
| 14 | Small and big fonts | Engine | messages, menus | **8** |
| 15 | Title, menu, intermission graphics | Engine | shell | **10** |
| 16 | Decals (`PlasmaScorch`, `Scorch`) | Doom | bolt and rocket marks | **11** |
| 17 | Wall textures and flats | Doom | maps | **12** |
| 18 | Sky | Doom | maps | **12** |
| 19 | Switch and door textures | Doom | maps | **12** |
| 20 | Music | Doom | maps | **13** |
| 21 | World sounds (doors, lifts, switches) | Doom | maps | **14** |
| 22 | Palette / `COLORMAP` (stock Doom; replacement palette deferred) | Engine | everything paletted | **1 (reopened)** |
| 23 | Pickup and menu strings | Engine `LANGUAGE` | messages | **15** |
| 24 | Enemy #2 sprite set | — (new) | roster | later |
| 25 | Second weapon (if any) | — (new) | roster | later |
| 26 | Shield sprite `SHLD` | — (new) | the shield, screen overlay | **16** |

Items 24–26 are new content, not replacements. They belong to the roadmap's later
phases, except the shield (26), which decision 6 puts in the slice.

---

## Chunks

Sizes: **S** = a sitting, **M** = two or three, **L** = most of a week of evenings.

### 1. Palette decision — S *(reopened 2026-12-25; owner-led)*
The automated palette the art chat authored was rejected by the owner. The
current build ships no `PLAYPAL`: borrowed paletted art uses the stock Doom
palette, and owner-made art is truecolor RGBA. The owner still wants a palette
of their own for a standalone release, but that design is deferred and must be
authored/approved by them. The rejected palette, generator, matcher and palette
snaps are in git history (`e306b63` through `909cfa5`); do not restore them.

- **Why first (when it returns):** every sprite and texture after it has to fit
  it, so the owner's palette should exist before palette-dependent art is made.
- **Deliverable (future):** a new `mod/PLAYPAL` and its written contract, both
  owner-led. Do not assume any old reserved index ranges.
- **Done when:** the owner has approved a replacement palette, it ships, and
  the build has been checked with it. No palette chunk is claimed done today.

### 2. Weapon sprite set — M *(open; 2026-12-25 gun set + idle loop installed)*
Our own weapon in place of `PISG`. Not final: chunk stays open.

- **Current in-build set (2026-12-25; idle extended 2026-12-26; ready/flick 2026-12-28):** six pose
  frames are installed as `PISG` A–F at `BASE = 0.85`: idle (`gun-03.png`),
  transition (`gun-02.png`), aim/firing base (`gun-01.png`), firing flash
  (`gun-04.png`), recoil peak (`gun-05.png`) and recovery (`gun-06.png`), plus
  eight idle-loop frames G–N from `idle.1.png`–`idle.8.png` (processed to
  `graphics/generated/gun-idle-01..08.png`) at the idle scale. The transition is enlarged at ×1.12
  of idle; the four firing frames C–F use ×1.20. All fourteen are anchored by
  their visible art and bottom at y=168. Idle frames put their left edge at
  x=18 in the 320×200 weapon field, which leaves about 3 screen pixels between
  the gun and the health digits in the current window; the firing pose C–F
  uses x=52 so its bore sits under the crosshair at x=160; transition frame B
  sits midway at x=35. `tools/install_gun_frames.py` does the scaling and
  offsets; installed frames are A 149×115 (`grAb -10,-53`), B 171×129
  (`-22,-39`), C 184×138 (`-38,-30`), D/E/F 184×138 (`-38,-34`), G–N
  149×115 (`-10,-53`), plus the derived frames:
  `PISG X` 184×138 (`grAb -38,-46`, heavy-shot pulse),
  `PISG Y`/`Z` 149×115 (`grAb -10,-53`, idle charge fade), the heavy-only recoil
  frames `PISG [` 184×138 (`grAb -38,-50`) and `PISG ]` 184×138
  (`grAb -38,-42`), the heavy-return frames `PIHR A` 184×138
  (`grAb -38,-46`), `PIHR B` (`grAb -38,-38`) and `PIHR C` (`grAb -38,-34`), the
  heavy second-flash frame `PIHF A` 184×138 (`grAb -38,-46`), and the C-pose
  surge frames `PIHS A` and `PIHS B` 184×138 (`grAb -38,-30`). The
  `ready.2.png`/`ready.3.png` flick sources (processed to `gun-ready-02/03.png`)
  share B's transition scale and anchor; they install as charged
  `PICB C`/`PICB D` and uncharged `PIRF C`/`PIRF D`, all 171×129
  (`grAb -22,-39`).
  The owner-supplied glow art is `graphics/source/orange.pulse.png`,
  `Y.additive.png`, `Z.additive.png`, `2nd.flash.png` and the 8-panel
  `electricity-8panel.png`. Panels 4 and 5 are the same bolt layout, so panel 5
  is dropped and the seven unique panels are used. The active heavy arcs are
  full-frame overlays in `graphics/source/heavy-arcs/` (`first.png`, `first2.png`,
  `big1`–`big3.png`, `small1`–`small2.png`), rebuilt from the complete 336×378
  grid cells at 28% scale (94×106) so the glow is preserved while the effects
  are smaller. The installer layers `orange.pulse`/`2nd.flash` plus
  `first.png`/`first2.png` over the two orange firing flashes; `big1`–`big3` are
  under the gun on `PISG [`, `PIHR A` and `PISG ]`; `PIHR B`/`PIHR C` are clean;
  and `small1`/`small2` are over C in `PIHS A`/`PIHS B`. The old 4-panel
  `electricity.png` was superseded; it is archived in the Desktop
  `Brainstorming/Repo Archive/2026-12-28` cleanup.
  X replaces D and `PIHF A` adds the second flash for one tic; the two firing
  flashes carry the first two grid arcs. Y/Y/Z/Z play once when a saved full
  charge returns to idle. Normal D/E/F drop 4 virtual pixels; the heavy shot
  uses X/PIHF (16 px) and `[` (20 px), then returns through `PIHR A` (16 px),
  `]` (12 px), `PIHR B` (8 px), `PIHR C` (4 px) and C at 0. The heavy C hold is
  split 4/4/1 into `PIHS A`/`PIHS B` (arcs over gun) plus one final C tic. The heavy recovery still
  runs 32 tics. On release the transition is B 4 (halved from 8) followed by
  A 6, so the heavy shot's released-to-ready delay is 42 tics; the held-fire
  interval stays 36 tics. The idle loop runs G→H→I→J→K→L→M→N on a 2-tic clock and keeps A as the
  static fallback. The convenience copy `full-recoil.png` moved to the same
  Brainstorming archive in the 2026-12-28 cleanup; the installed heavy peak
  sprite remains the reference. See feature-status.md for state wiring and
  playtest status.
  The raw owner exports are `graphics/4.png` (aim, 1152×864), `5.png`
  (the current thumb-pressed ready pose, 1152×864), `6.png` (idle, 1152×888),
  `2.png` (flash, 1152×864), `1.png` (peak, 1152×864) and `3.png` (recovery,
  1152×864); the two additional ready-flick frames supplied as Desktop
  `6.png`/`7.png` are `ready.2.png` and `ready.3.png` (both 1152×864). The old
  `5.png` art is only in git history. There are also the eight idle frames
  `idle.1.png`–`idle.8.png` (all 1152×888, based on `6.png`). The idle frames
  were supplied as direct Aseprite PNG exports; `graphics/source/idle.ase` is
  kept only as an editable reference and is not part of the active pipeline. The numbers
  are not chronological: the intended firing order is **4 → 2 → 1 → 3**, i.e.
  C → D → E → F. `tools/process_gun_raw.py` clears faint alpha dust and
  resamples them to 135 px tall in premultiplied alpha with LANCZOS, producing
  `graphics/generated/gun-03/02/01/04/05/06.png`,
  `graphics/generated/gun-ready-02.png`, `graphics/generated/gun-ready-03.png`
  and `graphics/generated/gun-idle-01..08.png` (widths 175 for idle, 180 for the
  rest). The older raw idle export
  `graphics/gun-03-hires.png` was removed from the working tree (it remains in
  git history). The firing paths play C → D → E → F → C, and the shot action now
  resolves on D (flash). The firing pose C–F is anchored under the crosshair,
  and the player's bolt lateral spawn base is now **-1 map unit** plus the bob
  term, replacing the old -10.5 offset that compensated for the off-centre
  pose. Since 2027-01-02 the normal and heavy bolt `spawnheight` also adds a
  fixed +10 map-unit base on top of bob; enemy bolts keep their own offsets.
  The old
  eight-frame animation sets
  (`graphics/gun-0001..3.ase`, `PISC`/`PISE`,
  `tools/install_gun_animations.py`) were removed from the repo on 2026-12-25;
  the `.ase` sources are still in the owner's Brainstorming folder and in git
  history. `tools/make_forearm_wire_masks.py` derives the active per-source
  masks in `graphics/source/forearm-wire/` from the blue wire component on the
  forearm gauntlet, keeping that wire blue in every charged/orange-remapped
  pose. The owner approved the four-frame idle loop as a base (2026-12-25),
  supplied the remaining four frames, and on 2026-12-26 hand-cleaned AI drift and
  supplied direct Aseprite PNG exports; the eight-frame loop is installed from
  those PNGs. Any final hand adjustments remain owner work. The installer now
  derives the warm-gold charged idle set (`PISG O`, `PISG P–W`), the charged
  hold-pose variant `PICB A` and its pose-native glowing `PICB B` (used for the
  charged hold pulse and shield-blast recoil) from transition frame B, the
  charged flick frames `PICB C`/`PICB D` and uncharged flick frames
  `PIRF C`/`PIRF D` from `gun-ready-02/03.png`, the heavy-shot pulse `PISG X`,
  the second flash `PIHF A`, the under/over heavy arcs and the
  `PIHS A`/`PIHS B` C-pose surges, and the idle fade `PISG Y`/`Z` from the same
  idle/firing art and the owner's glow art; further hand-painted charged
  variants remain owner work, so chunk 2 stays open.
- **Earlier attempts (removed):** the code-drawn set (2026-12-11), the
  `graphics/gun.png` interim (2026-12-14), and the high-res eight-frame
  animation test (2026-12-22 to 25). The duplicate `gun.png` was removed from
  the working tree on 2026-12-26; the interim remains in git history. Obsolete
  gun studies `draft-0008.aseprite` (root) and
  `graphics/Sprite-0001.aseprite` were removed from the working tree on
  2026-12-25; they remain in git history. The old charged-shot art
  (`PISC`/`PISE`) and old animation sets were already gone. The current
  warm-gold charged idle variants and transition frames are generated from the
  owner's additive glow layers, not hand-painted; further hand-made charged art
  remains future work.
- **Bringing a drawing in:** for the idle loop, the owner's direct Aseprite PNG
  exports are `idle.1..8.png` in `graphics/`.
  `tools/process_gun_raw.py` cleans and resamples those raw exports into
  `graphics/generated/gun-03/02/01/04/05/06.png`,
  `graphics/generated/gun-ready-02.png`, `graphics/generated/gun-ready-03.png`
  and `graphics/generated/gun-idle-01..08.png`; then
  `tools/install_gun_frames.py` copies those source
  PNGs into `mod/sprites`, scales the set by `--base`, pulls the transition and
  firing frames with `--depth2`/`--depth1`, and writes offsets so all fourteen
  base frames share the `--left`/`--bottom` anchors. It also derives the
  warm-gold charged-idle set (`PISG O`, `PISG P–W`) from the idle frames, the
  charged/uncharged flick frames from `gun-ready-02/03.png`, and applies the
  forearm-wire masks from `graphics/source/forearm-wire/`. The installed frames
  are truecolor RGBA.
- **High-ready shield-rush art and button flick:** the approved render is
  `graphics/high-ready.jpeg`. The owner's remade whole-arm extension is
  `graphics/high-ready-raise.ase` (16 frames, 1200×1024, no white markers),
  exported as `graphics/high-ready-raise-0..15.png`. The installer selects the
  first 12 frames; the current rush uses **frame 12** as the base high-ready
  and lunge pose, `PISH L` (139×120 at `grAb (-3,-78)`), while frames 13–16
  remain unused. The old `PISH A–K` rise frames remain in the generated set but
  are no longer referenced by the rush. There is no weapon-layer lower or rise.
  The opening is a new one-shot **button flick**: the owner's Desktop
  `this.jpeg` and `then this.jpeg` are stored as `graphics/rush-flick-1.jpeg`
  and `graphics/rush-flick-2.jpeg`. `tools/install_rush_flick_frames.py` keys
  the green, fills the sight lens, scales both to the 120px base height, then
  applies the measured 1.13× gun-match scale and right/top-aligns them to
  `PISH L`. They are `PISR A` and `PISR B`, 147×136 at `grAb (+5,-78)`, and play
  once for **4 tics each** before `PISH L`. After the 40-tic window expires while
  the rush key is held, the two flick frames replay once with the orb hidden,
  then return to idle; there is no new window or further repeat. The gold charge orb uses
  `PLOR A–C`, copies of the approved gold heavy-bolt frames with zero offsets,
  as a non-damaging layer-9 overlay; it is hidden during both flick frames and
  appears only at `PISH L`, at the fixed final offset **140,81**. The layer uses
  `PSPF_ADDWEAPON`, so the engine adds the weapon baseline and follows the
  lunge's runtime bob offsets. There is no weapon-layer lower or rise. The lunge
  bob and detonation recoil add no sprites: they are runtime view and
  weapon-layer offsets.
  `tools/install_gun_sprite.py` remains for a single-drawing install. A drawing
  made at the original frames can also be dropped into `mod/sprites/` and given
  offsets with `tools/fix_sprite_offsets.py`.
- **Palette:** no custom palette is applied. The gun art and its installed
  `PISG` frames are truecolor; the old palette constraint was removed on
  2026-12-25.
- **Done when:** the pistol never appears in play, and the art is the owner's.

### 3. Bolt and explosion — S **done**
The two plasma visuals, from art by the project owner.

- **Delivered:** three-frame travel sets `PLSS` A–C, `PLSR` A–C and `PLSH`
  A–C (27×27, centred, normal-blended at alpha 1.0 in flight, dark pixels
  darkened to 40% alpha, colors straight from the sheet, with an attached
  blue/orange/red GLDEFS light) cut from the 3×3 owner
  `graphics/plasma-bolts.png` sheet (rows blue/orange/red, columns A–C);
  ordinary blue impact `PLSE` from the bottom row of
  `graphics/plasma-death.1.jpeg` (48×48, six frames) and its
  alternate `PLSD` from frames 6–12 of `graphics/plasma-death.2.jpeg` (48×81,
  seven frames), alternated per ordinary impact; full-size orange recolours
  `PLSP` (80×80, six frames) and `PLSQ` (80×135, seven frames) for the
  alternating explosive-bolt impact, with a slight actor bloom from 1.10× to
  1.25× and alpha fade; and the retained `PLSO` orange explosion for the
  blocked-melee bloom. All are PNG in `mod/sprites`.
  Both shield bloom actors also carry a warm orange-gold GLDEFS point light
(radius 144, height offset 24) while their frames play. Holding the rush key
with a full battery arms an invisible `RushGlow` follower carrying a radius-96
gold light at the player; it stays while the high-ready window is held, clears
on a cancel, and the explosion bloom replaces it after a committed lunge. The shield blast/rush sets `PLSB` and `PLSG` are separate 10-frame orange
  sets sliced by `tools/make_shield_explosions.py` from two owner sheets
  (5×2 cells, row-major): `graphics/shield-blast.jpeg` supplies the full-sphere
  blast and `graphics/shield-rush.jpeg` supplies the rush, clipped to its upper
  half for the ground hemisphere. The ordinary impacts and both shield effects
  use additive blending so the black cell background drops out and the glow
  survives. The earlier smooth-orb, first-sheet and cel passes are superseded.
- **How they are made:** `tools/make_bolt_sprites.py` now writes only `PLSO`
  `A–E` from the Aseprite explosion exports. `tools/make_bolt_travel_sprites.py`
  cuts the 3×3 `plasma-bolts.png` sheet into the three colour sets.
  `tools/make_plasma_death_sprites.py` makes `PLSE`
  (48×48), `PLSD` (48×81), and their full-size orange recolours `PLSP` (80×80)
  and `PLSQ` (80×135) from the two plasma-death sheets;
  `tools/make_shield_explosions.py` slices the current blast and rush sheets
  into their sets. Re-run the relevant tool whenever the art changes.
- **Offsets** (hand-tuned against the pistol, recorded in the generators): bolt
  sets `(13,13)` (burst centred), `PLSO` `(19,20)`, `PLSE` `(24,24)`,
  `PLSD` `(24,40)`, `PLSP` `(40,40)`, `PLSQ` `(40,67)`, shield
  sphere/hemisphere sets `(80,80)`.
- **Why derived sets rather than translations:** the art is true-colour, so
  palette translations do nothing to it. Each colour is its own sprite set.
- **Done when:** bolts and impacts are ours in both colours. Confirmed in game.

### 4. Enemy #1 — L
The plasma zombieman, our art.

- **Phase 1 version:** one rotation only (front-facing), full animation: walk 4,
  attack 2, pain 1, death 5, corpse 1.
- **Later version:** the remaining rotations.
- **Deliverable:** `POSS` frames, same names and offsets.
- **Done when:** the enemy never shows a Doom sprite. *The single biggest chunk;
  expect to break it into "walk", "attack", "death" sub-sittings.*

### 5. Pickups — S
Ammo cell, health, armour — whatever the slice map actually uses.

- **Deliverable:** replacement sprites for those only. Do not draw pickups the
  map doesn't place.
- **Done when:** no Doom pickup appears in the slice.

### 6. Core sound set — M
The sounds you hear constantly: weapon fire, bolt impact, explosion, enemy
sight/pain/death, pickups.

- **Deliverable:** short, punchy, same loudness, no clipping. Ours by
  construction (recorded, synthesised, or from a CC0 library).
- **Done when:** the slice map's fight sounds like its own game.

### 7. HUD — M
Replacing the status bar with our own: health, ammo, and the battery gauge
already drawn.

- **Deliverable:** a status bar lump of our design; the gauge stays as it is.
- **Done when:** no Doom status bar element is visible.

### 8. Fonts — S
Our own small and big bitmap fonts.

- **Deliverable:** `STCFN`-style small font and big font, consistent with the
  HUD.
- **Done when:** messages and menus use our lettering.

### 9. Player sounds — S
Pain and death.

- **Deliverable:** four or five sounds.
- **Done when:** the player never grunts in Doom.

### 10. Shell art — M
Title screen, menu backdrop, intermission.

- **Deliverable:** title pic, menu background, our own menu graphics.
- **Done when:** launching the game shows no Doom imagery.

### 11. Decals — S
Bolt scorch and explosion mark.

- **Deliverable:** our own decal graphics, plus our own `DECALDEF` if we stop
  borrowing generators.
- **Done when:** impacts leave our marks.

### 12. Texture and flat kit — L
A cohesive set for the slice map: walls, floors, ceilings, doors, switches, sky.

- **Deliverable:** a small kit used consistently — a kit of 20 good textures
  beats 200 borrowed ones.
- **Done when:** the slice map is built entirely from it.

### 13. Music — S
One track for the slice.

- **Deliverable:** a looping track that suits the combat pace.
- **Done when:** the map plays our music.

### 14. World sounds — S
Doors, lifts, switches.

- **Deliverable:** a handful of mechanical sounds.
- **Done when:** no Doom mechanism is audible.

### 15. Strings and text — S
Pickup messages, menu text, level names.

- **Deliverable:** our own `LANGUAGE` entries for what we actually show.
- **Done when:** no Doom-flavoured text appears.

### 16. Shield — S **(new content; the owner draws it)**
The shield becomes visible while held: its own sprite, owned by the shield and not
by the weapon (roadmap decision 6).

- **Why it is not part of the weapon chunk:** separate functionality and separate
  timing, and it has to survive the weapon being replaced. Nothing about `PISG`
  changes when this lands.
- **Deliverable:** `mod/sprites/SHLDA0.png` (held) and `SHLDB0.png` (absorb or
  parry flash). Optional later: `SHLDC0.png` (spent, recharging).
- **Canvas:** 160×144, the shield filling the frame edge to edge. It is drawn
  screen-space, bottom-right corner at (318, 198) of the 320×200 virtual screen,
  so it covers the lower right of the view. A screen-space image carries no
  `grAb` offsets — the canvas is the whole contract; the draw position is the
  implementation chat's to tune.
- **Palette:** no custom palette currently applies. Make the shield truecolor
  RGBA like the other owner art; do not use the rejected palette's index ranges.
  A future owner palette can revisit this when it exists.
- **Done when:** the shield appears when held, disappears when lowered, and no
  borrowed sprite is involved.

---

## Suggested working order

**For the vertical slice (roadmap Phase 1):** 2 → 3 → 4 (single rotation) →
12 → 6 → 7 → 5. The palette (1) is owner-led and reopened; it no longer blocks
the truecolor art work, and the stock Doom palette covers borrowed assets until
the owner defines a replacement.

The shield (16) is part of the slice too, but it is new content rather than a
replacement, so it can land whenever the art exists — it does not sit in the
order above.

That covers everything visible or audible in one playable map. Chunks 8–11 and
13–15 follow once the slice ships standalone.

**Deliberately deferred:** full multi-rotation enemy sets, player sprite,
multiplayer art, additional enemies, second weapons, more music. None of these
make the slice shippable.

---

## Chunk 0 (tooling, worth doing before chunk 2)

A small checker that lists the borrowed sprite and sound names our PK3 still
depends on, and fails while any remain. Right now that list is knowable from the
table above; once art starts landing, the checker becomes the "am I done?" test
instead of memory.

---

## Progress

- [ ] 1. Palette decision (reopened; owner-led replacement deferred)
- [ ] 2. Weapon sprite set
- [x] 3. Bolt and explosion
- [ ] 4. Enemy #1 (single rotation)
- [ ] 5. Pickups used by the slice
- [ ] 6. Core sound set
- [ ] 7. HUD
- [ ] 8. Fonts
- [ ] 9. Player sounds
- [ ] 10. Shell art
- [ ] 11. Decals
- [ ] 12. Texture and flat kit
- [ ] 13. Music
- [ ] 14. World sounds
- [ ] 15. Strings and text
- [ ] 16. Shield (new content)
