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

## The three core components

Before looking at how evals work, understand these three terms.

| Component | What it is | In exam terms |
|---|---|---|
| **Evaluation dataset** | A collection of test inputs and expected results | The questions and answer key |
| **System under evaluation** | The AI application we are testing | The student taking the exam |
| **Evaluator (grader)** | Decides whether the actual result meets the expectation | The teacher grading the exam |

The expected correct information is often called **ground truth**.

## How

```mermaid
flowchart TD
    D["<b>Evaluation dataset</b><br/>Questions + expected results"]
    R["<b>RAG application</b><br/>Retrieval → Augmentation → Generation"]
    A["Actual result"]
    E{"<b>Evaluator</b><br/>Meets expectation?"}
    P["PASS"]
    F["FAIL"]

    D --> R --> A --> E
    D -. Expected result .-> E
    E -->|Yes| P
    E -->|No| F

    classDef data stroke:#3b63d6,stroke-width:2px
    classDef app stroke:#8b3fd9,stroke-width:2px
    classDef grader stroke:#c77c2e,stroke-width:2px
    classDef pass stroke:#4a9e55,stroke-width:2px
    classDef fail stroke:#c8403a,stroke-width:2px
    class D data
    class R app
    class E grader
    class P pass
    class F fail
```

The process is simple:

1. Create questions and expected results.
2. Run the questions through the AI application.
3. Collect the actual results.
4. Grade the results.
5. Analyze failures and improve the application.
6. Run the same evaluations again.

This creates a continuous improvement cycle.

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
