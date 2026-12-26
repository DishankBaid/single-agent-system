from rich.console import Console

from single_agent_system import ui


def test_truncate():
    assert ui.truncate("a\nb", 5) == (["a", "b"], 0)
    text = "\n".join(str(i) for i in range(12))
    shown, hidden = ui.truncate(text, 5)
    assert shown == ["0", "1", "2", "3", "4"] and hidden == 7
    assert ui.truncate("a\nb\n", 5) == (["a", "b"], 0)


def test_tool_result_preview_and_expand():
    ui.console = Console(record=True, width=120)
    ui.start_request()
    text = "\n".join(f"line{i} [red]x[/red]" for i in range(12))
    ui.tool_call("bash", {"command": "seq 12"})
    ui.tool_result(text)
    preview = ui.console.export_text()
    assert "line4" in preview and "line5" not in preview
    assert "+7 lines" in preview
    assert "[red]x[/red]" in preview  # not parsed as markup

    ui.expand()
    full = ui.console.export_text()
    assert "bash(seq 12)" in full and "line11 [red]x[/red]" in full
