# Jane Street's socratic-tutor skill

Checked 2027-01-01. Repo read at commit `45a7e47`.

## What it is
[janestreet/agent_skills](https://github.com/janestreet/agent_skills): MIT, about 23.6k stars (GitHub search API), one skill,
`socratic-tutor/SKILL.md` (about 5 KB of Markdown, no scripts). Created 2026-11-03. The README says it is exported from their
internal repo; they take issues but no changes to skill text.

How it teaches: confirm the user wants a lesson (not a quick answer) → split the topic into 4-10 subskills → 3-5 diagnostic
questions before any teaching → ASCII skill map, levels 0-5 → one question per message; a narrower question on a wrong answer;
direct explanation only after 2-3 failures, then re-test → a level rises only after 2+ checks, one unprompted → surprise
re-tests → final assessment. Commands: show progress, harder/easier, just tell me, save state, resume from.

## Reception
Hacker News [thread](https://news.ycombinator.com/item?id=50438261) (728 points, 172 comments; read partly verbatim, partly
as a summary, so counts are rough):
- Praise: stops the model handing over answers; finds holes in what you think you know; one file ports across tools.
- Complaints: not new (many similar prompts exist); quality drifts in long sessions; no state across sessions; content can be
  wrong and a learner can't tell; some want it to start only when asked for.
- All impressions; none of the comments summarised was a controlled test. We found no study of this skill.
- Third-party blog tests (agentcraft.dev, note.com, news.sulat.com) were **not read**: unreachable from this session.

## Against our `tutor` skill
| | socratic-tutor | tutor (learning kit) |
|---|---|---|
| Diagnostic | 3-5 questions, no teaching first | 2-3 |
| Mastery rule | levels 0-5, 2+ checks, final assessment | "unaided later", no levels |
| Visible progress | ASCII skill map | none |
| State | paste a text block | files, FSRS review queue |
| Fact checking | none | reference solutions, `fact-checker` |
| Practice | optional | exercises with tests |

## Decision
Keep `tutor`; do not install theirs beside it (the triggers overlap: "teach me", "quiz me"). Adopted, reworded: the longer
diagnostic, the 0-5 mastery rule, the progress map, probing correct answers, the final assessment. Not yet measured: whether
these change learning outcomes.

To try the original unchanged: copy `socratic-tutor/` into a project's `.claude/skills/` without the learning kit.
