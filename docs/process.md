# How we work

The project is long. These rules exist to keep it from drifting, not to add
ceremony. If a rule ever costs more than it saves, change the rule — but change it
here rather than quietly ignoring it.

---

## The documents, and the one question each answers

| File | Question it answers | Update when |
|---|---|---|
| `docs/roadmap.md` | Where are we going, and what is the next milestone? | At each milestone, and when a design decision is made |
| `docs/asset-plan.md` | Which borrowed asset is next, and is it done? | When a chunk is started or finished |
| `docs/feature-status.md` | What works, what is broken, what the engine refuses to do | Whenever behaviour changes — including when it *stops* working |
| `CHANGELOG.md` | What changed for a player, between releases? | At each checkpoint tag |
| `docs/references.md` | How does the engine actually behave? | When an engine fact is learned or corrected |
| `docs/parking-lot.md` | What have we decided *not* to build yet? | Whenever an idea arrives mid-task |
| `docs/regression-checklist.md` | Does the build still do everything it used to? | Before each tag |

**One question, one file.** If two documents answer the same thing, one will rot.
Move the answer to the right file and delete the copy.

---

## Rituals

### Starting a session (2 minutes)

1. Run the gate, and fix whatever it reports before going further:

   ```text
   powershell -NoProfile -ExecutionPolicy Bypass -File tools\status.ps1 -Chat planning
   ```

   `-ExecutionPolicy Bypass` is not optional on this machine: script execution is
   disabled by policy, so `-File` alone fails with an unauthorized-access error.
   The README's scripts have always been run this way; the ritual's command was
   missing it.

2. Read the **Known issues** table in `docs/feature-status.md`.
3. Read the current phase in `docs/roadmap.md`.
4. Read `docs/handoff.md` and continue from its **Next action**.
5. If the gate warns that the collaboration check-in is due, do that check-in
   before picking a chunk.
6. Pick **one** chunk from `docs/asset-plan.md`, or **one** issue.

### Closing a session (5 minutes)

1. Update `docs/feature-status.md` with whatever changed — especially anything
   that broke.
2. Tick or untick the chunk in `docs/asset-plan.md`.
3. Write `docs/handoff.md`: holder, what is in flight, the next action.
4. Run the gate again.
5. Commit. If a feature was confirmed in play, tag it.
6. Anything you wanted to do but didn't: add it to `docs/parking-lot.md`.

A session that ends without these five minutes is a session whose knowledge is
lost, and the next session pays for it.

### The baton

Only one chat works at a time. `docs/handoff.md` says which one and what is half
done; that is the only document that answers it, which is why it exists.

The gate fails (exit 1) on four things and reports a fifth without failing:

| Fails when | Why it matters |
|---|---|
| any uncommitted path in the repo | knowledge in the tree is knowledge about to be lost |
| more than 3 known issues are open *(enforced in the implementation chat only; reported elsewhere)* | the work-in-progress limit above |
| the chunk in flight is not the next unticked one | "no chunk starts before the one above it is ticked" |
| a chat works while another holds the baton | two investigations interleaved, the failure in this project's history |

Unpushed commits are **reported but never fail**: the network or the credentials
are not always available, and a gate that cries wolf gets ignored.

If the gate fails and the failure is not yours to fix, stop and say so. That is
the whole system: nothing here depends on anyone remembering.

### Collaboration check-in (every 24 commits)

The owner and the implementation chat review the collaboration at least every 24
commits. Tags named `collab-checkin-NNN` are the reset points.
`tools/status.ps1` reports the commit count since the latest tag and warns when
it reaches 24.

When due, or sooner if the direction changes:

1. Stop before starting the next chunk.
2. Ask the owner: "What did we do well? What could have been done better?"
3. Apply any agreed change to this file before the next step.
4. Tag the current HEAD `collab-checkin-NNN+1` and push the commit and tag.

---

## Planning and building happen in different chats

The repository is the memory; a chat is disposable. Work is split so that
high-level thinking does not have to compete with engine detail:

