
import requests
import xml.etree.ElementTree as ET

SOURCE_REST_URL = "http://127.0.0.1:5000"
SOURCE_SOAP_URL = SOURCE_REST_URL + "/service"
SOAP_NS = "http://localhost:5000/service"

def fetch_items():
    response = requests.get(SOURCE_REST_URL + "/items", timeout=20)
    response.raise_for_status()
    return response.json()

def fetch_orders():
    envelope = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<soap11:Envelope xmlns:soap11="http://schemas.xmlsoap.org/soap/envelope/" '
        'xmlns:tns="' + SOAP_NS + '">'
        '<soap11:Header/><soap11:Body><tns:list_orders/>'
        '</soap11:Body></soap11:Envelope>'
    )
    headers = {"Content-Type": "text/xml; charset=utf-8", "SOAPAction": ""}
    response = requests.post(SOURCE_SOAP_URL, data=envelope.encode("utf-8"),
                             headers=headers, timeout=30)
    response.raise_for_status()
    root = ET.fromstring(response.content)

    body = next((n for n in root.iter() if n.tag.split("}")[-1] == "Body"), None)
    if body is None:
        raise ValueError("SOAP response has no Body element")

    wrapper = next((n for n in body.iter()
                    if n.tag.split("}")[-1] == "list_ordersResponse"), None)
    if wrapper is None:
        fault = next((n for n in body.iter() if n.tag.split("}")[-1] == "Fault"), None)
        if fault is not None:
            raise RuntimeError("SOAP fault: " + " ".join(fault.itertext()))
        raise ValueError("SOAP list_ordersResponse was not found")

    orders = []
    for record in wrapper.iter():
        fields = {}
        for child in list(record):
            key = child.tag.split("}")[-1]
            fields[key] = (child.text or "").strip()
        if "sku_id" in fields:
            orders.append(fields)

    if not orders:
        raise ValueError("No order records could be parsed from SOAP response")
    return orders
