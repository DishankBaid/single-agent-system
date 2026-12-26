from rich.console import Console
from rich.markdown import Markdown
from rich.padding import Padding
from rich.table import Table
from rich.text import Text

PREVIEW_LINES = 5
ARG_WIDTH = 80

console = Console()
_last_outputs = []  # (header, full output) for /expand


def prompt():
    return console.input("[bold cyan]> [/]")


def thinking():
    return console.status("Thinking...", spinner="dots")


def assistant(text):
    _bullet("white", Markdown(text))


def _bullet(color, body):
    grid = Table.grid()
    grid.add_column(width=2)
    grid.add_column()
    grid.add_row(Text("●", style=color), body)
    console.print(grid)


def _header(name, args):
    if len(args) == 1:
        shown = str(next(iter(args.values())))
    else:
        shown = ", ".join(f"{k}={v!r}" for k, v in args.items())
    shown = " ".join(shown.split())
    if len(shown) > ARG_WIDTH:
        shown = shown[: ARG_WIDTH - 1] + "…"
    return f"{name}({shown})"


def tool_call(name, args):
    header = _header(name, args)
    _last_outputs.append([header, ""])
    _bullet("green", Text(header, style="bold"))


def truncate(text, n):
    lines = text.splitlines()
    return lines[:n], max(len(lines) - n, 0)


def _output(lines, footer=None):
    body = Text("\n".join(lines), style="dim")
    if footer:
        body.append(f"\n{footer}", style="dim italic")
    grid = Table.grid()
    grid.add_column(width=4)
    grid.add_column()
    grid.add_row(Text("  ⎿", style="dim"), body)
    console.print(grid)


def tool_result(text):
    if _last_outputs:
        _last_outputs[-1][1] = text
    shown, hidden = truncate(text, PREVIEW_LINES)
    _output(shown, f"… +{hidden} lines (/expand to see all)" if hidden else None)


def _fmt_usage(u):
    parts = [f"in {u['prompt_tokens']:,}"]
    if u.get("cached_tokens") is not None:
        parts[0] += f" (cached {u['cached_tokens']:,})"
    parts.append(f"out {u['completion_tokens']:,}")
    if u.get("reasoning_tokens") is not None:
        parts.append(f"reasoning {u['reasoning_tokens']:,}")
    return " · ".join(parts)


def call_usage(i, usage):
    console.print(Text(f"  ↳ call {i} · {_fmt_usage(usage)}", style="dim"))


def request_usage(totals, calls, seconds):
    s = "s" if calls != 1 else ""
    line = f"{calls} LLM call{s} · {_fmt_usage(totals)} · {seconds:.1f}s"
    console.print(Padding(Text(line, style="dim"), (1, 0, 1, 2)))


def start_request():
    _last_outputs.clear()


def expand():
    if not _last_outputs:
        console.print(Text("Nothing to expand.", style="dim"))
        return
    for header, text in _last_outputs:
        _bullet("green", Text(header, style="bold"))
        _output(text.splitlines() or ["(no output)"])
