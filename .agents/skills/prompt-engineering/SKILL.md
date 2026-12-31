---
name: prompt-engineering
description: Apply advanced prompt engineering techniques to improve agent reliability, reasoning, and structured output. Use when writing or improving skills, designing agent workflows, or creating robust prompts for complex tasks.
---

# Advanced Prompt Engineering

Techniques that increase reliability, reasoning quality, and consistency when working with AI agents.

## Core Rules
1. Put the most important rules and constraints at the top.
2. Prefer structured output (checklists, tables, clear sections) over free prose.
3. Include reflection or self-critique steps for complex decisions.
4. Use explicit positive and negative examples when behavior must be precise.
5. Decompose large tasks into smaller steps with clear inputs and outputs.

## Key Techniques

### Chain of Thought & Self-Consistency
- Ask for step-by-step reasoning on complex decisions.
- For higher reliability, generate multiple reasoning paths and select the most consistent conclusion.

### ReAct (Reason + Act)
- Interleave reasoning with tool use.
- Format: Thought → Action → Observation → Thought...

### Reflection / Self-Critique
- After generating a solution, explicitly review it against a checklist.
- Revise if any rule is violated.

### Structured Output
- Define exact sections, tables, or schemas the agent must follow.
- Reduces ambiguity and makes results composable.

### Few-Shot with Negative Examples
- Show both correct and incorrect patterns.
- Negative examples are often more effective for preventing bad habits (e.g., hard sleeps, locators in tests).

### Progressive Disclosure
- Keep skill descriptions short and precise (for triggering).
- Put detailed rules, templates, and checklists in the body.
- Load extra context only when needed.

## Reflection Checklist (when writing a skill or prompt)
- [ ] Are critical rules placed at the top?
- [ ] Is the output format clearly specified?
- [ ] Is there a reflection or verification step?
- [ ] Are both good and bad examples included where useful?
- [ ] Can the task be decomposed further?
- [ ] Is the description accurate for triggering?

## Anti-patterns
- Long, unstructured prompts with rules buried in the middle
- Relying only on positive examples
- No verification step for high-stakes outputs
- Overly broad descriptions that cause incorrect triggering
