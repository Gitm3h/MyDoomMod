# Plasma Pistol — UZDoom mod

The Doom pistol fires plasma, and every fifth bolt is a heavy one that splashes
like a rocket and glows fire-orange instead of blue.

**[Download PlasmaPistol.pk3](https://github.com/Gitm3h/MyDoomMod/releases/latest)** —
a ready-to-load PK3, no build step: drag it onto `uzdoom.exe`, add it in ZDL, or
pass it with `-file`. Requires UZDoom 5.x and a commercial Doom/Doom II IWAD.

```
mod/zscript.txt     actors, weapon, player class, the whole shield
mod/mapinfo.txt     selects the player class (see "Why there is a player class")
mod/keyconf.txt     shield and parry bindings, under Options -> Customize Controls
mod/cvarinfo.txt    the two settings those bindings write
mod/GLDEFS          dynamic lights for the custom plasma bolts and shield blooms
build.ps1           zips mod/ into dist/PlasmaPistol.pk3
run.ps1             launches UZDoom with the PK3 loaded
test.ps1            loads the PK3 and reports ZScript errors
tools/              dev-only helpers (not shipped)
graphics/           raw exports; generated/ and source/ subfolders
screenshots/        in-game captures used by this README
docs/               roadmap, asset plan, process, feature status, engine notes
```

## What it changes

| | Vanilla | This mod |
|---|---|---|
| Pistol projectile | hitscan bullet | `FastPlasmaBall` (plasma bolt) |
| Bolt speed | plasma rifle 25 | **50** (double) |
| Fire rate | pistol cycle | normal cycle unchanged; the fifth heavy shot has a longer 32-tic recoil |
| Ammo | Clip | **Cell** (the pistol draws on the plasma rifle's ammo) |
| Every 5th bolt | — | `HeavyPlasmaBall`: 20 direct + `A_Explode(64, 112)`, rocket explosion sound, fire-coloured |
| Impact marks | none | `PlasmaScorch` for bolts, rocket-style `Scorch` for the heavy one |
| Projectile light | — | each bolt carries a matching dynamic point light: blue, heavy-orange or parry-red |
| Shield light | — | shield blast and ground rush carry a warm orange-gold dynamic light |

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

## Why the custom effects needed their own dynamic lights

`lights.pk3` binds the plasma rifle's light to the exact `PlasmaBall` class and
its `PLSS`/`PLSE` frames, and the rocket's to its frames. `FastPlasmaBall`,
`HeavyPlasmaBall` and `RedPlasmaBall` inherit the look but not those
class-keyed lights, so they flew dark. `mod/GLDEFS` now binds frame lights
directly to the custom classes: ordinary bolts use the vanilla blue
`PLASMABALL` color and size, heavy bolts glow warm orange and parry cues red.
The shield blast and shield rush bloom actors use a warm orange-gold point light
with radius 144. Their light definition has a 24-unit height offset because the
blooms are `+NOINTERACTION`, and UZDoom skips its usual lift-off-the-floor
correction for such actors. Holding the shield-rush key with a full battery
arms the smaller radius-96 warm-gold light at the player immediately. It lasts
through the high-ready window while the key is held and follows a committed
lunge; it dies when the explosion starts and hands off to the shield-rush
bloom light.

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

`graphics/source/preview.png` shows the original and three candidate remaps rendered from the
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
- Shield: holds, absorbs bolts for cells, parries them back, bursts explosive
  bolts, blocks melee and imp fireballs from the front while letting hits from
  behind through, slows to a walk while raised, and does not wake monsters.
- A parried bolt only comes back when the parry actually protected the player.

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
- The heavy shot's recoil is longer than the normal four-shot cycle. When fire
  is released, the return runs `PISG B` for **4 tics** (the transition, halved
  from 8) and then `PISG A` for 6, giving a 42-tic released-to-ready delay.
  While the trigger is held, heavy shots are 36 tics apart.
- The player's normal and heavy bolts spawn **10 map units higher and 1 map
  unit to the left** of the crosshair line; the gun-bob terms are still added
  on top. Enemy plasma-zombie bolts are unchanged.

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

![battery frames](graphics/source/battery-layers.png)

![battery in game](screenshots/ingame-battery.png)

![fully charged](screenshots/full-energy-bar.png)

*Fully charged: five bars lit, so the next trigger pull fires the explosive bolt.*

Art lives in `mod/sprites/BATT[A-E]0.png` — sprite `BATT`, frames A–E. It is
drawn as a **weapon psprite overlay** on layer 10 with `PSPF_ADDBOB` and
`PSPF_ADDWEAPON` cleared, so it neither bobs with the walk nor slides when the
pistol is raised or lowered. Consequence: the bar is visible while the pistol is
selected, and disappears when you holster it.

The art source is `graphics/source/battery.aseprite` — one Aseprite layer per charge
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

Held on the **right mouse button**, parried with **V**. Both are bindable under
*Options → Customize Controls → Plasma Pistol*.

- **Hold** — stops what comes at your front face:
  - an ordinary plasma bolt is absorbed and pays **1 cell**;
  - an explosive bolt is never absorbed — it detonates against the shield, shoving
    you back with no damage to you and normal splash to everyone else;
  - melee, hitscan and imp fireballs are stopped as well. Anything arriving from
    **behind** still hurts.
  - an explosive bolt, or your own shield blast or rush, shatters the shield: it
    cannot be raised for 3 seconds, then rebuilds automatically.
- **Hold pose** — once the shield has been held for about half a second
  (18 tics), the gun switches from the idle loop to the idle-to-fire transition
  pose (`PISG B`, or the warm-gold `PICB A` version when the battery is full).
  With a full battery the pose starts with the ready/button-flick sequence
  (`PICB A` 4 tics, `PICB C` 4, `PICB D` 4), then alternates every 2 tics
  between `PICB A` and its glowing `PICB B` frame. Releasing or losing the
  shield while still charged, without firing the blast, plays the two charged
  flick frames and then returns to the charged idle loop; the shot stays
  charged. A quick tap never shows this pose. The shield's own tap/absorb
  window is unchanged. The blue wire on the forearm gauntlet stays blue in the
  charged art instead of taking the warm-gold remap.
- **Walking speed** while the shield is raised, even with always-run on.
- **Parry** — press the parry key (or tap right mouse) as a bolt arrives, and it
  is sent back the way it came. Bolts closing within **300 units turn red and
  swell**: that is the cue. The parry catches within roughly 130 units and only
  during a **2–12 tic** window (about 0.06–0.34 s) after the press; pressing
  earlier than that does not become a delayed parry. One parry per tap.
  A parry only returns a bolt if it actually protected you — if you take damage
  anyway, the parry is silently discarded.
- **Shield blast** — with the battery full, primary fire while the shield is up
  detonates a bolt just in front of you. Short range, no self-damage, costs the
  four charge, and shatters the shield. A successful blast has a 46-tic rearm
  delay, four tics longer than the heavy shot's 42-tic released-to-ready time,
  so the trigger pull cannot become an immediate normal shot. During that delay
  the gun snaps to the glowing hold pose at strong recoil for 4 tics, then plays the uncharged
  ready/flick sequence once while rising over 32 tics (`PISG B` 8 tics,
  `PIRF C` 4, `PIRF D` 4, then `PISG B` for the rest), then returns to idle.
- **Explosion rush** — hold its own key with the gauge full. The press plays a
  one-shot button flick: **`PISR A` for 4 tics**, then **`PISR B` for 4 tics**,
  then holds the highest high-ready pose **`PISH L`**. There is no weapon-switch
  lower or rise. The flick plays once at the start of a cycle and does not loop;
  it always finishes even if the key is only tapped, and a tap then returns to
  idle without showing the orb. A **40-tic** window runs from the initial key
  down. The plasma orb appears only after the whole flick, at the fixed final
  high-ready position, and stays there while the pose is held. Right-click is
  ignored during the flick; once `PISH L` is held, a right-click commits: the
  shield comes up and the player lunges up to **384 units**, the charge going
  off on the first enemy reached, on a wall, or at the end of the lunge. The
  enemy hit takes a heavy direct hit, everything nearby takes the splash, and
  the shield takes the backblast so the player takes none. The blast shatters
  the shield and starts its 3-second rebuild. During the lunge the view and gun
  bob at twice their normal rates, with the charge orb staying locked to the
  gun; the bob stops at detonation. The end of every lunge is a violent recoil:
  the view snaps up and rolls, the gun kicks down and to the right, and a strong
  screen quake runs while the kick settles. If the 40-tic window expires while
  the rush key is still held, the two flick frames replay once (orb hidden) and
  the gun then returns
  to idle; there is no new right-click window and no further repeat. Releasing
  the rush key after the flick returns the gun to idle immediately. Rearming
  needs a fresh press. The warm-gold halo starts with the key down. Left-click
  is intentionally suppressed while the gun is in the rush states. The rush key
  goes first; the right-click is the shield key. If the shield is already held,
  release and click it again inside the window.

### One-time setup

The shield is driven by a key **alias** (`+plp_shield`) that sets
`plp_shield` in `mod/cvarinfo.txt`; the weapon polls it. It is deliberately not
the weapon's alt-fire: alt-fire makes the engine raise a weapon-fire noise alert,
and that woke monsters across the level when the shield went up.

If right mouse was previously bound to `+altattack`, set it once:

```text
bind mouse2 +plp_shield
```

or *Customize Controls → Plasma Pistol → Shield (hold)*. The mod sets no
default binds; `Parry (deflect)` and `Shield rush (full charge)` are listed in
the same menu for you to assign. The right-click is both the shield press and
the rush commit: hold the rush key first, then click the shield key inside the
40-tic high-ready window.

### Why it is built this way

Four things in this engine shape the implementation, all found the hard way:

1. **Damage is intercepted with `Inventory::ModifyDamage`**, not by watching
   health and not with god mode. That override receives the real `inflictor`,
   `source` and `angle`, so the shield knows who hit you and stops a lethal blow
   before it lands. A projectile that has already reached you is judged by the
   direction it was travelling (`-vel`), because at contact its position equals
   yours and a zero vector reads as "not in front".
2. **Alt-fire is not an input mechanism here.** Firing the weapon raises a noise
   alert; a bound alias that sets a CVar does not. The "held" state is polled from
   the input every tic rather than latched, because a press-and-release can skip
   the state change that would have cleared it — which read in game as the shield
   silently staying up.
3. **A parry must be idempotent per tic.** Zero-duration weapon frames can run
   the shield tick twice inside one game tic, so "one parry per tap" is enforced
   with a per-tic marker; relying on the window being closed by the first run
   returned two bolts from one tap.
4. **`Actor.Translation` is a `TranslationID`, not a string**, so a bolt cannot be
   recoloured in flight. The cue swaps it for a `RedPlasmaBall` variant instead.
   The swap happens outside the thinker iteration — mutating actors mid-loop is a
   crash.

`docs/feature-status.md` keeps the full list, including what still does not work;
`docs/references.md` lists the references worth consulting and explains how to
extract the 294 default `.zs` scripts that ship inside `uzdoom.pk3`, which is
where the correct API signatures came from.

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
