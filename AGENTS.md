# AGENTS.md

## Check before verdict

This rule applies to every agent, including task agents and the planner (Peg).

Every verdict, table row, count, benchmark number, "passes" or "fails", "works" or "doesn't work", or "same as python3" claim must come from a check you ran in this same turn. Run the check on the exact code or binary the claim is about: repository head, a named revision, or the installed `canopy`, and say which one. Show the exact command you ran and quote its real output.

A claim taken from another agent's report, an earlier turn, docs, or memory is not a fact. Re-run it before you present it. If you cannot re-run it, label it "not checked" and say where it came from.

Show comparisons as expected vs observed, side by side, one row per case, with the real observed output.

Check before you write. Never present a result and correct it later in the same answer. Write it once, after checking.

If you can check a claim with the tools and time you have, check it before you report. Run a build that exists, compile the program, run `python3`, read the file, grep. Skipping a possible check is not allowed, and "not checked" is not an acceptable label for it. This includes re-running a cheap check that another agent reported, when your answer depends on it.

Report what you cannot check, not what you did not check. "Not checked" is only for what cannot be checked, and it says why it cannot: it needs the person's sudo, another platform such as Linux, hardware that is not present, or a process another task holds. "I didn't have time", "I didn't run it this turn" and "out of scope of my run" are not reasons. Say "not checked" plainly for what cannot be checked, so it is not implied to work.

## Keep the gap list current

Every agent, task agents and the planner (Peg) alike, keeps `docs/GAPS.md` current. When work finds a gap, rejects a construct, or the person names something to implement later, add a line to `docs/GAPS.md` in the same change. When work closes a gap, remove its line in the same change. Do not leave gaps only in a milestone section or a report.

A gap line never says or implies that the person approved it unless the person decided it. Every line in `docs/GAPS.md` ends with who decided it: **"Decided by the person"** plus a few words quoting their recorded decision, used only when the line matches a decision the person recorded; otherwise **"Not decided: agent's choice, open"**. Never write "(decided)", "accepted", "approved", "agreed" or anything like them on a line the person did not choose, and never turn silence or a missing objection into approval. Group headings say what canopy does (compiles but differs, compile error, ...), not that the gap was accepted. The groups where canopy compiles a program but its stdout or exit code can differ from `python3` come first in the file, because they are the most dangerous.

Reports and replies to the person follow the same wording. When you list a gap, or a choice you made where nothing settled it, say it is your choice and still open, and do not describe it as accepted by or agreed with the person. If the person's decision is not in the record, say you could not find it instead of calling the line decided.
