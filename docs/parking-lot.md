# Parking lot

Ideas that are **not** being built now. One line of context each, so future-you
knows what past-you meant.

Rule: an idea that arrives mid-task gets written here in the same minute, then
the task continues. Nothing here is a promise; it is a memory.

---

## Open, waiting for a slot

| Idea | Why it is parked |
|---|---|
| Aim deflection at the shooter | Needs bolts to carry a shooter pointer (`SXF_TRANSFERPOINTERS`). Small, but Phase 1 outranks it. |
| Side-arc absorption | Bolts arriving at the shield's edge are currently missed. Design question: should a shield block a glancing hit? Roadmap decision 2 leans **no** — front-face-only is what makes being surrounded lethal, so widening the arc weakens the answer to "what does bad play cost". |
| Line-of-sight check on the shield blast | It can detonate through a thin wall edge. |
| Hold-to-rush (press-and-hold the rush key) | Current trigger is a press with a 40-tic buffer. Holding would need re-arming while the shield is down, and risks firing later on its own. |
| Enemy that punishes holding the shield | The defensive option has no cost yet. Roadmap decision 2 gives it the job: a **tempo** threat (grappler or shield-stripper), not a health fix. Belongs to Phase 2. |
| Shield-visible HUD state | Show the shield's readiness in the HUD rather than only in the view. |

---

## Rejected

| Idea | Why |
|---|---|
| Unity port | Official Unity port has no scripting; Unity from scratch means rebuilding the engine. See the discussion recorded in the roadmap. |
| Removing `speed` during the rush freeze | It broke walking. The player is pinned by position instead. |
| Polling `GetPlayerInput` for buttons | Returns a constant for the local player. Engine delivers presses instead. |

---

## Deferred until after the slice ships

- Full multi-rotation enemy sprite sets.
- Player sprite (only visible in multiplayer/death).
- More music tracks.
- Intro / outro sequences.
- Difficulty levels beyond the default.

---

## How an item leaves this file

Either it becomes a chunk in `docs/asset-plan.md`, a decision in
`docs/roadmap.md`, or a bug in `docs/feature-status.md`. If it leaves without
landing in one of those, it does not exist.
