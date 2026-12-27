# Handoff

What is **in the air**, and who has it. One question, this file.

`feature-status.md` says what works. `asset-plan.md` says what is finished.
This says what is half done, and where the next session starts. Written at the
close of a session, read at the opener of every session, by all three chats.

Holder: none
In flight: nothing
Art direction: **locked** to the current owner-supplied orange/white additive plasma shield look; read docs/art-direction.md before any new effect work.
Next action: owner playtests the new three-frame plasma travel loop cut from plasma-bolts.png (rows blue PLSS, heavy-orange PLSH, parry-red PLSR; columns A-C, 27x27, 2 tics per frame, normal-blended at alpha 1.0 in flight, dark color rows at 40% alpha, each with its GLDEFS blue/orange/red frame light), the new warm orange-gold GLDEFS lights on the shield blast/rush blooms, and the shield-rush player aura (armed on the full-charge rush key press, refreshed by pressing again, handed off to the explosion light) and the alternating plasma impacts: ordinary bolts (first death PLSE A-F from the bottom row of graphics/plasma-death.1.jpeg at 48x48; second death PLSD A-G from frames 6-12 of graphics/plasma-death.2.jpeg at 48x81; both additive, 3 tics per frame; ordinary-bolt counter) and explosive bolts (full-size orange recolours: first PLSP A-F at 80x80; second PLSQ A-G at 80x135; separate heavy-impact counter; A_Explode preserved; both branches bloom from 1.10x to 1.25x with alpha fade) alongside the current owner-sheet orange shield blast and dedicated rush-sheet upper-hemisphere explosion (10 frames expanding then collapsing/fading, additive), the full-glow heavy-shot electricity redo from the seven unique panels of the new grid (first two arcs over the firing flashes, the three big surges under the gun on the peak/early return, clean PIHR B/C, then two small surges over the gun on PIHS A/B before the final clean C tic), the doubled-delay heavy recoil with the PIHR return steps, the deeper heavy-shot kickback (X/[ / ]), the warm-gold full-charge idle with the Y/Y/Z/Z fade and heavy-shot X pulse, the centered C–F firing pose with the midway B transition and bob-only bolt spawn, the cleaned eight-frame idle loop built from the direct PNG exports (and finishes any final hand adjustments), plus the free shield regeneration, self-breaking shield blasts/rush, the rush running bob/shake, 0.5 s shield-blast fire lockout and 2–12 tic parry window, the 4 px D/E/F recoil drop and recoil/bob/Hold; the replacement palette and hand-drawn charged/firing art are owner-led and deferred
Blocked on: nothing
Last session: 2026-12-25/27, implementation chat, extended the idle loop to
              eight frames (PISG G–N; idle.1–idle.8 at a 2-tic cadence); the
              owner then hand-cleaned AI drift and supplied direct Aseprite PNG
              exports, which were copied from the Desktop and are the active
              idle input (`source/idle.ase` remains reference only); cleaned up
              `graphics/` into raw at the top level, `generated/` for processed
              gun sources, and `source/` for editable/reference art; removed the
              15-cell shield regeneration
              cost, made the shield blast and rush
              shatter the shield, added an 18-tic no-fire window after a
              successful shield blast, and made the reflect live only 2–12 tics
              after a parry press while keeping the 130-unit catch; added
              no-sprite running bobbing and footfall shake to the rush; earlier
              reverted the glove-mismatched
              replacement frames, pulled firing frames D/E/F down 4 virtual pixels
              (C resets), centered the C–F firing pose under the crosshair, put
              transition frame B midway between the idle and firing anchors,
              removed the lateral bolt base so the bolt follows the bob only,
              added generated orange full-charge idle sprites (PISG O/P–W) and
              wired the charged idle loop and shield-hold fallback; added the
              heavy-shot pulse PISG X and idle fade PISG Y/Z from the owner's
              additive glow layers; added heavy-only deeper recoil frames
              PISG [ / ] (X 16 px, peak 20 px, recovery 12 px vs normal 4 px),
              added PIHR A/B/C return steps and doubled the heavy-shot delay to
              the next shot (held 36 tics, released 46 tics); added the second
              heavy flash PIHF A and baked the four owner-supplied electricity
              stages into the heavy peak/return frames; then replaced those
              baked stages with the new 8-panel grid's under/over arrangement
              (first arc over both firing flashes, big1-3 under gun, clean
              PIHR B/C, small1-2 over gun in PIHS A/B after splitting the C hold
              4/4/1); then rebuilt the arcs from the full 336×378 grid cells
              at 28% scale to restore the full glow and shrink the effects;
              after confirming panels 4 and 5 are the same bolt layout, dropped
              panel 5 and kept the seven unique panels (adding first2,
              promoting panel 6 to the third big surge, dropping small3 and
              PIHS C, and returning the C split to 4/4/1 with PIHS A/B), removed the
              rejected PALETTE and restored truecolor
              gun/bolt art; owner confirmed the D-frame projectile looks right;
              then replaced the shield blast/rush visuals with the generated orange
              sphere/hemisphere sets (10 frames x 2 tics, expand then implode),
              adding a ground flag to ShieldBurstAt and removing the extra rush
              PlasmaBloom spawn; then rebuilt the shield blast sprites from the
              owner's 5x2 graphics/shield-blast.jpeg grid, scaled to 144 px with
              a soft edge fade while leaving the shield rush on the generated
              hemisphere; the owner found that sheet too symmetrical and too
              fiery, so both shield effects were rebuilt as generated
              cel-shaded red-plasma sets with hard outlines, flat color bands,
              plasma filaments and shards, and the actors switched from additive
              to normal blending; the owner then replaced the shield-blast sheet
              and asked for the new sheet instead, so both sets were rebuilt from
              the updated graphics/shield-blast.jpeg and the actors returned to
              additive blending; then added a dedicated graphics/shield-rush.jpeg
              sheet for the rush, keeping the blast sheet untouched and masking
              the rush frames to the upper hemisphere; then replaced the ordinary
              plasma impact PLSE with the bottom six frames of the new
              graphics/plasma-death.1.jpeg (top row rejected), switched
              FastPlasmaBall's death to additive, and left the heavy PLSO and
              shield effects untouched; then added the PLSD A-G alternate from
              plasma-death.2 frames 6-12 and made FastPlasmaBall's death state
              alternate PLSE -> PLSD on each ordinary bolt death via a counter on
              PlasmaPlayer; then shrank both ordinary impact sets by 40% (PLSE is
              now 48x48, PLSD 48x81); then replaced the explosive bolt's scaled
              PLSO death with full-size orange recolours PLSP/PLSQ and a separate
              heavy-impact counter, while leaving PLSO to the blocked-melee bloom;
              then added a 1.10x -> 1.25x scale bloom with alpha fade to both
              heavy impact branches; then replaced the six-frame travel bolt
              loops with three frames in the owner's order (PD1 frame 7, PD2
              frame 6, PD2 frame 7) for PLSS/PLSH/PLSR and removed the
              obsolete D-F frames; then enlarged the travel frames from 13x13
              to 32x32 with the burst centred at grAb (16,16); then rotated the
              parry-cue PLSR travel set to a true red (153 degrees) instead of
              the magenta-leaning hue; then made in-flight bolts normal-blended
              at alpha 1.0 and trimmed their halo at alpha threshold 48; then
              switched the travel sets to the owner's new plasma-bolts.png 3x3
              sheet (rows blue/orange/red, columns A-C); then split each color
              row dark/bright by Otsu luminance and made dark pixels 40% alpha;
              then shrank the travel sprites from 32x32 to 27x27; then tried a
              red-lightning ramp on the red row, but restored the original
              plasma-bolts.png red colors when the ramp looked worse; then
              removed the normal-blend/alpha-1.0 override so the pistol bolts
              inherit the engine PlasmaBall additive glow at alpha 0.75 again;
              then found that the engine GLDEFS lights are class-keyed and do
              not follow the plasma subclasses, so attached A_AttachLight point
              lights to every bolt at spawn (blue/orange/red, radius 84,
              attenuated) and remove them at the end of each death animation;
              then restored the normal-blend/alpha-1.0 in-flight override while
              keeping those dynamic lights; then attached warm orange-gold
              dynamic point lights (radius 112) to the shield blast and shield
              rush blooms, removed after their 20-tic animations; then moved
              all bolt/shield lights into a root GLDEFS lump (correct load name),
              gave the shield lights a 24-unit height offset for their
              +NOINTERACTION floor position, and raised them to radius 144;
              then added RushGlow, a radius-96 GLDEFS light that follows the
              player only during rush and is destroyed by RushExplode as the
              larger explosion bloom light takes over; then made a full-charge
              rush key press arm/refresh that aura through the 40-tic request
              buffer, with RushBegin extending it and the helper clearing its
              owner reference when it self-expires; then fixed the shield-held
              gun freeze by mirroring the idle/charged/Y-Z weapon-frame loops
              into ShieldHoldLoop with shield-specific labels; then recolored
              the charged idle PISG O/P-W and Y/Z base mixes to a warmer gold
              sampled from the shield blast/rush palette (heavy-shot X/PIHF
              flashes remain the previous orange)

