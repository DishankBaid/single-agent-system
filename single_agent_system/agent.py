import json
import time

from single_agent_system import ui
from single_agent_system.llm import SYSTEM_PROMPT, call_llm
from single_agent_system.tools import TOOLS

USAGE_KEYS = ("prompt_tokens", "completion_tokens", "reasoning_tokens", "cached_tokens")


def run_tool(name, args):
    try:
        return TOOLS[name](**args)
    except KeyError:
        return f"Error: unknown tool {name!r}"
    except Exception as e:  # noqa: BLE001
        return f"Error: {type(e).__name__}: {e}"


def run_request(messages):
    ui.start_request()
    totals = dict.fromkeys(USAGE_KEYS)
    start = time.perf_counter()
    calls = 0

    while True:
        with ui.thinking():
            message, usage = call_llm(messages)
        calls += 1
        for k in USAGE_KEYS:
            if usage.get(k) is not None:
                totals[k] = (totals[k] or 0) + usage[k]
        ui.call_usage(calls, usage)

        messages.append(message.model_dump(exclude_none=True))
        if message.content:
            ui.assistant(message.content)

        if not message.tool_calls:
            break

        for tool_call in message.tool_calls:
            args = json.loads(tool_call.function.arguments)
            ui.tool_call(tool_call.function.name, args)
            result = run_tool(tool_call.function.name, args)
            ui.tool_result(result)
            messages.append(
                {"role": "tool", "tool_call_id": tool_call.id, "content": result}
            )

    ui.request_usage(totals, calls, time.perf_counter() - start)


def main():
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    while True:
        try:
            user_input = ui.prompt().strip()
        except (EOFError, KeyboardInterrupt):
            ui.console.print()
            return
        if not user_input:
            continue
        if user_input == "/exit":
            return
        if user_input == "/expand":
            ui.expand()
            continue
        messages.append({"role": "user", "content": user_input})
        run_request(messages)


if __name__ == "__main__":
    main()
