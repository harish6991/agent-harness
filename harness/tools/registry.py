from dataclasses import dataclass
from typing import Any, Callable
import inspect
from pydantic import TypeAdapter

@dataclass
class Tool:
    """A registered tool — wraps a Python function with its metadata."""
    name: str
    description: str
    function: Callable
    schema: dict


class ToolRegistry:

    def __init__(self) -> None:
        # Tools indexed by name for O(1) dispatch lookup.
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        # Last-write-wins if the same name is registered twice.
        self._tools[tool.name] = tool

    def get_schemas(self) -> list[dict]:
        return [
        {
            "type": "function",
            "function": {
                "name": t.name,
                "description": t.description,
                "parameters": t.schema,
            },
        }
        for t in self._tools.values()
    ]

    def dispatch(self, name: str, arguments: dict[str, Any]) -> str:
        ## Call the named tool with the given arguments. Returns its string outpu
        if name not in self._tools:
            return f"error: unknown tool '{name}'"
        try:
            result = self._tools[name].function(**arguments)
            return str(result)
        except Exception as e:
            return f"error: {type(e).__name__}: {e}"



# The single global registry the rest of the harness imports.
registry = ToolRegistry()



def tool(func: Callable) -> Callable:
    # below extract the meta data from the function itself
    name = func.__name__
    description = inspect.getdoc(func) or ""

    # build a JSON schema for the function's parameters via pydantic.
    schema = TypeAdapter(func).json_schema()

    registry.register(Tool(
        name=name,
        description=description,
        function=func,
        schema=schema,
    ))

    return func
