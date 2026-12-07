# Plasma Pistol — UZDoom mod

The Doom pistol fires plasma, and every fifth bolt is a heavy one that splashes
like a rocket and glows fire-orange instead of blue.

**[Download PlasmaPistol.pk3](https://github.com/Gitm3h/MyDoomMod/releases/latest)** —
a ready-to-load PK3, no build step: drag it onto `uzdoom.exe`, add it in ZDL, or
pass it with `-file`. Requires UZDoom 5.x and a commercial Doom/Doom II IWAD.

```
mod/zscript.txt     actors, weapon, player class
mod/mapinfo.txt     selects the player class (see "Why there is a player class")
mod/keyconf.txt     adds the shield control under Options -> Customize Controls
build.ps1           zips mod/ into dist/PlasmaPistol.pk3
run.ps1             launches UZDoom with the PK3 loaded
test.ps1            loads the PK3 and reports ZScript errors
tools/              dev-only helpers (not shipped)
graphics/           art sources (.aseprite) and generated sheets
screenshots/        in-game captures used by this README
docs/               research notes and design write-ups
```

## What it changes

| | Vanilla | This mod |
|---|---|---|
| Pistol projectile | hitscan bullet | `FastPlasmaBall` (plasma bolt) |
| Bolt speed | plasma rifle 25 | **50** (double) |
| Fire rate | pistol cycle | unchanged (same state timings) |
| Ammo | Clip | **Cell** (the pistol draws on the plasma rifle's ammo) |
| Every 5th bolt | — | `HeavyPlasmaBall`: 20 direct + `A_Explode(64, 112)`, rocket explosion sound, fire-coloured |
| Impact marks | none | `PlasmaScorch` for bolts, rocket-style `Scorch` for the heavy one |

## Why the bolts left no marks

Vanilla decals are attached **by class name** in `decaldef.txt`:

```
generator PlasmaBall   PlasmaScorch
generator Rocket       Scorch
```

`FastPlasmaBall` and `HeavyPlasmaBall` inherit PlasmaBall's look but their names
match no generator, so the engine never gave them a decal generator — the bolts
flew, exploded, and left nothing. The `Decal` property sets that same generator
per actor, which is the safe fix (writing your own `decaldef.txt` would replace
the game's entire decal table, since only one DECALDEF lump is read).

## Why there is a player class

The obvious approach — `class PlasmaPistol : Pistol replaces Pistol` — does
**not** change the starting weapon on UZDoom 5.0.3. That was the first version
of this mod, and in-game nothing changed: the player still spawned holding the
vanilla pistol.

Diagnosed in-engine, three replacement probes at once:

| Probe | Result |
|---|---|
| `Zombieman replaces Zombieman` (scale 3) | **worked** — map things are resolved at level load |
| `Pistol replaces Pistol` (different ready sprite) | **no effect** on the spawned player |
| `DoomPlayer replaces DoomPlayer` (health 200) | **no effect** — player still 100 HP |

So `replaces` works, but `Player.StartItem` is resolved before mod classes are
registered: the player class's item list is frozen to the vanilla classes.
Naming the weapon from a replacement player class doesn't help either, because
the *player class itself* is not replaced.

What does work: select a player class explicitly from MAPINFO

```
GameInfo { PlayerClasses = "PlasmaPlayer" }
```

because that class's own `Default` block is parsed after this pk3's classes
exist. Two more behaviours of that block, both confirmed in-game:

- `Player.StartItem` / `Player.WeaponSlot` in a subclass **replace** the
  parent's lists rather than adding to them — so the full standard set is
  repeated in `PlasmaPlayer`.
- The **first** weapon in the start list is the one the player holds, so the
  pistol precedes the fist, exactly as in vanilla `DoomPlayer`.

`replaces Pistol` is kept anyway, so pistol pickups placed in maps still hand
out the new weapon.

![](screenshots/ingame-colours.png)

*Both bolts parked in front of the camera by a throwaway harness — same frame,
same renderer: vanilla blue on the left, the heavy bolt's translation on the
right.*

## The colour trick

No new art. Doom's plasma sprite is drawn from palette indices 192–207 (a blue
ramp, light to dark) plus 240–247 for its dark rim. One line remaps those onto
the palette's fire ramp, preserving brightness order:

```zscript
Translation "192:207=208:223, 240:247=232:239";
```

`graphics/preview.png` shows the original and three candidate remaps rendered from the
real `PLSS`/`PLSE` lumps in Doom2.wad with additive blending simulated.

## Play it

Requires UZDoom 5.x and a commercial Doom/Doom II IWAD. The scripts default to
the author's paths; override them if yours differ:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\run.ps1              # Doom2.wad, map01, skill 3
powershell -NoProfile -ExecutionPolicy Bypass -File .\run.ps1 -UzExe 'D:\Games\uzdoom.exe' -Iwad 'D:\Wads\Doom2.wad'
powershell -NoProfile -ExecutionPolicy Bypass -File .\run.ps1 -Warp 5 -NoSound
powershell -NoProfile -ExecutionPolicy Bypass -File .\test.ps1             # load-only check
```

`-ExecutionPolicy Bypass` is only needed on machines that block unsigned
scripts; on a normal setup `.\run.ps1` works directly.

Or drag `dist\PlasmaPistol.pk3` onto `uzdoom.exe`, or add it to a ZDL profile.

Because this mod sets `PlayerClasses`, it will fight with any other mod that
does the same, and it overrides the vanilla pistol rather than augmenting it.
Don't stack it on Brutal Doom / D4T / Corruption Cards yet.

## Knobs

| Want | Change |
|---|---|
| Different speed | `FastPlasmaBall` → `Speed` (vanilla is 25) |
| Stronger/weaker blast | `A_Explode(64, 112)` → damage, radius (rocket is `A_Explode()` = 128, 128) |
| Different heavy colour | the `Translation` string; see `tools/preview.py` |
| Heavy every Nth shot | the `4` in `A_JumpIfInventory(..., 4, ...)` and `A_TakeInventory(..., 4)` → N-1 |
| Use bullets instead of cells | `Weapon.AmmoType "Clip"` **and** `Player.StartItem "Clip", 50` |
| No splash, just colour | remove the `Death:` override in `HeavyPlasmaBall` |

Note: a pistol whose ammo type the player has none of is skipped at spawn and
you start with the fist — that is why an ammo change needs both lines.

## Verified

Working in UZDoom 5.0.3, confirmed in play:

- Pistol fires plasma, at the pistol's own rate; bolts are visibly faster than
  the plasma rifle's.
- The 5th shot is the heavy bolt: splash damage, rocket crack, orange flare.
- Both bolt types leave impact marks (plasma scorch / rocket scorch).

Checked mechanically before playtesting:

- Ammo is cells: the HUD shows the cell icon, and one shot costs exactly one
  cell (fired a shot through a harness and watched the count go 50 → 49).
- The per-level reset works: a harness player class planted four charges plus a
  matching map name (counter held — the ammo display read 14 = 10 + 4), then a
  stale map name (counter cleared — read 10), which is exactly the state a level
  change produces.
- The PK3 loads with no `Script error` and MAP01 starts (`.\test.ps1`).
- The player spawns holding this mod's pistol (verified by giving a test build
  150 starting bullets instead of 50 — the HUD showed 150).
- The heavy bolt renders fire-orange in-game (`screenshots/ingame-colours.png`), and
  spawning it produces no runtime errors, so `A_Explode` is valid.
- Every API used exists in `uzdoom.pk3` with the signature used here
  (`A_FireProjectile`, `A_Explode`, `A_JumpIfNoAmmo`, `A_JumpIfInventory`,
  `A_GunFlash`, and the `Pistol`/`PlasmaBall`/`DoomPlayer` definitions).

Not verified: how it *feels*. Balance numbers are one-line edits away.

## Known quirks

- The fifth-shot counter persists across weapon switches, so "fifth" counts
  fired bolts, not trigger pulls in a row. It clears on death and on level
  change.
- Dry-firing is intercepted with `A_JumpIfNoAmmo`, so clicking on an empty cell
  pool does not advance the counter.
- Entering a new level clears the counter. Inventory survives a level change, so
  without this the blast would follow the player into a map they have not seen
  yet — the reset lives in the pistol's `Ready` state, comparing the player's
  `seenMap` against `level.MapName`.
- The heavy shot adds 8 tics of recovery (`PISG C 8`), so it fires a touch
  slower than the four before it. Set it to `PISG C 4` for a constant rate.

## Legal

This mod ships no id Software assets: it contains only ZScript and a MAPINFO
lump, and it requires the player to own a commercial copy of Doom or Doom II.
The Doom engine source is GPL-2.0; this mod's own code is MIT (see LICENSE).

## Battery bar

The HUD shows a battery that fills as the next explosive bolt charges:

| Charge | Frame | Bars |
|---|---|---|
| 0 (no shot fired yet) | A | empty |
| 1 | B | 2 |
| 2 | C | 3 |
| 3 | D | 4 |
| 4 (next shot is explosive) | E | 5 |

The gauge jumps from empty to two bars on the first shot, then lights one bar per
shot; the artist's single-bar layer is intentionally unused.

![battery frames](graphics/battery-layers.png)

![battery in game](screenshots/ingame-battery.png)

![fully charged](screenshots/full-energy-bar.png)

*Fully charged: five bars lit, so the next trigger pull fires the explosive bolt.*

Art lives in `mod/sprites/BATT[A-E]0.png` — sprite `BATT`, frames A–E. It is
drawn as a **weapon psprite overlay** on layer 10 with `PSPF_ADDBOB` and
`PSPF_ADDWEAPON` cleared, so it neither bobs with the walk nor slides when the
pistol is raised or lowered. Consequence: the bar is visible while the pistol is
selected, and disappears when you holster it.

The art source is `graphics/battery.aseprite` — one Aseprite layer per charge
step. `tools/battery/export-user.lua` writes each layer out as a PNG through
Aseprite's batch mode, and the five frames in `mod/sprites/` are the charge
levels cropped from those exports:

```powershell
& 'C:\Program Files (x86)\Steam\steamapps\common\Aseprite\Aseprite.exe' `
    -b --script tools/battery/export-user.lua
```

(`tools/battery/make-battery.lua` is an older placeholder generator; it writes
its own `.aseprite` under `tools/` and is not part of the shipped art.)

Position is one line in `UpdateBatteryBar`: `A_OverlayOffset(10, 312, 166)`,
which puts the gauge just above the status bar's ammo counters. The layer is
drawn with `PSPF_ADDBOB` and `PSPF_ADDWEAPON` cleared, so it neither bobs with
the walk nor slides when the pistol is raised or lowered. Psprite offsets are
not screen pixels: on a 1360×768 window one unit is roughly 3.2 px across and
3.8 px down from the top-left of the screen, after the weapon offset was
removed.

## Zombiemen carry the same gun

The pistol zombies are replaced by PlasmaZombie : Zombieman, which fires
FastPlasmaBall instead of hitscan and applies the player's every-fifth-shot
rule: four ordinary bolts, then one explosive HeavyPlasmaBall.

The counter is the same PlasmaPistolCharge inventory item the player uses,
driven entirely from state functions - reading an actor field inside an action
function trips ZScript's "self pointer used in ambiguous context".

They drop **one small cell charge (5 cells)**. That is done by repeating the
death frames and calling a replacement for A_NoBlocking, because a subclass
cannot remove an inherited DropItem and A_NoBlocking is what spawns the
vanilla clip.

## Secondary fire: the shield

Hold the secondary fire button (right mouse by default) to raise a shield that
absorbs incoming plasma bolts; tap it just before impact to deflect one.

- **Hold** - any incoming bolt within 128 units is destroyed. An ordinary bolt
  becomes **1 cell**; an explosive bolt is destroyed but gives nothing.
- **Tap** - for ~0.2 s after the button goes down the shield refuses to absorb,
  and if a bolt comes within 72 units it is sent back the way it came (same
  speed, now owned by the player, so it can hurt monsters).
- The shield only works while the pistol is out and in its ready/hold state.

The bind is added by mod/keyconf.txt with ddkeysection + ddmenukey, so it
appears in *Options -> Customize Controls -> Plasma Pistol*. defaultbind seeds
the right mouse button but never overrides a choice the player already made.

Three engine findings that shape the implementation, all verified in this build:

1. A_ReFire inside the alt-fire loop **freezes the engine** once the button is
   genuinely held (~700 tics in). The hold loop instead tests the button with
   GetPlayerInput(MODINPUT_BUTTONS, -1) & BT_ALTATTACK.
2. BlockThingsIterator from a weapon state did not return the bolts; the scan
   uses ThinkerIterator plus an explicit squared-distance test.
3. A bolt travels 50 units per tic, so it can cross a small radius between two
   scans - hence 128 units for absorption.

## Releasing

`dist/` is gitignored — the PK3 is a build artifact and lives only as a release
asset. Pushing a `v*` tag makes GitHub build it from `mod/` and attach it
(`.github/workflows/release.yml`):

```powershell
git tag v0.1
git push origin v0.1
```

In GitHub Desktop: History → right-click the top commit → **Create Tag…** →
`v0.1`, then **Push origin** (which pushes tags too). The workflow asserts the
PK3 has `zscript.txt` at its root before attaching it.
