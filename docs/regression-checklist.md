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
- [ ] Lunge stops at ~384 units with nothing in the way.
- [ ] Lunge stops on an enemy, and on a wall.
- [ ] The gauge is emptied every time.
- [ ] During a full-length rush the view and weapon bob in three steps and the
      screen shakes at each footfall; the effects stop when the rush detonates.

## Engine

- [ ] `powershell -File test.ps1` starts a map with no script errors.
- [ ] `set plp_debug 1` produces `DBG` lines; nothing prints with it off.

---

## When something fails here

1. Write it into `docs/feature-status.md` under Known issues, with the date.
2. Fix it before the tag.
3. If it was caused by a change made for something else, say so in the commit
   message — that history is how the next regression gets caught faster.
