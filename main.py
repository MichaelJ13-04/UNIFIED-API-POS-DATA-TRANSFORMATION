
import random
from datetime import datetime, timedelta
from decimal import Decimal

from faker import Faker
from flask import Flask, jsonify, request, Response
from spyne import Application, rpc, ServiceBase, Integer, Unicode, Decimal as SpyneDecimal, Array, ComplexModel
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication

fake = Faker()
app = Flask(__name__)
SKU_LIST = []
now = datetime.now()

for sku_id in range(1, 101):
    created = now - timedelta(days=random.randint(1, 365))
    SKU_LIST.append({
        "id": sku_id,
        "name": f"{fake.word().capitalize()} {fake.word().capitalize()}",
        "description": fake.sentence(nb_words=12),
        "price": round(random.uniform(10, 500), 2),
        "currency": "USD",
        "quantity_on_hand": random.randint(1, 50),
        "created": created.isoformat()
    })

SKU_BY_ID = {item["id"]: item for item in SKU_LIST}

def generate_orders():
    orders = []
    current = datetime.now()
    for _ in range(100):
        item = random.choice(SKU_LIST)
        quantity = random.randint(1, 10)
        txn_date = current - timedelta(days=random.randint(0, 60))
        orders.append({
            "id": random.randint(100000, 999999),
            "sku_id": item["id"],
            "sku_name": item["name"],
            "quantity": quantity,
            "unit_price": item["price"],
            "total_price": round(item["price"] * quantity, 2),
            "currency": "USD",
            "status": random.choice(["completed", "pending", "shipped", "failed"]),
            "transaction_date": txn_date.isoformat()
        })
    return orders

@app.get("/items")
def get_items():
    return jsonify(SKU_LIST)

@app.get("/orders")
def get_orders():
    return jsonify(generate_orders())

@app.post("/order")
def order_item():
    data = request.get_json(silent=True) or {}
    if "id" not in data or "quantity" not in data:
        return jsonify({"error": "Required fields: id, quantity"}), 400
    try:
        sku_id = int(data["id"])
        quantity = int(data["quantity"])
    except (TypeError, ValueError):
        return jsonify({"error": "id and quantity must be integers"}), 400
    item = SKU_BY_ID.get(sku_id)
    if item is None:
        return jsonify({"error": f"SKU id {sku_id} not found"}), 404
    return jsonify({
        "id": item["id"],
        "name": item["name"],
        "description": item["description"],
        "price_per_unit": f'{item["price"]} {item["currency"]}',
        "quantity_requested": quantity,
        "total_price": round(item["price"] * quantity, 2),
        "currency": data.get("currency", "USD"),
        "created": item["created"],
        "transaction_date": datetime.now().isoformat()
    })

class ItemSchema(ComplexModel):
    id = Integer
    name = Unicode
    description = Unicode
    price_per_unit = SpyneDecimal
    currency = Unicode
    quantity_on_hand = Integer
    created = Unicode

class OrderSchema(ComplexModel):
    id = Integer
    sku_id = Integer
    sku_name = Unicode
    quantity = Integer
    unit_price = SpyneDecimal
    total_price = SpyneDecimal
    currency = Unicode
    status = Unicode
    transaction_date = Unicode

class ECommerceService(ServiceBase):
    @rpc(_returns=Array(ItemSchema))
    def list_items(ctx):
        return [
            ItemSchema(
                id=x["id"], name=x["name"], description=x["description"],
                price_per_unit=Decimal(str(x["price"])), currency=x["currency"],
                quantity_on_hand=x["quantity_on_hand"], created=x["created"]
            ) for x in SKU_LIST
        ]

    @rpc(_returns=Array(OrderSchema))
    def list_orders(ctx):
        return [
            OrderSchema(
                id=x["id"], sku_id=x["sku_id"], sku_name=x["sku_name"],
                quantity=x["quantity"], unit_price=Decimal(str(x["unit_price"])),
                total_price=Decimal(str(x["total_price"])), currency=x["currency"],
                status=x["status"], transaction_date=x["transaction_date"]
            ) for x in generate_orders()
        ]

soap_application = Application(
    [ECommerceService],
    tns="http://localhost:5000/service",
    in_protocol=Soap11(validator="lxml"),
    out_protocol=Soap11()
)
soap_wsgi = WsgiApplication(soap_application)

@app.route("/service", methods=["GET", "POST"])
def soap_service():
    status_code = 200
    response_headers = {}
    def start_response(status, headers):
        nonlocal status_code, response_headers
        status_code = int(status.split()[0])
        response_headers = dict(headers)
    body = b"".join(soap_wsgi(request.environ, start_response))
    return Response(body, status=status_code, headers=response_headers)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
