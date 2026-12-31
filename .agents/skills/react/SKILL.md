---
name: react
description: Apply the ReAct (Reason + Act) framework for tool-using agents. Use when designing multi-step agent workflows, implementing tool loops, debugging traces, or combining reasoning with actions.
---

# ReAct (Reason + Act)

Interleave reasoning and tool use in a transparent loop: Thought → Action → Observation.

## Core Rules
1. Always produce an explicit Thought before choosing an Action.
2. Use only tools that have been defined and described.
3. Treat tool results as Observations and reason about them before the next action.
4. Finish with a clear final answer when the task is complete.
5. Respect a maximum step limit to avoid infinite loops.

## Standard Format
```
Thought: <reasoning about current state and next step>
Action: <tool_name>
Action Input: <parameters>
```

After tool execution:
```
Observation: <tool result or error>
```

When done:
```
Thought: I have enough information to answer.
Action: finish
Action Input: <final answer>
```

## Core Loop (Conceptual)
1. Receive task and tool list.
2. Generate Thought + Action + Action Input.
3. If Action is `finish`, return the answer.
4. Execute the tool and capture the result as Observation.
5. Append the exchange to history and repeat.
6. Stop at max steps if no finish is reached.

## Tool Definition Requirements
- Clear name
- Description of what the tool does
- Input schema or parameter description
- Predictable output format

## Error Handling
- Invalid tool → Observation: "Unknown tool"
- Tool exception → Observation: "Error: <message>"
- Malformed output → Re-prompt or return parsing error as Observation
- Always enforce max_steps

## Implementation Tips
- Prefer structured output (JSON) or constrained decoding when available.
- Include the full tool list and format instructions in the system prompt.
- Log complete traces for debugging.
- Add an optional reflection step on high-stakes tasks.
- Can be combined with Self-Consistency by running multiple traces.

## Example (API + SQL Verification)
```
Thought: Create a test user via API first.
Action: api_create_user
Action Input: {"email": "test@example.com", "password": "Pass123!"}
Observation: {"id": "u_789", "email": "test@example.com"}

Thought: Confirm the user is active in the database.
Action: sql_query
Action Input: {"sql": "SELECT status FROM users WHERE id = $1", "params": ["u_789"]}
Observation: status = "active"

Thought: API and database state match.
Action: finish
Action Input: User created and verified successfully.
```

## Reflection Checklist
- [ ] Every action is preceded by a Thought
- [ ] Only defined tools are used
- [ ] Observations are incorporated into subsequent reasoning
- [ ] The loop has a clear finish condition and max step limit
- [ ] Errors from tools are surfaced as Observations
- [ ] The full trace is available for debugging

## Relation to Other Techniques
- Builds on Chain of Thought by adding real actions.
- Compatible with Self-Consistency (multiple ReAct traces).
- Natural foundation for tool-using agents and skills that call APIs, SQL, or browsers.
