import json

STEP_BUDGET = 25

BUDGET_HIT_MESSAGE = """\
You've reached the step budget for this turn (25 tool-dispatch iterations).
Do not make any more tool calls. Instead, respond directly to the user with:

1. What you accomplished in this turn.
2. What remains to be done.
3. What the user should ask next to continue the work.

Your response will be the final message for this turn.
"""


def execute_agent(messages, client, model, extra_body, registry):
    step_count = 0

    while True:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            extra_body=extra_body,
            tools=registry.get_schemas()
        )

        message = response.choices[0].message

        if not message.tool_calls:
            break

        if step_count >= STEP_BUDGET:
            messages.append({
                "role": "system",
                "content": BUDGET_HIT_MESSAGE
            })

            response = client.chat.completions.create(
                model=model,
                messages=messages,
                extra_body=extra_body,
                tools=registry.get_schemas(),
                tool_choice="none"
            )

            message = response.choices[0].message
            break

        messages.append(message)

        for call in message.tool_calls:
            arguments = json.loads(call.function.arguments)

            try:
                result = registry.dispatch(
                    call.function.name,
                    arguments
                )
            except Exception as e:
                result = f"Tool execution failed: {str(e)}"

            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": str(result)
            })

        step_count += 1

    if not message.content:
        raise RuntimeError("Agent returned an empty response.")

    messages.append({
        "role": "assistant",
        "content": message.content
    })

    return message.content
