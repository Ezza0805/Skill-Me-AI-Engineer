import json

with open("data/orders.json", "r") as file:
    orders = json.load(file)

def lookup_order_status(order_id: str) -> dict:
    return orders.get(
        order_id,
        {"error": "order not found"}
    )