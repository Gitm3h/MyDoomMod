# Shield secondary fire — deconstruction

Analysis only: no implementation. The goal is to separate the feature into parts that
can be judged, designed and tested independently, and to surface the questions that
the original description leaves open.

---

## 1. The request, restated

> The pistol gets a shield/deflection secondary fire.
>
> - Secondary fire key, bindable in settings, right mouse by default.
> - **Hold** the button: absorb incoming plasma bolts; each absorbed bolt becomes 1 ammo.
> - **Tap** the button within a fraction of a second before being hit: deflect that bolt
>   toward the enemy's position at the moment of deflecting.
> - Explosive shots cannot be absorbed, but a held shield protects from their splash.

That is five separable behaviours: key binding, hold-absorption, tap-deflection,
explosive special-casing, and the ammo reward.

---

## 2. Subsystems

### A. Input and binding

**Needs:** a secondary-fire control that appears in *Options → Customize Controls*,
seeded to the right mouse button, without overriding a player's own choice.

**Engine support:** `KEYCONF` with `addkeysection` / `addmenukey` / `defaultbind`;
the engine routes secondary attacks only into a weapon's `AltFire` state, so the
weapon must define one.

**Risk:** low. Known-good mechanism. The only trap is expecting `defaultbind` to win
over an existing binding — it never does.

---

### B. Shield state machine

**Needs:** distinguish three states every tic — idle, "button just went down"
(deflect window), "button held" (absorption).

**Engine support:** `AltFire` → `AltHold`, with `A_ReFire` looping `AltHold` while
the button is held and falling through on release. Window timing needs state that
persists across tics.

**Options for persistence:**

| Option | Verdict |
|---|---|
| Inventory items as markers | Blocked: `A_GiveInventory` from `Ready`/`Select`/`AltHold` crashes this build (works only in `Fire`) |
| Fields on the player pawn, set from a weapon state function | Worked in testing — the shield was driven this way |
| `level.time` stamps in the same fields | Works; one integer is enough for the tap window |

**Risk:** medium — this is where the current freeze lives. The state machine from
the documentation is correct in shape; something inside the `AltFire` body is not.

---

### C. Detecting "a bolt that is about to hit"

This is the crux, and there are only three ways the engine allows it:

| Approach | Mechanism | Status |
|---|---|---|
| **Damage hook** | override `DamageMobj` on the player and cancel the hit | **Blocked** — overriding `DamageMobj` or `Tick` on our `PlayerPawn` hangs actor loading |
| **Collision hook** | override `SpecialMissileHit` on the projectile | **Blocked** — this build has no such virtual |
| **Proximity scan** | each tic, find bolts near the player moving towards them | **Works** — demonstrated absorbing real zombie bolts |

The proximity scan is therefore the only viable mechanism, which makes "about to be
hit" a *geometric* question rather than a collision event:

- what radius counts as shielded (56 units was used experimentally),
- does the bolt have to be moving towards the player (dot product test),
- how to stop the scan eating the player's own shots (they spawn inside the radius
  and move outward).

**Risk:** medium. The mechanism works, but the *feel* depends entirely on the radius
and on whether a bolt can cross the radius between tics — ours move 50 units per tic,
which is close to the radius, so a bolt can plausibly skip through.

Components: detection, decision (deflect vs absorb), action (destroy/deflect/reward).

---

### D. Absorbing → converting to ammo

**Needs:** remove the bolt, give the player exactly 1 cell.

**Engine support:** removing an actor is trivial. *Granting* ammo is the problem:

| Method | Status |
|---|---|
| `A_GiveInventory("Cell", 1)` from the shield state | **Crashes** this build |
| Spawning a 1-cell pickup at the player's feet | Works — verified, the player collected them |
| Giving from a `Fire`-state context | Works (the charge counter does this) but the shield is not a fire state |

A spawned pickup is only collected when the player moves over it, so the reward is
delayed — acceptable, but it is a design decision, not an implementation detail.

**Risk:** low for the mechanic, medium for the *feel* of the reward.

---

### E. Deflection

**Needs:** re-aim the incoming bolt at "the enemy, where they are at the moment of
deflecting".