| Chat | Does | Produces |
|---|---|---|
| **Planning** | game loop, phases, scope, the open decisions in `roadmap.md` | edits to `roadmap.md` and `parking-lot.md` only |
| **Implementation** | one asset chunk or one bug | code, assets, `feature-status.md`, commits |
| **Art pipeline** | art direction, sprite contracts, colour/palette contracts | `asset-plan.md` contracts and ticks; **the owner draws the sprite art itself** |

Rules that keep it from fragmenting:

1. The planning chat never touches `mod/`.
2. The implementation chat never invents design: a decision goes into
   `roadmap.md` first, then gets built.
3. Every chat opens by reading these documents, not by remembering.
4. If it is not in the repository, it did not happen — including anything agreed
   in a chat.
5. **The owner draws the sprites.** The art chat's job is the contract — sprite
   names, canvas, offsets, colour rules, where the file goes — so a drawing
   lands in the engine unchanged. (Recorded 2026-12-11; code-drawn sprite passes
   were tried and rejected.)

Copy-paste openers for each kind of chat live in `docs/prompts.md`.

## Definition of done

A task is done when **all four** are true:

1. It works when played, not just when compiled.
2. `powershell -File test.ps1` still starts a map with no script errors.
3. `docs/feature-status.md` says so.
4. It is committed.

"No time to document it" means it is not done.

---

## Art-target confirmation

Learned from the forearm-wire fix on 2026-12-28; apply before every visual change:

1. **Confirm the exact part before editing.** For a visual bug, show the owner an
   annotated crop or mask overlay and get agreement on the line/element. If the
   target is ambiguous, ask; do not guess from "the blue thing." A perfectly
   preserved wrong line is still a failed fix.
2. **Verify the feature, not only the transform.** Pixel equality, a clean
   compile, and a packaged PK3 are necessary, not sufficient. Compare against the
   owner's reference at a useful viewing scale, including the owner's resolution
   when possible.
3. **Do not explain away a report as a stale build.** Check the target and the
   loaded build before suspecting the session; when the report is correct, own it.
4. **Change only the requested part.** No speculative colour preservation or
   scope creep; if an unrelated change slipped in, revert it and say so.
5. **Keep the owner's pictures.** Obsolete or wrong-target images go to
   Brainstorming with the attempt labeled; they are not deleted.

---

## Work-in-progress limits

- **One unverified mechanic at a time.** A mechanic that has not been confirmed
  in play blocks new mechanics.
- **One asset chunk at a time.** Art in progress blocks new art.
- **Three open bugs maximum.** If a fourth appears, one of the first three gets
  fixed or demoted to the parking lot with a reason.

These are not arbitrary: the failures in this project's history came from four
investigations interleaved, and from a feature that seemed finished but was never
verified.

---

## Parking lot rule

An idea that arrives while you are working is a distraction, not a plan. Write it
in `docs/parking-lot.md` with one line of context, and go back to the task. It
will be waiting, and it will be better for having been thought about later.

"It was obvious and quick" is how scope creep sounds from the inside.

---

## Anti-drift checks

**At each tag**, run `docs/regression-checklist.md` by hand. The shield blast
silently stopped working while we worked on the rush; nothing caught it until it
was noticed by chance. That checklist exists to catch exactly that.

**If a document and the code disagree, the code is right** — fix the document the
same day, or delete the claim. A stale document costs trust.

**When a fact is learned the hard way, it goes in the constraints list** in
`docs/feature-status.md`, including when it corrects an earlier entry. Two of the
"engine limits" recorded there were wrong for weeks and shaped work around a
false constraint.

---

## What we do not do

- No plan that cannot be finished in one or two sittings.
- No new mechanic while the slice is unshipped (see roadmap Phase 1).
- No palette-driven recolouring of the owner's art until the owner approves a
  new palette; the rejected palette is not to be restored. Truecolor owner art
  can proceed while the palette decision is reopened.
- No rewriting the docs wholesale. Small corrections, same day.
