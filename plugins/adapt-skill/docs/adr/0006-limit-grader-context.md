# Limit grader context by criterion

One realistic task can support several independent verdicts without repeating the prompt and fixture. Use executable checks where they suffice. For judgment, freeze the evidence selection rule with the grader and apply it in the callback, where the task determines what matters.

A fixed cutoff could hide contradictory evidence. Keep the full attempt record and cite the observations behind each verdict. Sharing a task adds no distinct scenarios toward [pruning thresholds](../../skills/prune-skill/SKILL.md#decide-each-behavior).