**Engine support:** nothing records who fired a projectile. The bolt carries a
`target` pointer (the shooter's intended victim), not its owner.

**Options:**

1. **Reverse the velocity** — fire it back along the path it came. Zero bookkeeping,
   but the enemy may have moved, and against a strafing enemy it can miss entirely.
2. **Aim at the nearest live monster** — needs a thinker scan; picks an enemy even
   when several are shooting, which may not be the one that fired.
3. **Track the shooter** — the zombie's attack would spawn the bolt itself and store
   a pointer (`tracer` or a custom field) to the shooter; the shield then aims at
   `shooter.pos` at deflect time. Most faithful to the request, and the only one
   that satisfies "where they are at the moment of deflecting".

**Risk:** low for 1–2, medium for 3 (touches the monster firing code that is
currently working).

---

### F. Explosive bolts

**Needs:** never absorbed (no cell), deflectable, and a held shield protects from the
splash.

Because interception happens in a proximity scan, the simplest semantics fall out
naturally: **the bolt is destroyed before it detonates**, so there is no direct hit and
no splash at all. That satisfies "protects from the splash" but is stronger than
described — it also cancels the direct hit.

The alternative (bolt hits, splash is negated) requires filtering explosion damage
per target, which needs a custom explosion, because `A_Explode` cannot exclude
individual actors.

**Risk:** low, but it is a **design choice to confirm**, not a bug to fix.

---

### G. Feedback

Currently none. Candidates: a shield hum/impact sound, a visual bubble, a battery-like
HUD element showing the shield is up. If visual feedback is wanted, it belongs in a
`BaseStatusBar` element rather than another psprite overlay.

**Risk:** low (if `BaseStatusBar` is used) to medium (another overlay).

---

### H. Edge cases

| Case | Present behaviour | Needs a decision |
|---|---|---|
| Bolt arrives while the shield is up but from behind | dot-product test still absorbs | probably fine |
| Player fires while shielding | absorbed bolts still processed; firing exits `Ready` | should firing cancel the shield? |
| Shield held when switching weapons | `Select` clears the held flag | fine |
| Player at maximum cells | pickup cannot be collected | absorb should still destroy the bolt |
| Multiple bolts in one tic | one array of up to 8 | fine |
| Save/load mid-shield | player fields are saved | verify |
| Co-op / other players' bolts | scan is per-player, absorbs *any* plasma bolt | needs a rule |

---

## 3. Open questions (need answers before design is final)

1. **What counts as "incoming"?** Only bolts from monsters, or any plasma bolt that is
   not the player's own?
2. **How long is the tap window?** (0.26 s was used; "a fraction of a second" is vague.)
   And does a tap refuse all bolts in the window, or only the first?
3. **Deflect aiming:** is "straight back" acceptable, or must it home at the shooter's
   current position? The latter needs the zombie to record its shots.
4. **Explosive + hold:** should the direct hit still land (only splash negated), or is
   "bolt neutralised, no damage, no cell" acceptable?
5. **The ammo reward:** is a pickup at the player's feet acceptable, or must the cell
   appear instantly in the counter?
6. **Power budget:** does shielding cost anything (movement speed, fire lockout,
   charge drain), or is it free while held?
7. **Visual feedback:** none, a sound only, or a visible shield/bubble?
8. **Co-op:** should it protect only the player holding it?

---

## 4. Suggested decomposition into deliverable stages

Each stage is independently testable, and none depends on the next.

| Stage | Deliverable | How to verify without input |
|---|---|---|
| 0 | `AltFire` state that only logs a message | run the map and read the console log |
| 1 | Tap window + held flag in player fields | forced-on debug build, log the flags |
| 2 | Proximity scan that logs what it finds | forced-on build against commuting zombies |
| 3 | Absorption (destroy) with no reward | forced-on build, count corpses/bolts |
| 4 | Reward via pickup | log "cell picked up" lines |
| 5 | Deflection, reverse-velocity | forced-on build, observe returned bolts |
| 6 | Explosive rules | forced-on build with heavy bolts |
| 7 | Shooter tracking + true aiming | needs the monster firing change |
| 8 | Feedback (sound / HUD) | visual check |

Stage 0 is the important one: the current freeze happens the moment `AltFire` runs,
so the first job is a state body so small that a failure isolates itself.
