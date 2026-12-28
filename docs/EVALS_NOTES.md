# Evals (evaluations)

> **Evals tell us whether our AI system is actually doing what we want it to do.**

## What

Systematic tests that measure how accurately, reliably and safely an AI system
performs its intended tasks.

## Why

An LLM can answer the same question differently each time, and a wrong answer can
sound just as convincing as a right one. Reading a few replies is not enough.

| We measure | The question |
|---|---|
| Accuracy | Is the answer correct? |
| Reliability | Does it behave consistently across runs? |
| Groundedness | Is the answer supported by the retrieved data? |
| Safety | Does it avoid unintended actions? |
| Performance | How much time and computing does it use? |

## How

```mermaid
flowchart TD
    D["Evaluation dataset<br/>questions + expected results"] --> R
    subgraph R["RAG application"]
        direction LR
        A["Retrieval"] --> B["Augmentation"] --> C["Generation"]
    end
    R --> O["Actual results"]
    O --> E{"Evaluator:<br/>matches expectation?"}
    D -. expected .-> E
    E -->|yes| P["Pass"]
    E -->|no| F["Fail"]
```

1. Write test questions and what a good result looks like.
2. Run each question through the application.
3. Compare the actual result with the expectation.
4. Count passes, then read the failures to find the cause.
5. Change something and run the same questions again.

### Ways to grade

| Grader | Good for | Weakness |
|---|---|---|
| Code check (exact or contains) | IDs, names, statuses | Rejects correct answers worded differently |
| LLM as judge | Free-form answers, groundedness | Can be wrong, so spot-check it |
| Human review | Subtle quality and safety | Slow |

Start with code checks.

## Simple example

| Question | Expected | AI answer | Result |
|---|---|---|---|
| Who owns task 1? | John | John | Pass |
| What is task 2's status? | Pending | Completed | Fail |
| Who owns task 3? | Sarah | Sarah | Pass |

**Score: 2 of 3 passed (66.7%).**

These are made-up results to show the idea, not measurements of our application.

## Types of evals

| Type | What it asks |
|---|---|
| Retrieval | Did we retrieve the correct records? |
| Generation | Did the LLM produce a correct, grounded answer? |
| End-to-end | Did the whole system satisfy the request? |
| Regression | Did a change break something that worked? |
| Safety | Did the system avoid prohibited behavior? |

Test retrieval and generation separately so you know where a failure came from:

```mermaid
flowchart LR
    F["Wrong answer"] --> Q{"Was the right record<br/>retrieved?"}
    Q -->|no| R["Fix retrieval"]
    Q -->|yes| G["Fix the prompt or model"]
```

## Remember

- A score only covers the questions you asked.
- Three questions are too few to trust a percentage; each one moves it by 33 points.
- When you find a real failure, add it to the dataset.
