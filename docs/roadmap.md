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
- [ ] A short HUD/status bar pass so it doesn't look like Doom's.
- [ ] Packaged as a standalone folder: engine + our PK3 + our IWAD-free load
      path, launched with a script or a shortcut.

**Exit criteria:** a stranger can run it, play two minutes, and not see a single
Doom asset. **This is the gate for everything after it.**

**Decisions required during Phase 1:** the game loop question below.

---

## Phase 2 — The combat loop

The mechanics exist; the *game* around them doesn't yet.

- [ ] Decide and write down the core loop (see *Open decisions*).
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

## Open decisions

These are not answered yet, and each blocks work in Phase 2. Write the answer
here when it's chosen.

1. **What is the core verb?** Options: the shield as a defensive tool that
   converts damage into charge; a risk/reward loop where the rush *is* the main
   damage; or a resource-management loop where bolts are currency.
2. **What does the player lose by playing badly?** The shield currently makes
   damage very forgiving. Something has to be scarce enough to matter.
3. **Is the pistol the only weapon permanently?** One weapon with a rich verb set
   is a coherent design; three weapons with thin verbs is not.
4. **What is the setting, and does it justify a shield?** Art direction depends on
   it, and Phase 1 needs one.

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
