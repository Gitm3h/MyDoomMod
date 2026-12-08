# Feature status

Living document. Update whenever a feature is added or its behaviour changes.

Last updated: after the directional-shield attempt.

---

## Implemented and confirmed working

### Plasma pistol
- Replaces the pistol. Fires `FastPlasmaBall`, a `PlasmaBall` at **double vanilla speed** (50 instead of 25).
- Uses **cells** as ammo (1 per shot), shared with the plasma rifle.
- **Every fifth shot is explosive**: four ordinary bolts, then a `HeavyPlasmaBall` — orange-translated, 20 direct damage plus `A_Explode(64, 112)`, rocket sound, scorch decal.
- The counter is `PlasmaPistolCharge` (max 8); the heavy shot consumes 4. Resets on level change.
- Impacts leave plasma scorch decals.

### Battery gauge
- Drawn as a psprite overlay, layer 10, at `A_OverlayOffset(10, 312, 166)`.
- Five frames: empty, then 2/3/4/5 bars; the single-bar layer is deliberately unused.
- Re-reads the charge every tic, so it keeps up while the trigger is held.
- Bob and weapon-offset flags cleared so it stays put when walking or switching weapons.

### Zombiemen
- `PlasmaZombie : Zombieman replaces Zombieman`.
- Fires `FastPlasmaBall` instead of hitscan, with the **same fifth-shot explosive rule**.
- Drops a **5-cell charge** (`SmallCell`) instead of a clip, by repeating the death frames and replacing `A_NoBlocking`.

