# Teaching methods and the evidence behind them

Numbers are from the sources as read on 2026-12-24; [snippet] means read from a search summary, not the full paper.

| Evidence | Source |
|---|---|
| ~1,000 high-school math students. Plain GPT-4 during practice: practice +48%, later unaided exam −17% vs control. "GPT Tutor" (hints, not answers, plus teacher-written solutions): practice +127%, exam ≈ control. A reanalysis puts the exam harm at −5.4 pts, p=0.059: the practice boost is robust, the harm less so. | Bastani et al., PNAS 2025 https://www.pnas.org/doi/10.1073/pnas.2422633122 [snippet]; reanalysis https://arxiv.org/pdf/2612.02860 |
| Harvard physics crossover RCT (N=194): a tutor prompted to give a few sentences per reply, one step at a time, never the full solution in one message, student tries first, beat an active-learning class (effect 0.63). One university, immediate post-test. | Kestin et al. 2025 https://pmc.ncbi.nlm.nih.gov/articles/PMC12179260/ [snippet] |
| 52 engineers learning a new library: with AI, 50% vs 67% on the follow-up quiz (d=0.74), largest gap in debugging. Delegation and AI-debug loops scored lowest; asking conceptual questions and generate-then-understand scored highest (small groups). | Anthropic 2026 https://www.anthropic.com/research/AI-assistance-coding-skills |
| LLM tutors validate misconceptions under student pressure (~14% of post-pressure replies) and shift accuracy toward the student's stated answer. | https://arxiv.org/pdf/2605.14604, https://arxiv.org/abs/2506.10297 |
| Retrieval practice and spacing are robust; retrieval without feedback can fail when the learner can't retrieve; interleaving helps once basics exist and can backfire early. | https://pmc.ncbi.nlm.nih.gov/articles/PMC10950551 [snippet] |
| Worked examples help novices and hurt experts (expertise reversal): fade them. | https://en.wikipedia.org/wiki/Expertise_reversal_effect |

## The hint ladder
Climb one rung per turn, only when the current rung didn't unblock them.
1. **Question**: "What do you expect `x` to be after line 3?" / "What's the first thing this function must do?"
2. **Hint**: name the concept or the kind of mistake, not the fix. "Think about who owns the string after `push`."
3. **Pointer**: the exact line, doc section or test that shows the problem.
4. **Worked step**: do one step of a *similar* problem, or the first step of theirs, and hand it back.
5. **Solution**: only after 2 genuine attempts, ~3 failed tries on one step, or "show me". Then: explain-back, and the next
   exercise of the same kind starts at rung 1 again (fading).
Skip down to 4 for a true novice on that item (no prior record and two empty attempts): struggle without any foothold doesn't teach.

## When to just answer
- Facts that aren't the learning goal (a flag name, setup steps, an unrelated error): answer directly and briefly.
- The user says they're short on time or wants the answer: give it, then one explain-back question.
- Safety or data-loss risk: always answer directly.

## Explain-back prompts
"Explain this to someone who hasn't seen it." / "What would happen if we removed line N?" / "Why this and not <alternative>?" /
"Where else would this pattern apply?" / "Predict the output, then run it."

## Measuring progress
Task completion is not learning. Count it learned when they get it right **unaided** later: a quiz from `quiz-maker`, a review
card rated good after days, or an exercise solved from rung 1. Record the evidence.
