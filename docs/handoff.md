# Handoff

What is **in the air**, and who has it. One question, this file.

`feature-status.md` says what works. `asset-plan.md` says what is finished.
This says what is half done, and where the next session starts. Written at the
close of a session, read at the opener of every session, by all three chats.

Holder: implementation
In flight: nothing - fixed the real cause of the shield's dead per-tic work (Loop returns
           to the most recent label, so ShieldTick and ShieldCue ran once per raise) (30 parries launched, 0 cancelled, 3 absorbs all outside a tap window). Window length made no difference on replay (24 vs 40 tics identical), so 24 was kept.
Next action: play test the shield: cue while raised, absorb and parry while held, explosive bolts bursting
Blocked on: nothing
Last session: 2026-12-10, implementation chat, cleared the known-issue gate
             (demoted two recorded decisions out of Known issues)

---

## Rules

1. **One holder.** Any chat may take the baton while `Holder:` is `none`. Once it
   is taken, only that chat works.
2. **Give it back.** On closing, set `Holder: implementation` and `In flight: nothing - fixed the real cause of the shield's dead per-tic work (Loop returns
           to the most recent label, so ShieldTick and ShieldCue ran once per raise) (30 parries launched, 0 cancelled, 3 absorbs all outside a tap window). Window length made no difference on replay (24 vs 40 tics identical), so 24 was kept.`, or
   leave the baton with the work that is still open. Never leave it with a chat
   you have left.
3. **`Next action` is one imperative line.** The next session starts there, not
   from memory of a previous chat.
4. **Checked, not trusted.** `tools\status.ps1 -Chat <name>` fails when this file
   contradicts itself, or when a chat works while another holds it.

## Why this file exists

Two sessions cannot remember each other, and neither can a person bouncing
between them. The repository is the only memory. On 2026-12-10 the palette chunk
shipped in the art chat while the planning chat was still about to recommend it,
and only reading `git log` caught it. That is the failure this file prevents: not
by discipline, but by making the state impossible to forget to read.
