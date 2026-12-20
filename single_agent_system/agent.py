import json

from single_agent_system.llm import SYSTEM_PROMPT, call_llm
from single_agent_system.tools import TOOLS

user_input = input("Enter your prompt> ")
messages = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": user_input},
]

while True:
    message, usage = call_llm(messages)

    print("model dump", message.model_dump(exclude_none=True))

    messages.append(message.model_dump(exclude_none=True))

    if message.content:
        print("\n Agent content: ", message.content, "\n")

    tool_calls = message.tool_calls
    if not tool_calls:
        break

    for tool_call in tool_calls:
        args = json.loads(tool_call.function.arguments)
        result = TOOLS[tool_call.function.name](**args)

        print("Tool: ", tool_call.function.name, args)
        print(result, "\n")

        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            }
        )

    print("Usage: ", usage)
