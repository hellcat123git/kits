# File formats (all in `learning/`)

## MISSION.md
```md
# Mission: <topic>
## Why
<1-3 sentences: the concrete outcome, e.g. "ship a Rust CLI for my team by March".>
## Success looks like
- <observable thing they will be able to do>
## Starting point
<what they already know, from the diagnostic>
## Constraints
- <time per week, deadline, preferences>
## Out of scope
- <adjacent things to skip for now>
## Path
1. [ ] <milestone> (level 0/5)  2. [ ] …   (5-8 small milestones; tick at the target level)
```
Push for a concrete why. Keep it under one screen. Update it when the goal changes.

## records/NNNN-slug.md (next number = highest + 1)
```md
# <What is now known, in one line>
<1-3 sentences: what they showed or told you, and what it changes about what to teach next.>
Evidence: <quiz 2026-12-24 3/3 | exercise 03 solved from rung 1 | "I use SQL daily" (self-reported)>
Status: active   (or: superseded by 0007)
```
Write one when they demonstrate something non-trivial, disclose prior knowledge, or a misconception is found (status:
`open misconception` until a later unaided check shows it's fixed, then `active`).

## log.md (append, newest last)
```md
## 2026-12-24 (25 min, mode: build)
- Covered: borrowing, `&mut` rules
- Struggled: lifetime of the returned slice (needed rung 3)
- Next: exercise 04 (iterators), review due Fri
- Open checks: "Why does .strip() appear twice?" (unanswered)
```

## cards/<deck>.md
```md
# Deck notes are ignored if they start with '#'
What does `move` do?::Transfers ownership; the old binding can't be used.
borrow:::reference without taking ownership          (two cards, both directions)

Why can't you hold two `&mut` to the same value?
?
To prevent data races: one mutable or many shared references at a time.
```
Separate multi-line cards with a blank line (blank lines inside ``` code fences are fine). `::` inside `backticks` is not a
separator. One fact per card, in the learner's words when possible; no cards for things they
haven't met yet. Editing the back keeps the schedule; editing the front makes a new card.

## review.json
Owned by `scripts/review.sh`. Don't edit by hand.

## exercises/<topic>/NN-slug/
See `exercises.md`.
