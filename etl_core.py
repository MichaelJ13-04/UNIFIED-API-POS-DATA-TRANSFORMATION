
import hashlib
import json
from ingestion import fetch_items, fetch_orders
from models import db, UnifiedRecord

def make_hash(payload):
    raw = json.dumps(payload, sort_keys=True, default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def normalize_item(item):
    source_id = item.get("id")
    return {
        "source_type": "items",
        "source_record_id": str(source_id) if source_id is not None else None,
        "sku_id": "SPTBG-" + str(source_id) if source_id is not None else None,
        "sku_name": item.get("name"),
        "quantity": item.get("quantity_on_hand"),
        "unit_price": float(item["price"]) if item.get("price") is not None else None,
        "total_price": None,
        "currency": item.get("currency"),
        "status": None,
        "transaction_date": item.get("created"),
        "raw_payload_hash": make_hash(item)
    }

def normalize_order(order):
    source_sku_id = order.get("sku_id")
    return {
        "source_type": "orders",
        "source_record_id": str(order.get("id")) if order.get("id") is not None else None,
        "sku_id": "SPTBG-" + str(source_sku_id) if source_sku_id is not None else None,
        "sku_name": order.get("sku_name"),
        "quantity": int(order["quantity"]) if order.get("quantity") not in (None, "") else None,
        "unit_price": float(order["unit_price"]) if order.get("unit_price") not in (None, "") else None,
        "total_price": float(order["total_price"]) if order.get("total_price") not in (None, "") else None,
        "currency": order.get("currency"),
        "status": order.get("status"),
        "transaction_date": order.get("transaction_date"),
        "raw_payload_hash": make_hash(order)
    }

def run_etl():
    items = fetch_items()
    orders = fetch_orders()
    UnifiedRecord.query.delete()
    db.session.commit()
    for item in items:
        db.session.add(UnifiedRecord(**normalize_item(item)))
    for order in orders:
        db.session.add(UnifiedRecord(**normalize_order(order)))
    db.session.commit()
    return {"items_loaded": len(items), "orders_loaded": len(orders)}
