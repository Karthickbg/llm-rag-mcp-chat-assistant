
import json
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters


PROJECT_ROOT = Path(__file__).resolve().parents[1]

ORDER_SERVER_PATH = (
    PROJECT_ROOT / "mcp_servers" / "order_server.py"
)

# ORDER_SERVER = StdioServerParameters(
#     command="uv",
#     args=[
#         "run",
#         "python",
#         "mcp_servers/order_server.py",
#     ],
# )

ORDER_SERVER = StdioServerParameters(
    command=sys.executable,
    args=[
        str(ORDER_SERVER_PATH)
    ],
    cwd=str(PROJECT_ROOT),
)


async def get_order_mcp_tools():
    async with Client(ORDER_SERVER) as client:
        result = await client.list_tools()

        tools = []

        for tool in result.tools:
            tools.append({
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.input_schema,
                },
            })

        return tools


async def call_order_mcp_tool(
    tool_name: str,
    arguments: dict,
    tenant_id: str = ""
):
    # Override any tenant_id supplied by the model.
    arguments = {
        **arguments,
        "tenant_id": tenant_id
    }
    async with Client(ORDER_SERVER) as client:
        result = await client.call_tool(
            tool_name,
            arguments,
        )

        # Prefer structured output if the server provides it
        if result.structured_content is not None:
            return result.structured_content

        # Otherwise, extract text content
        text_parts = [
            item.text
            for item in result.content
            if hasattr(item, "text")
        ]

        text = "\n".join(text_parts)

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return {"result": text}
