import pytest
from harness.tools.registry import Tool, ToolRegistry,tool


@pytest.fixture
def registry():
    return ToolRegistry()


def test_register_tool(registry):
    tool = Tool(
        name="hello",
        description="Returns hello",
        function=lambda: "Hello",
        schema={}
    )

    registry.register(tool)
    assert registry._tools["hello"] is tool


def test_get_schemas(registry):
    tool = Tool(
            name="add",
            description="Adds two numbers",
            function=lambda a, b: a + b,
            schema={
                "type": "object",
                "properties": {
                    "a": {"type": "integer"},
                    "b": {"type": "integer"}
                },
                "required": ["a", "b"]
            }
        )

    registry.register(tool)
    schemas = registry.get_schemas()

    assert len(schemas) == 1
    assert schemas[0]["type"] == "function"
    assert schemas[0]["function"]["name"] == "add"
    assert schemas[0]["function"]["description"] == "Adds two numbers"
    assert schemas[0]["function"]["parameters"] == tool.schema


def test_dispatch(registry):
    tool = Tool(
        name="add",
        description="Adds two numbers",
        function=lambda a, b: a + b,
        schema={}
    )

    registry.register(tool)

    assert registry.dispatch("add", {"a": 10, "b": 20}) == "30"

def test_dispatch_unknown_tool(registry):
    result = registry.dispatch("unknown", {})

    assert result == "error: unknown tool 'unknown'"

def test_dispatch_handles_exception(registry):
    def failing_tool():
        raise ValueError("Something went wrong")

    tool = Tool(
        name="failing",
        description="Fails intentionally",
        function=failing_tool,
        schema={}
    )

    registry.register(tool)

    result = registry.dispatch("failing", {})

    assert result == "error: ValueError: Something went wrong"


def test_duplicate_registration_replaces_old_tool(registry):
    old_tool = Tool(
        name="hello",
        description="Old version",
        function=lambda: "old",
        schema={}
    )

    new_tool = Tool(
        name="hello",
        description="New version",
        function=lambda: "new",
        schema={}
    )

    registry.register(old_tool)
    registry.register(new_tool)

    assert registry.dispatch("hello", {}) == "new"


def test_empty_registry(registry):
    assert registry.get_schemas() == []



def test_tool_decorator_registers_function():
    from harness.tools.registry import registry as global_registry

    @tool
    def test_greeting():
        """Returns a greeting."""
        return "Hello"

    registered = global_registry._tools["test_greeting"]

    assert registered.name == "test_greeting"
    assert registered.description == "Returns a greeting."
    assert registered.function is test_greeting

def test_decorated_function_remains_callable():
    from harness.tools.registry import registry as global_registry

    @tool
    def test_add(a: int, b: int):
        """Adds two numbers."""
        return a + b

    assert test_add(10, 20) == 30
    assert global_registry.dispatch("test_add", {"a": 10, "b": 20}) == "30"
