---
name: self-consistency
description: Apply Self-Consistency to improve reliability of complex reasoning and decisions. Use when a task has multiple possible reasoning paths, when accuracy matters more than speed, or when designing decision processes inside skills.
---

# Self-Consistency

Improve reliability by sampling multiple reasoning paths and selecting the most consistent answer.

## Core Idea
Generate several independent reasoning traces for the same problem, then choose the conclusion that appears most frequently. Correct reasoning tends to converge; errors are more scattered.

## When to Use
- Multi-step decisions (what to automate, risk assessment, design trade-offs)
- Tasks where a single reasoning path may be unlucky
- Situations where accuracy is more important than latency or cost

## Process
1. Prompt for step-by-step reasoning.
2. Generate multiple (typically 3–5) independent assessments or reasoning paths.
3. Extract the final conclusion from each path.
4. Select the conclusion that appears most often.
5. If results are split, prefer the more conservative or higher-ROI option (e.g., prefer API over UI).

## Example (Automation Decision)
Question: Should this flow be automated with UI or API?

- Path 1: High frequency + stable → API
- Path 2: Can be fully verified via API + SQL → API
- Path 3: UI changes often → Keep manual or API only
- Result: API (consistent across paths)

## Reflection Checklist
- [ ] Were multiple independent paths generated?
- [ ] Was the final choice based on consistency rather than a single path?
- [ ] In case of a tie, was a conservative/high-ROI default applied?
- [ ] Is the cost of multiple paths justified for this decision?

## Limitations
- Higher cost (multiple generations).
- Less useful for purely open-ended creative tasks.
- Works best when there is a relatively clear decision or answer space.
