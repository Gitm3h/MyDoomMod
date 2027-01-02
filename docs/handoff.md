# Handoff

What is **in the air**, and who has it. One question, this file.

`feature-status.md` says what works. `asset-plan.md` says what is finished.
This says what is half done, and where the next session starts. Written at the
close of a session, read at the opener of every session, by all three chats.

Holder: implementation
In flight: player normal/heavy bolt spawns raised 10 map units and shifted 1 left; owner playtest pending
Art direction: **locked** to the current owner-supplied orange/white additive plasma shield look; read docs/art-direction.md before any new effect work.
Next action: Owner playtest the adjusted bolt spawns: both normal and heavy player bolts add 10 map units to `spawnheight` and shift 1 map unit left, with the gun-bob terms kept on top. Commit and push after acceptance. The older rush and heavy-release playtest items remain in feature-status.md.
Blocked on: nothing
Most recent: 2027-01-02, implementation chat, adjusted both normal and heavy player bolt spawns: +10 map units in `spawnheight` and 1 map unit left through the lateral base, keeping the gun-bob terms; enemy bolts are untouched. Harness logged `lateral=-1.000` and `height=10.000` with `bobx`/`boby` zero for both, and `test.ps1` passes. Owner playtest pending. On 2027-01-01 the rush flick/lunge/recoil and heavy-release changes were committed and pushed as `fe1bd2e`. Earlier on 2026-12-29 afternoon, implementation chat, halved the heavy shot's release transition `PISG B` from 8 to 4 tics in both the tap-fire and held-heavy paths, dropping its released-to-ready delay from 46 to 42 tics while the shield-blast rearm stays at 46 and the held heavy interval stays at 36. Harness verified shot t=35, C until t=66, B t=67–70 (4 tics), A t=71–76 (6 tics), ready t=77; the held-heavy path showed the same B4/A6. Owner retest pending. Earlier that morning, added the double-rate lunge bob (camera 36°/tic, gun 11.25°/tic; gun and orb locked) and the violent detonation recoil (9° upward pitch, 7° roll, 8 px right/38 px down weapon kick, 12-intensity/12-tic quake settling over eight tics). Owner retest pending. Earlier the same day, the flick pass replaced the shield-rush lower/rise with a one-shot PISR A/B button flick (4+4 tics) and the PISH L high-ready pose. After owner playtest, scaled PISR A/B 1.13x to match PISH L's gun (147x136, grAb +5,-78) and added a one-time PISR A/B replay, orb hidden, when the 40-tic window expires while V is held; the replay returns to idle and does not loop. The orb appears only after the initial flick at its existing final offset (140,81). The flick itself no longer touches A_WeaponOffset; the later lunge bob/recoil now uses it. Old PISH A-K and PISG O are unreferenced. Harness verified the timing, tap/right-click gating, orb timing, 40-tic replay/expiry, and the stop at idle; owner retest pending. Earlier on 2026-12-28 afternoon, implementation chat, integrated the owner's new ready pose and two thumb-flick frames. `graphics/5.png` now holds the thumb-pressed ready pose and the two new frames are `graphics/ready.2.png`/`ready.3.png` (Desktop `6.png`/`7.png`). `process_gun_raw.py` writes `gun-02.png` and `gun-ready-02/03.png`; `install_gun_frames.py` regenerates `PISG B`/`PICB A`/`PICB B` from 5 and installs charged `PICB C/D` and uncharged `PIRF C/D` from the new frames. The full-charge shield-hold intro is 4-tic `PICB A`, 4-tic `PICB C`, 4-tic `PICB D`, then the 2-tic A/B pulse. Releasing or breaking a charged hold without the blast plays `PICB C` 4 → `PICB D` 4 and returns to charged idle immediately (zero initial ready hold, charge stays full); `shieldChargedPoseActive` tracks that exit. The blast recovery plays the uncharged ready/flick sequence once: `PISG B` 8 / `PIRF C` 4 / `PIRF D` 4 / `PISG B` 16 across the 32-tic slow rise, then `PISG A` 10; the 46-tic total is unchanged. In-engine logs verified frame order, the retained charge, and the one-shot/no-loop recovery. Owner approved.
Later on 2026-12-28: preserved the blue forearm wire in the charged and heavy frames (`tools/make_forearm_wire_masks.py`), archived obsolete art to the Desktop `Brainstorming/Repo Archive`, and recorded the working agreement plus 24-commit collaboration check-ins in `process.md` (tag `collab-checkin-001`; counter 0/24 at close).
Before that: 2026-12-28 early morning, implementation chat, replaced the shield-rush opening with a weapon-switch-style lower on the weapon layer: `PISG O` + `A_WeaponOffset` drops 105 px at 15 px/tic. The first 8 displayed tics are forced on any press; releasing V during them commits to a 2.5x idle recovery, and repeated presses during lower/recovery are ignored. Holding V now plays the first 12 frames of the owner's remade 16-frame whole-arm extension at 2 tics each (PISH A-L; frame 12 is the endpoint, frames 13-16 are not used) while the 105 px drop ramps to zero over 24 tics; high-ready lands at 32 tics from the initial press. The rise art is now 80% of the original 150px target (PISH high-ready 120px; 20% total smaller). The remade frames have no white markers, so the orb path is derived from the previously tuned top-right relation (orb top-left two left/three below the gun art's upper-right corner): 65,175 / 76,164 / 77,151 / 77,139 / 81,130 / 106,120 / 115,113 / 123,106 / 128,102 / 136,92 / 140,85 / 140,81. `PSPF_ADDWEAPON` supplies the engine's 32 px weapon baseline and the drop automatically. Release/expiry during rise/hold aborts through a quick high-ready drop then idle recovery; right-click commits only during rise/hold. Headless tests and real engine captures verified actual weapon-layer Y 32→137→32, tap/recovery lockout, ascent frame timing, orb visibility, 40-tic expiry and mid-rise commit. The previous marker-tuned orb relation is now derived onto the remade frames; a headless timing pass confirmed 2 tics per frame and high-ready at t=32 with the drop at zero. Later: shield hold now switches from its idle/charged mirror states to `PISG B` after a half-second (18-tic) hold-pose detection, tracked by `shieldHoldStartTic`, and returns to the normal idle loop on release; the shield's own 40-tic tap/absorb window is unchanged. The full-charge hold pose now uses the new warm-gold `PICB A` variant; uncharged holds keep blue `PISG B`. The accepted shield-blast pass then added: charged shield-hold pulse between `PICB A` and pose-native glowing `PICB B` every 2 tics; blast recoil at +48 px; 32 regular `PISG B` recovery frames rising 48→0; final 10 `PISG A` idle tics; total rearm delay 46 tics matching the heavy shot's released-to-ready time. Weapon-layer Y logging verified 32→80→…→32, and real captures verified the pulse. The later ready-pose flick pass above supplies that recovery transition; the older request is closed.
Earlier session: 2026-12-25/27, implementation chat, extended the idle loop to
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
