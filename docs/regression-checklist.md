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

## Rush

- [ ] Rush key then shield (the working order) lunges and detonates.
- [ ] Lunge stops at ~384 units with nothing in the way.
- [ ] Lunge stops on an enemy, and on a wall.
- [ ] The gauge is emptied every time.
- [ ] A rush with the shield still up does not hurt the player.
- [ ] Release the shield mid-lunge, or have it break during the lunge, and the
      detonation hurts the player; no new shield-break timer starts from that
      blast if the shield was merely released.

## Engine

- [ ] `powershell -File test.ps1` starts a map with no script errors.
- [ ] `set plp_debug 1` produces `DBG` lines; nothing prints with it off.

---

## When something fails here

1. Write it into `docs/feature-status.md` under Known issues, with the date.
2. Fix it before the tag.
3. If it was caused by a change made for something else, say so in the commit
   message — that history is how the next regression gets caught faster.
