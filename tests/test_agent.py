from single_agent_system.agent import run_tool


def test_run_tool_returns_errors_as_text():
    assert "Error" in run_tool("read_file", {"file_path": "/no/such/file"})
    assert "Error" in run_tool("nope", {})
    assert "Error" in run_tool("read_file", {"wrong_arg": 1})
