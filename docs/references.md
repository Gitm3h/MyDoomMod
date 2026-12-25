# Reference library

Sources to check before designing anything, and the ones that have already proved
their worth on this project.

## Primary references

| Source | URL | Use |
|---|---|---|
| ZDoom Wiki — ZScript | <https://zdoom.org/wiki/ZScript_features> | The language: classes, states, functions, properties. Companion pages on actor properties, states and functions. |
| ZDoom Wiki — DECORATE | <https://zdoom.org/wiki/DECORATE_format_specifications> | Legacy format; still useful for reading older mods and as a ZScript subset. |
| ZDoom Wiki — WAD format | <https://zdoom.org/wiki/WAD> · <https://moddingwiki.shikadi.net/wiki/WAD_Format> | Lumps, directories, naming conventions. |
| ZDoom Wiki — UMAPINFO | <https://zdoom.org/wiki/UMAPINFO> | Map metadata: names, par times, music. |
| UZDoom source | <https://github.com/UZDoom/UZDoom> | Wiki tab for API notes; the source tree holds the default scripts defining every base actor, weapon and player class. |
| Doom Wiki | <https://doomwiki.org> | Engine mechanics behind the behaviour: line types, sector types, damage rules. |
| ModdingWiki | <https://moddingwiki.shikadi.net> | Format specs for textures, sprites, sounds, level data. |

## Tutorials

| Source | URL |
|---|---|
| GZDoom/UZDoom Modding 101 | <https://dileepvr.github.io/gzdoom_modding_101> |
| ZScript Basics | <https://jekyllgrim.github.io/ZScript_Basics> |
| Knee-Deep in ZScript | <https://doom.teamouse.net/zstutorial> |

---

## The highest-value trick: the default scripts ship with the game

`uzdoom.pk3` in the game folder contains the **complete readable ZScript source** of
every base actor, weapon, player class and engine class - 294 `.zs` files under
`zscript/`. They are not compiled inside the pk3; they can simply be extracted.

```powershell
# one-off extraction to a local, gitignored folder
$py = "C:\Users\M3h\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
& $py -c @"
import zipfile, os
src = r'C:\Users\M3h\Desktop\UZ\uzdoom.pk3'
out = r'C:\Users\M3h\Desktop\MyDoomMod\dist\uzdoom-scripts'
z = zipfile.ZipFile(src)
n = 0
for name in z.namelist():
    if name.lower().startswith('zscript/'):
        dest = os.path.join(out, name.replace('/', os.sep))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, 'wb').write(z.read(name))
        n += 1
print('extracted', n, 'files')
"@
```

Then grep them instead of guessing. Key locations:

| What | Path |
|---|---|
| Actor base class | `zscript/actors/actor.zs` |
| Inventory / ModifyDamage | `zscript/actors/inventory/inventory.zs` |
| Powerups (protection, damage) | `zscript/actors/inventory/powerups.zs` |
| Doom monsters | `zscript/actors/doom/` (e.g. `possessed.zs` for ZombieMan) |
| Doom weapons | `zscript/actors/doom/weaponpistol.zs` etc. |
| Player classes | `zscript/actors/player/` and `zscript/actors/doom/doomplayer.zs` |
| HUD / status bars | `zscript/ui/` |

---

## What this corrected

Two "engine limits" recorded earlier in `feature-status.md` were wrong, because they
were tested with the **wrong signatures**. The correct ones, straight from the
default scripts:

```zscript
// zscript/actors/inventory/inventory.zs
virtual void ModifyDamage(int damage, Name damageType, out int newdamage, bool passive,
    Actor inflictor = null, Actor source = null, int flags = 0, double angle = 0.0) {}

// zscript/actors/actor.zs
virtual int SpecialMissileHit (Actor victim)

// zscript/actors/actor.zs
virtual void Tick() {}
```

So both **damage interception** (`ModifyDamage`, with `passive` meaning "we are being
hit", plus `inflictor`, `source` and `angle`) and **projectile interception**
(`SpecialMissileHit`, returning an **int**, not a bool) are available. Earlier probes
returned "non-existent virtual function" only because they were declared as
`override bool ...` with the wrong argument list.

Consequence for the shield: the damage-blocking heuristics (proximity god-mode, and
undoing damage from the health drop) can be replaced by a single `Inventory` item
that overrides `ModifyDamage`, which can judge the real attacker and direction, and
stops a lethal blow before it lands.

---

## Palette (stock Doom; replacement palette deferred)

The owner rejected the first authored palette on 2026-12-25. The PK3 no longer
ships a `PLAYPAL`; borrowed paletted textures, sprites and UI use the IWAD's
stock Doom palette. Owner-made sprites are truecolor RGBA and render as painted.

A replacement palette is still wanted for a standalone release. It is owner-led
and deferred: no reserved index ranges or palette design are assumed until the
owner defines one. The rejected palette's file, generator, matching tool and
documentation are preserved only in git history (`e306b63` through `909cfa5`);
do not restore them.
