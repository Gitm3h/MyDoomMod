# Art direction lock

Status: **locked by the owner on 2026-12-27.** This is the visual reference for
shield/VFX work from here on. New effect art should match this lane; if a new
piece wants to leave it, raise that before installing it.

## Reference sets

These owner-supplied sheets are the current standard:

- `graphics/shield-blast.jpeg` — full sphere shield blast, installed as `PLSB`
  (A–J).
- `graphics/shield-rush.jpeg` — grounded shield rush; the upper half is
  installed as `PLSG` (A–J). Both shield bloom actors carry a warm orange-gold
  GLDEFS point light (radius 144, height offset 24) for the duration of the
  burst. Pressing the shield-rush key with a full battery arms an invisible
  `RushGlow` follower carrying a smaller radius-96 gold light around the player.
  It persists through the rush buffer/lunge and is destroyed when the explosion
  bloom takes over; pressing the key again refreshes it.
- `graphics/plasma-death.1.jpeg` **bottom row only** — ordinary blue plasma
  impact, installed as `PLSE` (A–F). The top row is rejected because its
  side-on projectile perspective is wrong for an impact.
- `graphics/plasma-death.2.jpeg` **frames 6–12** — alternate ordinary blue
  plasma impact, installed as `PLSD` (A–G). Frames 1–5 are not used.
- **Explosive variants:** `PLSP` A–F and `PLSQ` A–G are full-size orange
  recolours of the same two burst shapes (80×80 and 80×135), used to alternate
  explosive-bolt impacts. They reuse the shapes, not a new source sheet.
- **Travel bolts:** `graphics/plasma-bolts.png` is a 3×3 sheet; rows are blue
  `PLSS`, heavy-orange `PLSH` and parry-red `PLSR`, and columns A–C are the
  in-flight loop at 27×27. Each color row is split into dark and bright pixels
  by luminance (Otsu); dark pixels are 40% alpha and bright pixels keep the
  sheet alpha, so the dark mass stays translucent. The rows use the sheet's
  original colors; no hue remap. Flight is normal-blended at actor alpha 1.0;
  the death states use additive at 1.0 for impact glow. Each bolt also carries
  a matching GLDEFS point light (blue, heavy-orange or parry-red) with radius
  84 and attenuation.

The shield sheets are 5×2, sliced row-major into 160×160 sprites at 10 frames ×
2 tics. `PLSE` is the bottom row of the first 6×2 plasma-death sheet, 48×48 at
six frames × 3 tics. `PLSD` is frames 6–12 of the second 6×2 sheet, 48×81 at
seven frames × 3 tics. The heavy `PLSP`/`PLSQ` variants are full-size 80×80 and
80×135, recoloured to the heavy bolt's orange and alternated independently;
their actor adds a slight bloom (1.10× growing to 1.25× with an alpha fade)
so the heavier attack reads larger as it fades. The travel bolt loop is three
27×27 frames at 2 tics each; flight is normal-blended at alpha 1.0 (the GLDEFS
light supplies its glow) and death uses additive at 1.0. All the impact and
shield effects use additive blending.
Black cells/keyed backgrounds are part of the effect, not a visible box.

## What the look is

- **Truecolor and self-luminous.** Truecolor RGBA, no authored palette. Hue
  follows the energy family:
  - Ordinary plasma bolts/impacts: blue/cyan with white-hot cores and a deep
    blue outer glow.
  - Heavy/shield bursts: orange/gold with white-hot cores, pale yellow/peach
    heat, saturated orange bodies and a deep orange outer glow.
- **Superheated plasma energy**, not a clean geometric icon and not smoky
  realism. Read it as an unstable, high-energy detonation.
- **Layered energy structure:** nested shock rings/shells, radial spikes,
  curling plasma folds, broken arcs, flying embers and small detonation
  pockets. Outer edges can be sharp and ragged; the light itself stays soft and
  bright.
- **Expansion and implosion:** the shape builds outward to a peak, then pulls
  back into a smaller dissipating core while the glow fades. Avoid a plain
  grow-and-vanish fade.
- **Additive glow is part of the look.** The black background must drop out and
  the bright parts should feed light into one another.
- **Density with readability.** It is busy on purpose, but the blast still has
  one readable center of energy. The ground rush uses the upper hemisphere
  with a flat base, not a floating full sphere.

## What breaks the lane

Unless the owner explicitly asks for one of these, do not mix them in:

- Cel shading, flat vector color blocks, or dark comic outlines.
- Clean radial gradients, perfectly smooth glassy orbs, or symmetrical icons.
- Swapping the established hue families, or introducing purple/green/other
  plasma colors without approval. Blue/cyan is the ordinary-plasma family;
  orange/gold is the heavy/shield family.
- Photoreal smoke, dust, or fire-only effects.
- Normal-blending the impact/shield effects. The in-flight travel bolt is the
  deliberate exception: normal-blended at actor alpha 1.0, with its glow coming
  from a GLDEFS dynamic light. The additive glow and bright overlapping layers
  are part of the effect style.
- A new sheet or generator with a different palette, rendering model, or motion
  grammar.

## How to check new work

1. Put full frames next to the matching reference: `shield-blast.jpeg` /
   `shield-rush.jpeg` for shield effects, the bottom row of
   `plasma-death.1.jpeg` for the first blue impact, frames 6–12 of
   `plasma-death.2.jpeg` for the alternate blue impact, and the full-size
   orange `PLSP`/`PLSQ` recolours for explosive impacts.
2. Check that the **palette family, glow quality, silhouette vocabulary, and
   explosion-to-implosion motion** still belong to the same family.
3. Keep the rush's grounded upper-half shape.
4. If an effect would require a new direction, flag it before installing; do
   not let it silently replace this lane.

## Superseded directions

The shield effects have already been through a smooth generated orb, an
earlier symmetrical fire-sheet pass, and a cel-shaded red-plasma pass. Those
are history, not references. The current `shield-blast.jpeg` +
`shield-rush.jpeg` shield pair, plus `plasma-death.1.jpeg` bottom row and
`plasma-death.2.jpeg` frames 6–12 for the alternating blue plasma impacts, are
the references to follow.
