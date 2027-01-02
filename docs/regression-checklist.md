# Regression checklist

Run by hand **before each tag**, and after any change to shared code (the damage
gate, the weapon states, the shield tick, the charge inventory).

Ten things, two minutes. Its purpose is the failure we actually had: the shield
blast stopped working while the rush was being built, and nothing noticed until it
was found by chance.

Mark each ✔ / ✘ and file a known issue for anything ✘.

---

## Weapon

- [ ] Fires a plasma bolt; the bolt is visibly faster than a plasma rifle's.
- [ ] Every 5th shot is the heavy bolt: orange, splash, rocket crack.
- [ ] Both normal and heavy player bolts spawn 10 map units higher and 1 map
      unit left of before, while retaining both gun-bob terms; enemy bolts stay
      unchanged.
- [ ] After a heavy shot, releasing fire returns through `PISG B` for 4 tics
      (not 8) then `PISG A` for 6, ready 42 tics after the shot.
- [ ] The battery gauge fills with each shot and shows full before the heavy one.
- [ ] Shooting with the shield **down** works normally (the `Fire` state branches).

## Shield, held

- [ ] Bolts from the front are absorbed and pay a cell.
- [ ] A point-blank bolt pays a cell and does no damage.
- [ ] An explosive bolt bursts against the shield: no damage, shove, splash to
      others, no cell.
- [ ] Melee from the front is blocked; melee from behind hurts.
- [ ] Walking speed drops while the shield is raised, and returns afterwards.
- [ ] Raising the shield does not wake distant monsters.
- [ ] With a full battery, the charged hold pose plays the ready/flick intro at
      4/4/4 tics, then the 2-tic pulse; releasing without the blast plays the two
      charged flick frames and returns to charged idle with the shot still full.
- [ ] In charged idle, hold, flick, charge-up and heavy-shot frames the
      forearm gauntlet's blue wire remains blue while the plasma cells/coils
      are gold.
- [ ] A partial charge holds the blue ready pose and does not show the charged
      flick intro or exit.

## Parry

- [ ] Tapping the parry key with a bolt incoming deflects exactly **one** bolt.
- [ ] A parry press more than 12 tics before the bolt arrives does not reflect;
      a press 2–12 tics before it does.
- [ ] A bolt has to be inside the 130-unit catch range when the parry is attempted.
- [ ] A parry that fails to prevent damage returns no bolt.
- [ ] Bolts closing in turn red and grow.

## Blast

- [ ] With a full gauge and the shield up, primary fire detonates in front of the
      player, with no self-damage, and empties the gauge.
- [ ] With a partial gauge and the shield up, nothing fires and nothing is spent.
- [ ] A successful blast recovery plays the uncharged flick sequence once
      (ready pose 8 tics, two flick frames 4 tics each) during the slow rise,
      then the idle cooldown; it does not loop.

## Rush

- [ ] Rush key then shield (the working order) lunges and detonates.
- [ ] With full charge, the rush key plays `PISR A` for 4 tics, `PISR B` for
      4 tics, then holds `PISH L`; the gun never slides down or up.
- [ ] The charge orb is hidden during both flick frames, appears at the old
      final high-ready position when `PISH L` arrives, and stays there; the
      flick plays once and does not loop.
- [ ] A tap plays the flick once and returns to idle with no orb.
- [ ] Right-click is ignored during the flick and commits from `PISH L` onward.
- [ ] Releasing after high-ready returns to idle immediately; the 40-tic window
      still expires from the initial key-down and hides the orb.
- [ ] With full charge, pressing and holding rush: the 40-tic expiry triggers
      one replay of `PISR A`/`PISR B` with the orb hidden, then idle; it does
      not replay again while V remains held.
- [ ] The `PISR B` → `PISH L` gun size and position do not visibly snap; both
      use the matched gun scale and the orb stays at its existing final spot.
- [ ] Lunge stops at ~384 units with nothing in the way.
- [ ] Lunge stops on an enemy, and on a wall.
- [ ] The gauge is emptied every time.
- [ ] During a full-length rush the view and gun bob at double their normal
      rates (camera 36°/tic, gun 11.25°/tic); the charge orb stays locked to the
      gun and the bob stops at detonation.
- [ ] Every lunge ending (full distance, enemy or wall) triggers the violent
      end recoil: the view snaps up and rolls, the gun drops right/down, and
      the screen shakes.
- [ ] The view pitch/roll and gun offset settle with a small rebound over about
      eight tics, and mouse aim made during the recoil is not lost.
- [ ] No bob or end recoil plays during the flick, high-ready hold, or 40-tic
      replay.

## Engine

- [ ] `powershell -File test.ps1` starts a map with no script errors.
- [ ] `set plp_debug 1` produces `DBG` lines; nothing prints with it off.

---

## When something fails here

1. Write it into `docs/feature-status.md` under Known issues, with the date.
2. Fix it before the tag.
3. If it was caused by a change made for something else, say so in the commit
   message — that history is how the next regression gets caught faster.
