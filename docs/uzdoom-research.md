# UZDoom / GZDoom research brief

Reference notes gathered for the Plasma Pistol mod. The point of this document is to
stop guessing at engine behaviour: almost every question we hit during the weapon,
HUD and shield work is answered by the engine's own shipped ZScript, which is
readable source.

---

## 1. What UZDoom is

UZDoom is the current continuation of the ZDoom lineage:

```
ZDoom (Marisa Heit)  ->  GZDoom (Christoph Oelckers)  ->  UZDoom (community fork)
```

- Home page: <https://zdoom.org/>
- Wiki: <https://zdoom.org/wiki/>
- Source: <https://github.com/UZDoom/UZDoom>
- Forum: <https://forum.zdoom.org/> · Discord: <https://dsc.gg/zdoom>
- Licence: GPLv3 or later.

The download page describes it plainly: *"The primary port, UZDoom … builds over
GZDoom in the same way GZDoom built over ZDoom"*
(<https://zdoom.org/downloads>). The project continues because GZDoom's
maintenance collapsed in 2025 and the community forked it
(<https://www.xda-developers.com/after-drama-tore-gzdoom-apart-uzdoom-v5-is-here-to-modernise-the-fps-classic/>).

Our local build is **5.0.3**, Vulkan renderer, at `C:\Users\M3h\Desktop\UZ\`.

---

## 2. The most useful discovery: the engine's own definitions are readable

Everything the engine defines for Doom actors lives in the source tree under
`wadsrc/static/zscript/`:

| What | Path |
|---|---|
| Monsters (Doom) | `wadsrc/static/zscript/actors/doom/possessed.zs` (ZombieMan, ShotgunGuy, ChaingunGuy, WolfensteinSS) |
| Weapons | `.../actors/doom/weaponpistol.zs`, `weaponshotgun.zs`, `weaponplasma.zs`, … |
| Player | `.../actors/doom/doomplayer.zs` |
| Ammo / pickups | `.../actors/doom/doomammo.zs` |
| Base classes (Actor, Weapon, Inventory, HUD) | `.../actors/`, `.../ui/`, `.../engine/` |

Raw file access is simple, e.g.
<https://raw.githubusercontent.com/UZDoom/UZDoom/trunk/wadsrc/static/zscript/actors/doom/possessed.zs>

This matters because our local `uzdoom.pk3` ships the base ZScript **compiled**, so
grepping it for actor definitions finds nothing. The GitHub source is the reference.

### Example: the real ZombieMan (authoritative, from `possessed.zs`)

```zscript
class ZombieMan : Actor
{
	Default
	{
		Health 20;
		...
		DropItem "Clip";
	}
	States
	{
	Missile:
		POSS E 10 A_FaceTarget;
		POSS F 8 A_PosAttack;
		POSS E 8;
		Goto See;
	Death:
		POSS H 5;
		POSS I 5 A_Scream;
		POSS J 5 A_NoBlocking;
		POSS K 5;
		POSS L -1;
		Stop;
	XDeath:
		POSS M 5;
		POSS N 5 A_XScream;
		POSS O 5 A_NoBlocking;
		POSS PQRST 5;
		POSS U -1;
		Stop;
	Raise:
		POSS K 5;
		POSS JIH 5;
		Goto See;
	}
}
```

Note the class name is `ZombieMan` (capital M); ZScript identifiers are
case-insensitive, so `replaces Zombieman` still matches. `A_NoBlocking` is what
spawns `DropItem "Clip"` — a subclass cannot remove an inherited drop list, which is
why the clip kept appearing next to our cells.

### Example: the real Pistol (`weaponpistol.zs`)

```zscript
class Pistol : DoomWeapon
{
	States
	{
	Ready:    PISG A 1 A_WeaponReady; Loop;
	Deselect: PISG A 1 A_Lower; Loop;
	Select:   PISG A 1 A_Raise; Loop;
	Fire:
		PISG A 4;
		PISG B 6 A_FirePistol;
		PISG C 4;
		PISG B 5 A_ReFire;
		Goto Ready;
	Flash:
		PISF A 7 Bright A_Light1;
		Goto LightDone;
	}
}
```

`A_FirePistol` shows two conventions worth copying:

```zscript
if (!weap.DepleteAmmo (weap.bAltFire, true)) return;
player.SetPsprite(PSP_FLASH, weap.FindState('Flash'), true);
```

- `weap.bAltFire` is how one function knows whether it was reached from the
  primary or secondary attack.
- `SetPsprite(PSP_FLASH, ...)` starts the flash sequence explicitly.

---

## 3. How a mod is packaged

A `.pk3` is a zip. Lumps that matter, by purpose:

| Lump | Purpose |
|---|---|
| `ZSCRIPT` / `zscript.txt` | ZScript source (classes, states, functions) |
| `MAPINFO` / `ZMAPINFO` | game/level/player-class definitions |
| `KEYCONF` | custom key bindings and menu sections |
| `MENUDEF` | custom menu pages |
| `LANGUAGE` | all user-facing strings |
| `CVARINFO` | custom settings that appear in the options menu |
| `SNDINFO`, `SOUNDINFO` | sound definitions |
| `GLDEFS` | dynamic lights |
| `ANIMDEFS`, `TEXTURES`, `DECALDEF` | textures/animations/decals |
| `SBARINFO` | legacy HUD format (superseded by ZScript HUDs) |
| `DECORATE` | legacy actor format (still supported) |
| `ACS` + `LOADACS` | map scripting |

Load order is command-line order; a later `-file` overrides an earlier one.

### Key binds (relevant to secondary fire)

From <https://zdoom.org/wiki/CCMDs:Customization> and
<https://zdoom.org/wiki/Adding_keysections>:

```
addkeysection <menu heading> <ini section>
addmenukey <description> <command>
defaultbind <key> <command>      // only binds if the key is unbound and the command has no bind
```

`addkeysection` + `addmenukey` is what makes a mod's control appear in
*Options → Customize Controls*. `defaultbind` never overrides a player's choice —
and that is why seeding `MOUSE2` may silently do nothing if the mouse button is
already bound to something else.

---

## 4. Weapon state machine (the part we got wrong)

From <https://zdoom.org/wiki/Classes:Weapon> and <https://zdoom.org/wiki/A_ReFire>:

- `Fire` / `AltFire` — primary and secondary attack sequences.
- `Hold` / `AltHold` — the **refire loops**. `A_ReFire` jumps to these when the
  attack button is still held. If `AltHold` is undefined it falls back to `AltFire`.
- `A_ReFire` called from the alt sequence returns to the **alt** loop, not `Fire`.
- A weapon **without an `AltFire` state never receives the secondary attack** at
  all. Polling `UserCmd.buttons` from `Ready` is not equivalent to having the
  state — the engine routes alt-attacks into `AltFire`.

Canonical held-secondary pattern:

```zscript
AltFire:
	PISG A 0 StartSecondary();     // once, on press
AltHold:
	PISG A 0 TickSecondary();      // every tic while held
	PISG A 1 A_ReFire;             // loops back to AltHold while held
	PISG A 0 EndSecondary();       // runs on release
	Goto Ready;
```

`UserCmd.buttons` bits: `BT_ATTACK` (primary), `BT_ALTATTACK` (secondary)
(<https://zdoom.org/wiki/Player_input_buttons>).

---

## 5. HUDs: use BaseStatusBar, not psprite overlays

<https://zdoom.org/wiki/Classes:BaseStatusBar>

`BaseStatusBar` is the supported way to draw custom HUD elements from ZScript. It
handles both the status-bar HUD and the fullscreen HUD, and the global `statusbar`
points at the live instance. `AltHUD` is the separate class for GZDoom's alternate
HUD.

Our battery gauge is currently a **psprite overlay on layer 10**, positioned with
`A_OverlayOffset`. That is a hack with real costs we have already paid for:

- psprite coordinates depend on the HUD mode (view height 168 vs 200),
- psprite vertical placement cannot be shifted when a status bar is drawn
  (`YAdjust` only applies with the bar hidden),
- weapon sprite anchoring needed hand-written `grAb` chunks.

A `BaseStatusBar` element positioned in virtual screen coordinates would remove all
three problems. Worth doing before adding more HUD features.

---

## 6. Conversions worth studying

### Total conversions (ship as standalone games on the engine)

| Project | What it demonstrates |
|---|---|
| **Ashes 2063 / Afterglow** | Full standalone TC: reloading, crouching, inventory, crafting, NPC dialogue, shops, side quests, destructible scenery — all over classic Doom mechanics (<https://www.gog.com/en/game/ashes_2063>) |
| **Total Chaos** | Atmosphere-first TC: high-res textures, 3D models, bloom, mouse look, custom engine build lineage (<https://store.steampowered.com/news/>) |
| **Blade of Agony** (WolfenDoom) | Standalone GZDoom TC: 36 levels, interactive NPCs, weather/shaders, achievement system, mutators (<https://github.com/Realm667/WolfenDoom>) |

### Partial conversions (keep Doom, replace systems)

| Project | What it demonstrates |
|---|---|
| **Brutal Doom / Project Brutality** | Weapon overhaul with secondary fires, gore/limb systems, enemy behaviour rewrites |
| **Embers of Armageddon** | DOOM-2016 weapons, upgrades and combat mechanics rebuilt in GZDoom |
| **Beautiful Doom** | Vanilla-faithful polish: effects, sounds, animations without changing balance |

Common technical traits: a custom `PlayerPawn` subclass, weapons built on
`Fire`/`AltFire`/`Hold`/`AltHold`, custom HUDs via `BaseStatusBar`, menus via
`MENUDEF`, settings via `CVARINFO`, and heavy use of inventory items as state
markers rather than globals.

---

## 7. Reading list

Engine reference (ZDoom wiki, still the GZDoom/UZDoom reference):

- ZScript language — <https://zdoom.org/wiki/ZScript>
- Actor states — <https://zdoom.org/wiki/Actor_states>
- Weapon class — <https://zdoom.org/wiki/Classes:Weapon>
- Weapon states — <https://zdoom.org/wiki/Weapon_states>
- `A_ReFire` — <https://zdoom.org/wiki/A_ReFire>
- `BaseStatusBar` — <https://zdoom.org/wiki/Classes:BaseStatusBar>
- `UserCmd` / buttons — <https://zdoom.org/wiki/Structs:UserCmd>
- KEYCONF keysections — <https://zdoom.org/wiki/Adding_keysections>
- MAPINFO — <https://zdoom.org/wiki/MAPINFO>
- PNG sprite offsets (`grAb`) — <https://zdoom.org/wiki/GrAb>

Source (authoritative):

- <https://github.com/UZDoom/UZDoom> — branch `trunk`
- Base actors: `wadsrc/static/zscript/actors/doom/`
- Engine C++ (state machine, psprite drawing): `src/p_pspr.cpp`, `src/p_mobj.cpp`,
  `src/r_things.cpp`, `src/p_actionfunctions.cpp`

Community:

- ZDoom forums — <https://forum.zdoom.org/>
- Doomworld editing forum — <https://www.doomworld.com/forum/3-editing/>
- Realm667 (monsters, weapons, textures) — <https://realm667.com/>
- ZDoom Discord — <https://dsc.gg/zdoom>

---

## 8. Engine traps we hit, with the reason

Recorded so they are not rediscovered the hard way.

| Symptom | Cause |
|---|---|
| Engine hangs at `LoadActors: Load actor definitions` with no error | Adding a `Tick` or `DamageMobj` override to our `PlayerPawn` subclass. Reproducible; removing the override loads fine. Avoid player-class virtual overrides. |
| Hard crash when a shield scan ran | `Destroy()` / `Spawn()` called **inside** a `BlockThingsIterator` loop — mutating the blockmap while iterating it. Collect into an array first, act after. |
| Crash from weapon `Ready`/`Select` | `A_GiveInventory` from those states. It works from `Fire` (the charge counter always did), but kills the build elsewhere. Grant by spawning a pickup instead. |
| Alt-fire did nothing | Weapon had no `AltFire` state; the engine has nowhere to route the secondary attack. |
| Secondary bind absent from the menu | `KEYCONF` needs `addkeysection` + `addmenukey`, not just `defaultbind`. |
| Weapon sprite off-centre / wrong height | PNG sprites need `grAb` offsets (8 bytes, two big-endian int32). Vertical placement of the weapon psprite is engine-controlled; `Weapon.YAdjust` only applies with the status bar hidden. |
| Zombiemen still dropped clips | Inherited `DropItem` cannot be removed by a subclass; `A_NoBlocking` spawns it. Must repeat the death frames and replace `A_NoBlocking`. |

---

## 9. Parked work: the shield secondary fire

Requirements, as specified:

1. Secondary fire key, bound to right mouse by default, exposed in the settings.
2. **Hold** — absorb incoming plasma bolts, each becoming 1 cell.
3. **Tap** (shortly before impact) — deflect the bolt toward the enemy's current
   position.
4. Explosive bolts cannot be absorbed, but a held shield protects from their
   splash.

State at time of parking:

- `AltFire`/`AltHold` states with `A_ReFire` are implemented per the documentation.
- Keyboard/mouse binding exists via `KEYCONF` (keysection + menukey + defaultbind).
- The engine **freezes on pressing the button**; the cause is not yet identified.
  The shield *logic* itself has been exercised successfully (forced on): it
  absorbed incoming bolts and the player collected the cells.
- The states are currently removed from `mod/zscript.txt` so the build is stable;
  the helper functions (`RaiseShield`, `LowerShield`, `ShieldTick`, `DeflectBolt`)
  and the player fields remain in the file for whoever picks this up.

Suggested next step: read `src/p_pspr.cpp` (state transitions, `A_ReFire`,
`SetPsprite`) and `src/p_actionfunctions.cpp` in the UZDoom source for 5.0.3, and
reduce the `AltFire` state to a single `A_Log` call to find which construct
freezes the engine before rebuilding the feature on top.
