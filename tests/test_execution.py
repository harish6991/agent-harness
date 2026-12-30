import json
from types import SimpleNamespace
from unittest.mock import MagicMock
import pytest
from harness.execution import execute_agent


def make_tool_call(name, arguments, call_id="call_1"):
    return SimpleNamespace(
        id=call_id,
        function=SimpleNamespace(
            name=name,
            arguments=json.dumps(arguments)
        )
    )

def make_response(content=None, tool_calls=None):
    message = SimpleNamespace(
        content=content,
        tool_calls=tool_calls
    )

    return SimpleNamespace(
        choices=[
            SimpleNamespace(message=message)
        ]
    )



@pytest.fixture
def client():
    mock_client = MagicMock()
    return mock_client


@pytest.fixture
def registry():
    mock_registry = MagicMock()
    mock_registry.get_schemas.return_value = []
    return mock_registry


@pytest.fixture
def messages():
    return [{"role": "user", "content": "Test request"}]


def test_agent_returns_final_response(client, registry, messages):

    client.chat.completions.create.return_value = make_response(content="Task completed.")

    result = execute_agent(messages, client, "gpt-4o-mini", {}, registry)


    assert result == "Task completed."

    assert messages[-1]["content"] == "Task completed."

    registry.dispatch.assert_not_called()


def test_agent_executes_single_tool(client, registry, messages):

    tool_call = make_tool_call("read_file", {"path": "README.md"})

    client.chat.completions.create.side_effect = [
        make_response(tool_calls=[tool_call]),
        make_response(content="File read successfully.")
    ]

    registry.dispatch.return_value = "README content"

    result = execute_agent(messages, client, "gpt-4o-mini", {}, registry)

    assert result == "File read successfully."

    registry.dispatch.assert_called_once_with("read_file", {"path": "README.md"})

    assert messages[-2]["content"] == "README content"




def test_agent_executes_multiple_tools(client, registry, messages):
    calls = [
        make_tool_call("read_file", {"path": "README.md"}, "call_1"),
        make_tool_call("list_files", {"path": "."}, "call_2")
    ]

    client.chat.completions.create.side_effect = [
        make_response(tool_calls=calls),
        make_response(content="Both tools executed.")
    ]

    registry.dispatch.side_effect = [
        "README content",
        "file1.py, file2.py"
    ]

    result = execute_agent(
        messages, client, "gpt-4o-mini", {}, registry
    )

    assert result == "Both tools executed."
    assert registry.dispatch.call_count == 2


def test_agent_continues_react_loop(client, registry, messages):
    first_call = make_tool_call(
        "read_file", {"path": "README.md"}, "call_1"
    )

    second_call = make_tool_call(
        "list_files", {"path": "."}, "call_2"
    )

    client.chat.completions.create.side_effect = [
        make_response(tool_calls=[first_call]),
        make_response(tool_calls=[second_call]),
        make_response(content="Finished after two iterations.")
    ]

    registry.dispatch.return_value = "Tool result"

    result = execute_agent(
        messages, client, "gpt-4o-mini", {}, registry
    )

    assert result == "Finished after two iterations."
    assert registry.dispatch.call_count == 2
    assert client.chat.completions.create.call_count == 3



def test_agent_respects_step_budget(client, registry, messages):
    from harness.execution import STEP_BUDGET

    tool_call = make_tool_call(
        "read_file", {"path": "README.md"}
    )

    client.chat.completions.create.side_effect = (
        [make_response(tool_calls=[tool_call])
         for _ in range(STEP_BUDGET + 1)]
        + [make_response(content="Budget reached.")]
    )

    registry.dispatch.return_value = "Tool result"

    result = execute_agent(
        messages, client, "gpt-4o-mini", {}, registry
    )

    assert result == "Budget reached."
    assert registry.dispatch.call_count == STEP_BUDGET
    assert client.chat.completions.create.call_count == STEP_BUDGET + 2


def test_agent_handles_tool_failure(client, registry, messages):
    tool_call = make_tool_call("read_file", {"path": "missing.txt"})

    client.chat.completions.create.side_effect = [
        make_response(tool_calls=[tool_call]),
        make_response(content="Handled the error.")
    ]

    registry.dispatch.side_effect = Exception("File not found")

    result = execute_agent(
        messages, client, "gpt-4o-mini", {}, registry
    )

    assert result == "Handled the error."

    tool_result = next(
        msg for msg in messages
        if isinstance(msg, dict) and msg.get("role") == "tool"
    )

    assert "Tool execution failed: File not found" in tool_result["content"]