### Shield (secondary fire, right mouse by default)
- Bound via `mod/keyconf.txt` (`addkeysection` + `addmenukey` + `defaultbind`), so it appears under *Options → Customize Controls → Plasma Pistol*.
- **Hold** — absorbs incoming bolts. The test is a **swept closest-approach** over the next tic, not a plain radius: a bolt must pass within **48 units** to be absorbed. Absorbing gives **1 cell**.
- **Tap** (within **7 tics** of pressing) — the shield refuses to absorb and instead **deflects** one bolt within **72 units**: it is destroyed and a new bolt is spawned travelling the reverse of its incoming path, owned by the player.
- **Explosive bolts** are never absorbed and give no cell. Hitting the shield they **detonate**: a burst visual, no damage to the player, a shove backwards, and normal splash damage (64 within 112 units) to everyone else.
- **Movement**: while raised, the player moves at **walking speed** even with always-run on (actor `Speed` halved to 0.5, restored on release).
- **Facing**: absorption only counts projectiles arriving at the front face (dot product against the player's angle).
- **Melee**: decided *before* the swing, not after. If any live monster is within **72 units in the front arc**, protection is applied for that tic; otherwise it is cleared. A killing blow therefore cannot slip through, and a monster behind the player still hurts.
- **Any hostile projectile**: the scan looks at every missile (Missile), not just the plasma bolt classes. Plasma bolts are absorbed for a cell; explosive bolts burst; **everything else — imp fireballs and any future projectile — is stopped**, with no cell.
- **Impact feedback**: a stopped projectile is allowed to **die in place**, so its own impact animation and sound play exactly as against a wall. Invulnerability is raised for that one tic so the blast cannot hurt the player, while anything else caught in it is still hurt. Deflected bolts burst against the shield before the returned bolt launches.
- **Shield blast**: with the gauge **full**, primary fire while raised detonates a bolt **56 units in front** of the player — short range, no self-damage, shove backwards, normal splash to enemies. Costs the 4 charge.

### Explosion visuals
- Both the heavy bolt's impact and the shield burst **expand while fading**: scale 0.7 → 3.4, alpha 0.85 → 0.05 over ~16 tics.
- Additive render style is applied only at the burst, so bolts in flight look normal.
- `PlasmaBloom` carries the same orange translation, so shield bursts match other heavy impacts.

---

## Known issues / not working

Reported by the player, in their words, as of the directional-shield build. Not yet
fixed.

| # | Issue | Notes |
|---|---|---|
| 1 | **Player takes melee damage with the shield raised** | The direction test only undoes damage when the *nearest* monster is in the player's front arc. With more than one enemy, or one at an angle, the hit lands. The engine exposes no attacker or damage direction (`DamageSource` / `DamageAngle` are unknown identifiers), so this is inferred, not known. |
| 2 | **Player takes damage from imp fireballs with the shield raised** | Same root cause as #1 — the damage gate is a heuristic, not a per-hit test. Fireballs are also not intercepted the way plasma bolts are: the scan only matches `FastPlasmaBall`, so imp projectiles are never absorbed or deflected. |
| 3 | **Raising the shield alerts enemies** | The quake that fires when a frontal hit is blocked was switched to a silent sound, but something still wakes monsters. Candidates to check: whether an empty sound name in `A_Quake` falls back to the default audible `world/quake`, the shield blast's `weapons/rocklx`, and the heavy bolt's `rocklx` death sound. |
| 4 | **Bolts are deflected from too far away** | The deflect range is **72 units**. Wanted: as close to the player as possible, so it reads as knocking the bolt aside with the shield rather than reaching out for it. Likely a range of ~40 or less, with the tap window adjusted to match. |

### Older, still-open items

| Issue | Notes |
|---|---|
| Point-blank bolts are not absorbed | They give no cell. A bolt fired from inside the shield is created after that tic's scan and reaches the player during its own first move. The spawn-time check did not work: a monster's projectile does not carry the player as `target` as assumed. |
| Deflection aims straight back, not at the shooter | A projectile records no shooter. True aiming needs the zombieman to stamp a shooter pointer on its bolts. |
| Point-blank shield blast has no line-of-sight check | It will detonate through a thin wall edge. |
| Fatal frontal blows still kill | The shield undoes damage a tic after it lands, so a blow that kills resolves first. |
| Demo recorded on the previous build | `dist\demo-session.lmp` only contains one damage event (a frontal shotgun blast, correctly blocked). It does not demonstrate issues 1–4, so a new recording is needed if these are to be diagnosed from playback. |

---

## Engine constraints discovered (all verified the hard way)

These shape every design decision. Check them before planning a new mechanic.

1. **Virtual overrides hang actor loading.** Overriding `Tick` or `DamageMobj` on our `PlayerPawn`, and `PostBeginPlay` on a projectile, all freeze the engine at `LoadActors: Load actor definitions` with no error message.
2. **`SpecialMissileHit` does not exist** as an overridable virtual in this build.
3. **`ModifyDamage` does not exist** either ("Attempt to override non-existent virtual function").
4. **`A_ReFire` in an alt-fire loop freezes the engine** once the button is genuinely held (~700 tics in). Use `GetPlayerInput(MODINPUT_BUTTONS, -1) & BT_ALTATTACK` instead.
5. **`A_GiveInventory` crashes outside `Fire`/`AltHold`** — it works from `Fire` (charge counter) and `AltHold` (shield cells), but not from `Ready`, `Select` or `AltFire`.
6. **Destroying or spawning actors inside an iterator** (`BlockThingsIterator` or `ThinkerIterator`) crashes the engine. Always collect first, then act.
7. **`BlockThingsIterator` from a weapon state did not return projectiles**; `ThinkerIterator` plus an explicit distance test works.
8. **Weapon state functions do not originate at the player** — `A_SpawnItemEx` from one spawns relative to the weapon.
9. **`player.cmd.forwardmove` writes have no effect** (the struct is copied). Movement changes must go through the actor's `Speed`.
10. Powerup-based damage reduction (`PowerProtection`) cannot be granted directly — it is internal and needs a `PowerupGiver`, and its percentage comes from `DamageFactor`.

---

## Pending requests

Active, in the player's priority order:

1. Shield must stop melee damage while raised (issue 1).
2. Shield must stop imp fireball damage while raised (issue 2).
3. Raising the shield must not alert enemies (issue 3).
4. Deflection range cut down so bolts are knocked aside at close quarters (issue 4).

Deferred:

- Absorb point-blank bolts for a cell (currently they give nothing).
- Deflection aimed at the shooter rather than straight back.
- Line-of-sight check on the shield blast.
- Close the fatal-blow gap; attribute damage to the real attacker rather than the nearest monster.