---

## Rules

1. **One holder.** Any chat may take the baton while `Holder` is empty. Once it is
   taken, only that chat works.
2. **Give it back.** On closing, empty `Holder` and set `In flight` to the single
   word `nothing` — unless the work is still open, in which case both keep naming
   the chat and the work that own them. Never leave the baton with a chat you
   have left.
3. **`In flight` is one line.** Either the work, or the single word `nothing`.
   Notes, measurements and reasons belong in the commit message or in
   `feature-status.md`. A multi-line value is what broke this file once already.
4. **`Next action` is one imperative line.** The next session starts there, not
   from memory of a previous chat.
5. **Checked, not trusted.** `tools\status.ps1 -Chat <name>` fails when this file
   contradicts itself, or when a chat works while another holds the baton.
6. **Edit the five fields; do not find-and-replace this file.** A global replace
   of `none` once rewrote rule 2 and told the next session to *take* the baton
   when it should have released it. The gate now tolerates prose after the word
   `nothing`, but it cannot notice that a rule has been rewritten.

## Why this file exists

Two sessions cannot remember each other, and neither can a person bouncing
between them. The repository is the only memory. On 2026-12-10 the palette chunk
shipped in the art chat while the planning chat was still about to recommend it,
and only reading `git log` caught it.

That was without a baton. With one, a second failure showed up instead: art work
ran for a day with this file claiming `Holder: none`, so the gate saw an idle
project and passed. The file protects the process only if a session takes the
baton before it starts work — the gate can enforce the rule, not the habit.
