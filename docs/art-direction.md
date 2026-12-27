# Art direction lock

Status: **locked by the owner on 2026-12-27.** This is the visual reference for
shield/VFX work from here on. New effect art should match this lane; if a new
piece wants to leave it, raise that before installing it.

## Reference pair

These two owner-supplied sheets are the current standard:

- `graphics/shield-blast.jpeg` — full sphere shield blast, installed as `PLSB`
  (A–J).
- `graphics/shield-rush.jpeg` — grounded shield rush; the upper half is
  installed as `PLSG` (A–J).

Both are 5×2 sheets read row-major, sliced into 160×160 sprites at 10 frames ×
2 tics, with additive blending. Black cells/keyed backgrounds are part of the
effect, not a visible box.

## What the look is

- **Truecolor, warm and self-luminous.** White-hot cores, pale yellow/peach
  heat, saturated orange bodies, deep orange outer glow. Truecolor RGBA; no
  authored palette is used.
- **Red/orange-hot plasma energy**, not a clean geometric icon and not smoky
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
- Cool/blue/cyan/purple/green plasma.
- Photoreal smoke, dust, or fire-only effects.
- Normal-blending changes chosen just to simplify the art; the additive glow
  and bright overlapping layers are part of this style.
- A new sheet or generator with a different palette, rendering model, or motion
  grammar.

## How to check new work

1. Put full frames next to `shield-blast.jpeg` / `shield-rush.jpeg` at 160 px.
2. Check that the **palette, glow quality, silhouette vocabulary, and
   explosion-to-implosion motion** still belong to the same family.
3. Keep the rush's grounded upper-half shape.
4. If an effect would require a new direction, flag it before installing; do
   not let it silently replace this lane.

## Superseded directions

The shield effects have already been through a smooth generated orb, an
earlier symmetrical fire-sheet pass, and a cel-shaded red-plasma pass. Those
are history, not references. The current `shield-blast.jpeg` +
`shield-rush.jpeg` pair is the one to follow.
