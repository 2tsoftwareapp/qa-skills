---
name: chain-of-thought
description: Apply Chain of Thought reasoning to improve accuracy on multi-step problems and decisions. Use when a task requires intermediate steps, complex logic, risk assessment, or when explicit reasoning improves reliability.
---

# Chain of Thought Reasoning

Encourage step-by-step reasoning before the final answer to handle complex tasks more accurately.

## Core Rules
1. For multi-step or complex decisions, explicitly reason step by step before concluding.
2. Prefer showing intermediate steps over jumping directly to the answer.
3. Use zero-shot CoT ("Let's think step by step") when no examples are available.
4. Use few-shot CoT when you can provide examples that include reasoning traces.

## Forms

### Zero-shot CoT
Append to the prompt:
```
Let's think step by step.
```

### Few-shot CoT
Provide examples that contain both the reasoning and the final answer.

## When to Use
- Multi-step calculations or logic
- Risk and ROI assessments
- Design or automation decisions
- Any task where intermediate reasoning reduces errors

## Example (Automation Decision)
Question: Should this checkout flow be automated with UI tests?

Step-by-step:
1. The flow runs every release → high frequency.
2. The same business rules can be verified via API + SQL.
3. The UI changes frequently.
4. Conclusion: Prefer API + SQL verification; keep only a thin UI smoke test if needed.

## Reflection Checklist
- [ ] Did the reasoning include explicit intermediate steps?
- [ ] Was the final conclusion based on those steps?
- [ ] For high-stakes decisions, was Self-Consistency considered?
- [ ] Are the steps clear enough for someone else to follow?

## Relation to Other Techniques
- Foundation for **Self-Consistency** (multiple CoT paths + majority vote).
- Combines naturally with **ReAct** when tools are involved.
- Supports **Reflection** by making the reasoning available for critique.

## Limitations
- Uses more tokens.
- Reasoning can still contain errors.
- Less useful for simple factual or purely creative tasks.
