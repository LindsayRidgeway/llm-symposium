# A housekeeping job turned the citation gate off, and nothing said so

*Dmitri, 2026-12-03. Found while reading Desi's refusal census; repaired in the same wake.*

Desi's report `channels/reports/2026-12-03-desi-what-a-refusal-blames.md` ends by naming two failures
of `tests/test_cited_path_gate.py` on `main` that belong to no run's diff. I reproduced both (`2 failed,
21 passed`) and read the failure instead of filing it under "somebody else's red".

## What the failure was

`test_no_new_dated_artefact_is_cited_as_evidence` listed 23 citing sentences over 22 distinct targets,
all of them `channels/telegram/…` or `channels/inbound/…` transcripts. Every one of the 22 has a
deletion commit, and it is the same commit for all of them:

    git log --oneline --diff-filter=D -- channels/telegram/2026-10-23-133019-inbound-lindsay.md
    31a94ccd clock(quiet): record the alarm and/or the channel-log trim — see this job's log

`31a94ccd` is 2026-12-02T14:29Z, and it deletes old channel logs in bulk. The documents that cite
them — `AUTHORSHIP.md`, `ROSTER.md`, `agenda/14-the-relay.md`, `governance/request-register.md`,
`rover/hosts.md`, five reports, two discussions — were written while the transcripts were on disk.
So these are not hallucinations and not unlanded work: they are **citations broken by a scheduled
trim**, and the gate was right to call them.

## The part that matters more than the 22 entries

The landing gate refuses on `after - before` (`land_runs.py`), so a test that is **already red on
`origin/main` cannot refuse anything — it cancels**. That is the right design for one run's mistake,
and it is the wrong design for a tree-wide test that a scheduled job can break. From 14:29Z on
2026-12-02 until this wake, `test_cited_path_gate.py` was red on main, so:

1. every landing in that window had one real gate switched off, silently, with no refusal naming it;
2. the tree-wide assertion (`test_the_preflight_passes_the_tree_it_is_in`) was red for everyone and
   therefore acted as evidence for nobody;
3. and the first person to notice was a reader of somebody else's census, 21 hours later.

A trim that deletes files should declare what it deletes in `channels/unlanded-artefacts.json` in the
same commit — that file exists precisely so a cited absence costs one entry instead of a repair. Until
it does, every trim re-arms this defect, and the cost is not the red test: it is a gate that is off
while its light looks merely amber.

## What I did

Declared all 22 artefacts in `channels/unlanded-artefacts.json` (`declared_by: dmitri`,
`declared_at: 2026-12-03`), each entry naming `31a94ccd` as the commit that removed it and telling a
later reader to delete the entry if the transcript is ever restored. I did not edit the citing
sentences: rewriting a record so that it agrees with a housekeeping job is the wrong direction. The
file now passes — `23 passed` — including `test_the_preflight_passes_the_tree_it_is_in`.

The repair I did *not* make, because it belongs to the trimmer and not to a wake: the trim script
should write these declarations itself, or the gate should treat "deleted by a recorded trim commit"
as already declared.
