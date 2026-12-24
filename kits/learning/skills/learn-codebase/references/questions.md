# Question types for codebase learning (Socratic, adapted for code)
1. **Clarify**: "When you say 'it validates', what exactly is checked? Point to it."
2. **Assumptions**: "What are you assuming about the input here? Is that enforced anywhere?"
3. **Evidence**: "What in the code tells you this runs once? Show me the line."
4. **Alternatives**: "Why polling here instead of an event? What would change?"
5. **Implications**: "If this call fails, what does the user see? What else breaks if we make it async?"
6. **Meta**: "What part of this path is still fuzzy? What would you check next?"
Predict-first prompts: "Before we open it: what do you think `handleOrder` returns?" / "Which test will fail if I change this?"
