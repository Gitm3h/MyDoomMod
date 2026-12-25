# Test actors

Actors that exist for building test maps, not for the game. They are **not
shipped**: anything listed here must be removed or excluded before a release.

Place them in Ultimate Doom Builder with `mod/` loaded as a resource; they appear
in the thing list under the tag shown.

---

## `test-zombie` — `TestZombie`

Editor number **20001** (assigned in `mod/mapinfo.txt` via `DoomEdNums`; ZScript
has no `DoomEdNum` property, so a class alone is not placeable).

**Why not a bigger number:** a Doom-format map stores a thing's type in a signed
16-bit integer, so 33000 wraps to **-32536** and the engine reports
`Unknown type -32536`. Anything above 32767 fails in Doom format while working
fine in UDMF, which makes it a trap worth avoiding in both. 20001 is safe
everywhere.

| Property | Value | Why |
|---|---|---|
| Fire rate | **19 tics** per bolt | the same cycle as the pistol's `Fire` state (`A 4` + `B 6` + `C 4` + `B 5`) |
| Ammo | ordinary `FastPlasmaBall` only | heavy shots would muddy a parry or absorb test |
| Behaviour | fires **continuously** once it sees the player | its `Missile` and `ZombieHeavyShot` states are the parent's frames, but they `Goto Missile` instead of `Goto See`: it never breaks off to chase, and it keeps cycling rather than looping one state |
| Cadence | 26 tics per bolt (about one a second) | the real zombieman's own `Missile` timing (`E 10` + `F 8` + `E 8`), not a test-only rate |
| Explosive bolts | every 5th, as in the game | it inherits the real charge counter and the same every-fifth rule |

To make it fire faster for a quicker test, change the trailing `POSS E 8` to
`POSS E 1` in both `Missile` and `ZombieHeavyShot` (about 19 tics, the player's
own rate). The default is the authentic cadence, so a test reproduces what the
game actually does.
| Damage taken | **none** | `DamageFactor` zeroed for Normal, PlasmaSplash, Melee, Melee2, plus 1,000,000 health as a backstop |
| Pain | none | `PainChance 0`, `+NOPAIN`, so it never interrupts its firing |
| Drops | nothing | it cannot die |

### What it is for

- Parry testing: a steady, identical stream at a known rate.
- Absorb testing: bolts arrive at a predictable cadence.
- Rush and blast testing: an indestructible target that reports damage numbers
  without dying, so a test map never needs resetting or re-summoning.

**The actor announces itself** with `TESTZOMBIE spawned at map start` in the
console. That print is deliberate: it turns "is my actor in the map?" into a
one-line answer instead of a hunt. Test actors are dev-only, so console noise from
them costs nothing.

**Changing the editor number means re-placing.** A thing already in a map stores
its type; changing `mapinfo.txt` does not update things already placed. Either
re-place them, or edit the existing thing's type field.

### The heavy-shot loop, and why it mattered

`ZombieHeavyShot` first ended in `Loop;`, which returns to the nearest label -
itself - so after one explosive bolt the zombie fired nothing else. `tools/check_states.py`
now prints what every `Loop` returns to; run it after any state change.

### Known limits

- It needs line of sight once, then fires regardless. A wall between you stops
  the bolts, not the firing.
- It does not move, so it cannot test rush approach behaviour; place it and walk
  to it.
- Because damage is zeroed by factor rather than blocked by the damage gate, it
  will not show you how much damage a weapon *would* have done. Use a normal
  zombieman when the damage number matters.

---

## Test maps

Test maps are **dev artefacts**, like the actors here, and must not ship either.

While the mod has no art of its own, a test map has to borrow Doom 2's textures,
so `doom2.wad` is loaded as an editor resource alongside the mod. That is
expected and temporary: asset-plan chunk 12 (our texture kit) and the owner-led
replacement palette (chunk 1, reopened) exist to remove the IWAD from the
pipeline, after which test maps can be built from our own set.

Editor resource order in UDB (lower overrides higher):

```
doom2.wad          (top)
uzdoom.pk3
PlasmaPistol.pk3   (bottom - the mod must win any name collision)
```

## Adding another

1. `class TestSomething : <parent>` in `mod/zscript.txt`, with a `Tag`.
2. A number in the `DoomEdNums` block of `mod/mapinfo.txt`.
3. A row in the table above.
4. Rebuild (`build.ps1`) and reload the resource in UDB.
