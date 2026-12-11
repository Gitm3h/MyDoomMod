# Roadmap

Consulted after each milestone, not daily. The point of this document is to stop
the project drifting into "more mechanics" and to keep every session contributing
to a releasable game.

Engine: **UZDoom** (GZDoom family). Levels in **Ultimate Doom Builder**. Language
**ZScript**. Target: a **standalone release** — a total conversion that runs from
its own folder with no Doom IWAD.

---

## End state

A standalone boomer-shooter released on UZDoom:

- Original art, sound and levels. No id Software assets required to run it.
- A combat loop built around the shield, not the pistol: the gun charges the
  explosive bolt, the shield is how you survive and how you spend it.
- A handful of hand-made maps, a small enemy roster, a vertical slice's worth of
  polish applied to all of it.
- Sold or given away free; engine source available under GPL-2.0, our assets
  licensed separately.

---

## Guiding principles

1. **Original assets only.** Every texture, sprite and sound we ship must be ours
   or Freedoom-derived. Discovering this in month six would sink the release.
2. **The slice decides everything.** One map, one enemy, the full gun-and-shield
   loop, running standalone. If the pipeline fails there, the project fails —
   better to know in a month than a year.
3. **Measure, don't theorise.** `set plp_debug 1` exists; use it before the
   second hypothesis. See `docs/feature-status.md` for why this is a rule.
4. **Checkpoint working states.** Tag when something is confirmed in play.
5. **One new mechanic at a time, tested in play before the next.**
6. **Prefer engine features over clever hacks.** Every ZScript trick that fights
   the engine has already cost us days (velocity writes, button polling).

---

## Phase 0 — Foundations (done)

- Pistol firing plasma, double speed, every 5th shot explosive.
- Battery gauge, cell economy, zombiemen carrying the same gun.
- Shield: absorb, parry, explosive-bolt burst, melee/hitscan/fireball blocking
  via `ModifyDamage`, walking speed, deflecting, stationary blast, explosion rush.
- Damage is directional and stops lethal frontal blows.
- Debug switch, build/load-test scripts, living status doc, reference library.

**Exit criteria:** the mechanics sandbox is reliable enough to design around.
✔ Met.

---

## Phase 1 — Vertical slice (next)

Goal: prove the pipeline end to end, with original assets.

- [ ] One map built in UDB, using **only original textures/flats**.
- [ ] One enemy drawn and animated by us (Aseprite), modelled on the plasma
      zombieman but with our own art and silhouette.
- [ ] One original sound set: gun, impact, explosion, shield hit, shield blast.
- [ ] The pistol + shield loop complete and tuned inside that one map.
- [ ] The shield visible while held, as its own sprite (decision 6).
- [ ] A short HUD/status bar pass so it doesn't look like Doom's.
- [ ] Packaged as a standalone folder: engine + our PK3 + our IWAD-free load
      path, launched with a script or a shortcut.

**Exit criteria:** a stranger can run it, play two minutes, and not see a single
Doom asset. **This is the gate for everything after it.**

**Decisions required during Phase 1:** the setting (*Decisions* 4) and the
palette (*Decisions* 5). Both settled; palette chunk 1 is shipped, chunk 2
(the weapon sprite set) is next.

---

## Phase 2 — The combat loop

The mechanics exist; the *game* around them doesn't yet.

- [x] Decide and write down the core loop (see *Decisions*).
- [ ] Resource economy: how charge is earned, spent, and capped.
- [ ] Enemy answers to the shield: something that punishes holding it (a
      grappler? an area attack? a shield-stripper?), so the verb isn't free.
- [ ] Difficulty curve expressed as encounter design, not damage numbers.

**Exit criteria:** three encounters that require different shield decisions.

---

## Phase 3 — Content pipeline

> The replacement work is itemised, chunk by chunk, in **`docs/asset-plan.md`**.
> That file is the working list; this roadmap only says when it happens.



- [ ] Art conventions: sprite sizes, palette, animation frame counts, offsets
      (the gauge sprites already established the tooling).
- [ ] A sound pass with a consistent character.
- [ ] Enemy "kit": a reusable base class plus per-enemy variations, so a new
      enemy is art plus a dozen lines.
- [ ] A weapon kit, in case the shield is joined by a second tool later.

**Exit criteria:** adding a new enemy takes a day, not a week.

---

## Phase 4 — Level design language

- [ ] A map kit: the handful of sector/lighting tricks we use, documented, so
      maps look like one game.
- [ ] Encounter vocabulary: which shapes suit the shield, the rush, the blast.
- [ ] Six to eight maps, built to a stated length (5–10 minutes each).

**Exit criteria:** three maps that feel like one game played in sequence.

---

## Phase 5 — Systems breadth

Only what the loop needs:

- [ ] Pickups and progression (if any — the battery may be enough).
- [ ] Menu, options, keybinding screen for our actions.
- [ ] Save/load sanity with our inventory items.
- [ ] End-of-level and game-end screens.

---

## Phase 6 — Production and polish

- [ ] Content complete: all maps, enemies, sounds, art.
- [ ] Performance pass on the largest map.
- [ ] Playtest round with someone who has never seen it.
- [ ] Balance pass driven by that playtest.

---

## Phase 7 — Release engineering

