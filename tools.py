"""
LangChain tools for querying the supply chain mock database.
"""

import json
from langchain_core.tools import tool
from data import ORDERS, DELIVERIES, INVENTORY, SUPPLIERS


@tool
def get_order_status(order_id: str) -> str:
    """
    Get the status and details of a supply chain order by order ID.
    Use this when the user asks about an order, its status, items, customer, or value.
    Example order IDs: ORD-1001, ORD-1002, ORD-1003
    """
    order_id = order_id.strip().upper()
    order = ORDERS.get(order_id)
    if not order:
        available = ", ".join(ORDERS.keys())
        return f"Order '{order_id}' not found. Available orders: {available}"

    items_text = "\n".join(
        f"  - {item['description']} (Part: {item['part_number']}, Qty: {item['quantity']}, Unit Price: ${item['unit_price']})"
        for item in order["items"]
    )

    result = f"""
Order ID: {order['order_id']}
Customer: {order['customer']}
Status: {order['status']}
Priority: {order['priority']}
Order Date: {order['order_date']}
Expected Delivery: {order['expected_delivery']}
Total Value: ${order['total_value']:,.2f}

Items Ordered:
{items_text}
"""
    if "cancellation_reason" in order:
        result += f"\nCancellation Reason: {order['cancellation_reason']}"

    return result.strip()


@tool
def get_delivery_tracking(order_id: str) -> str:
    """
    Get delivery tracking information for an order by order ID.
    Use this when the user asks about shipping, tracking, delivery location, carrier, or ETA.
    Example order IDs: ORD-1001, ORD-1002, ORD-1005
    """
    order_id = order_id.strip().upper()
    delivery = DELIVERIES.get(order_id)
    if not delivery:
        available = ", ".join(DELIVERIES.keys())
        return f"No delivery tracking found for order '{order_id}'. Available: {available}"

    checkpoints_text = ""
    if delivery["checkpoints"]:
        checkpoints_text = "\nTracking History:\n" + "\n".join(
            f"  [{cp['timestamp']}] {cp['location']} — {cp['event']}"
            for cp in delivery["checkpoints"]
        )
    else:
        checkpoints_text = "\nTracking History: No checkpoints yet."

    result = f"""
Order ID: {delivery['order_id']}
Tracking Number: {delivery['tracking_number']}
Carrier: {delivery['carrier']}
Status: {delivery['status']}
Origin: {delivery['origin']}
Destination: {delivery['destination']}
Dispatched: {delivery['dispatched_date']}
Estimated Arrival: {delivery['estimated_arrival']}
Current Location: {delivery['current_location']}
Last Updated: {delivery['last_update']}
{checkpoints_text}
"""
    if "actual_delivery" in delivery:
        result += f"\nActual Delivery Date: {delivery['actual_delivery']}"

    return result.strip()


@tool
def check_inventory_levels(part_number: str) -> str:
    """
    Check inventory levels for a specific part by part number, or pass 'ALL' to see all inventory.
    Use this when the user asks about stock levels, availability, warehouse location, or reorder status.
    Example part numbers: BRK-4521, ENG-8810, ELC-5501, ALL
    """
    part_number = part_number.strip().upper()

    if part_number == "ALL":
        lines = ["Current Inventory Summary:\n"]
        for pn, item in INVENTORY.items():
            lines.append(
                f"  {pn} | {item['description'][:35]:<35} | "
                f"On Hand: {item['quantity_on_hand']:>5} | "
                f"Available: {item['quantity_available']:>5} | "
                f"Status: {item['status']}"
            )
        return "\n".join(lines)

    item = INVENTORY.get(part_number)
    if not item:
        available = ", ".join(INVENTORY.keys())
        return f"Part '{part_number}' not found. Available parts: {available}"

    return f"""
Part Number: {item['part_number']}
Description: {item['description']}
Category: {item['category']}
Warehouse Location: {item['warehouse_location']}

Stock Levels:
  On Hand:    {item['quantity_on_hand']} units
  Reserved:   {item['quantity_reserved']} units
  Available:  {item['quantity_available']} units

Reorder Point:    {item['reorder_point']} units
Reorder Quantity: {item['reorder_quantity']} units
Status: {item['status']}

Unit Cost: ${item['unit_cost']:.2f}
Supplier: {item['supplier_id']}
Last Restocked: {item['last_restocked']}
""".strip()


@tool
def get_supplier_info(supplier_id: str) -> str:
    """
    Get detailed information about a supplier by supplier ID, or pass 'ALL' to list all suppliers.
    Use this when the user asks about suppliers, vendor contacts, lead times, reliability, or contracts.
    Example supplier IDs: SUP-001, SUP-002, SUP-003, ALL
    """
    supplier_id = supplier_id.strip().upper()

    if supplier_id == "ALL":
        lines = ["All Suppliers:\n"]
        for sid, sup in SUPPLIERS.items():
            lines.append(
                f"  {sid} | {sup['name']:<30} | Lead Time: {sup['lead_time_days']} days | "
                f"Reliability: {sup['reliability_score']}% | Status: {sup['status']}"
            )
        return "\n".join(lines)

    supplier = SUPPLIERS.get(supplier_id)
    if not supplier:
        available = ", ".join(SUPPLIERS.keys())
        return f"Supplier '{supplier_id}' not found. Available suppliers: {available}"

    categories = ", ".join(supplier["categories"])

    return f"""
Supplier ID: {supplier['supplier_id']}
Name: {supplier['name']}
Status: {supplier['status']}

Contact:
  Person: {supplier['contact_person']}
  Email:  {supplier['email']}
  Phone:  {supplier['phone']}
  Address: {supplier['address']}

Categories: {categories}
Lead Time: {supplier['lead_time_days']} days
Reliability Score: {supplier['reliability_score']}%
Payment Terms: {supplier['payment_terms']}
Contract Expiry: {supplier['contract_expiry']}

Notes: {supplier['notes']}
""".strip()