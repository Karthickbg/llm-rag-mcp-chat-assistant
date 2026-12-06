import asyncio
from pathlib import Path
import sys
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from services.mcp_client import get_order_mcp_tools


async def main():
    print("Connecting to order MCP server...")

    tools = await get_order_mcp_tools()

    print("Available MCP tools:")
    for tool in tools:
        print(tool)


if __name__ == "__main__":
    asyncio.run(main())