- [ ] Standalone packaging: engine binary, our PK3, launcher, no IWAD needed.
- [ ] GPL-2.0 compliance: engine source availability statement, licence file.
- [ ] Our own licence for assets and code.
- [ ] Distribution page, screenshots, trailer-length capture.
- [ ] Version tag and changelog entry.

---

## Decisions

Answered. Numbers 1–3 were blocking Phase 2; numbers 4 and 5 were blocking
Phase 1 art.
The build decides the vocabulary: **cells** are the ammo the shield earns,
**charge** is the 0–4 gauge the gun earns. Do not use one word for both.

1. **Core verb: spending the charge.** The decision the player makes is what to
   do with a full 4-charge gauge — heavy bolt at range, shield blast at mid,
   explosion rush at contact. The rush is the strongest hit in the game (100
   direct plus splash) and it needs a clear approach, so the game is about
   **closing the gap**: the shield buys the approach, the rush cashes it.
   Shielding costs tempo, not health. The gauge is earned by firing and stalls
   while the shield is up, because primary fire with the shield raised goes to
   the blast, and only at full charge.
2. **What bad play costs: tempo first, health when flanked.** Health stays
   forgiving by design; the scarcity lives in the charge. Blocking is
   front-face only, so the way to die is to be surrounded — and the rush commits
   the player 384 units into a room. Consequence for Phase 2: the parked
   shield-punishing enemy is a **tempo** threat (a grappler, a shield-stripper),
   whose job is to make a held shield cost something, not a health fix.
3. **One weapon, permanently.** The pistol plus the shield's four verbs (absorb,
   parry, blast, rush) plus the heavy bolt is the arsenal. A second gun either
   competes with closing (a good ranged option) or duplicates the rush (a good
   close one). Revisit condition, stated now so it is not invented later: if the
   slice playtest reports the four-shot rhythm is monotonous, add one tool in
   Phase 5 using the weapon kit. Not before, and not three.
4. **Setting: a working industrial installation.** An operator in a facility
   where the same powered weapon is standard issue and the shield is a salvaged
   power buffer. Chosen because the code already assumes it (the enemies carry
   this exact gun and this exact every-fifth-shot rule), because hard-surface
   geometry is the cheapest art for a one-rotation enemy and a 20-texture kit,
   and because tight, cover-rich interiors are what a 384-unit lunge needs.
   **Art direction:** cold industrial greys, steels and browns for every
   surface; energy is the only saturated colour in the world. The palette
   mechanism and the reserved index ranges belong to decision 5.
5. **Palette: we author our own `PLAYPAL`.** This is asset-plan chunk 1. A
   standalone release has no IWAD to read a palette from, so the PK3 must carry
   one — and a palette lifted from the Doom WAD would itself be a Doom asset
   under principle 1. The real choice was authored versus Freedoom's; it is
   authored, because the colour trick has already claimed specific indices and
   we need them to stay where they are:

   | Indices | Used for | Where it is relied on |
   |---|---|---|
   | 176–191 | red "incoming" cue | `RedPlasmaBall` |
   | 192–207 | blue bolt in flight | bolt sprite |
   | 208–223 | fire/orange | heavy bolt translation target |
   | 232–239 | dark ramp | heavy bolt translation target |
   | 240–247 | dark rim | bolt sprite |

   That is **64 of 256 indices already spoken for** before an artist picks a
   colour. Authoring the palette lets us occupy those ranges deliberately; a
   borrowed palette puts them wherever it likes, and the bolt or the cue breaks.
   Consequence: the remaining ~192 indices are a cold industrial set, and chunk
   1's `references.md` page must list the reserved ranges explicitly so no later
   texture wanders into them. Shipped as `mod/PLAYPAL`, generated by
   `tools/palette/make-playpal.py`; the page is in `docs/references.md`.

6. **The shield is its own sprite, not part of the weapon.** It is drawn as a
   separate image owned by the shield, not by `PISG`: the shield has its own
   timing (held, parry window, blast, rush) and a later weapon must not have to
   carry a copy of it. For the same reason it is drawn screen-space by the
   shield's own code rather than as a weapon psprite — the weapon is free to
   change, or to be replaced, without touching the shield's art or timing.
   Consequence: the shield becomes visible in the slice, and its art is its own
   chunk (asset-plan 16) with its own sprite names. The mechanic is already
   implemented; only the visual is new, so the two land independently.

---

## Risks

| Risk | Mitigation |
|---|---|
| Scope creep into "more mechanics" | Phase 1 gate: no new mechanics until the slice ships standalone |
| Asset burden (art/sound/maps) under-estimated | Pipeline first (Phase 3), content second (Phase 4/6) |
| Engine lock-in | Accept it. Design and art transfer; code does not. Chosen deliberately. |
| Losing the plot between sessions | `docs/feature-status.md` for state, this file for direction |
| Perf on large maps | Slice early, measure on the largest map before producing more |

---

## Review ritual

At the end of each milestone:

1. Tick what's done here, and update `docs/feature-status.md` with what changed.
2. Ask: **does the current build still do everything Phase 0 claimed?** If a
   later change quietly broke an earlier feature, that's the bug to fix before
   starting new work.
3. Pick the next milestone from this file, not from whatever feels interesting.
