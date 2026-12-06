from mcp.server import MCPServer
from pathlib import Path
import sys
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from services.database import get_connection

mcp = MCPServer("customer-support-orders")



@mcp.tool()
def lookup_order(
    order_number: str,
    tenant_id: str = ""
) -> dict:
    """
    Look up an order using its order number.

    Returns order information if the order exists.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                order_number,
                customer_name,
                product,
                purchase_date,
                status
            FROM orders
            WHERE tenant_id = ?
            AND order_number = ?
        """, (tenant_id, order_number))

        order = cursor.fetchone()

        if order is None:
            return {
                "found": False,
                "message": "Order not found"
            }

        columns = [
            column[0] for column in cursor.description
        ]

        order_data = dict(zip(columns, order))

        return {
            "found": True,
            "order": order_data
        }

    finally:
        connection.close()


if __name__ == "__main__":
    mcp.run()    
