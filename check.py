"""Checks each listing, writes status.json, and sends a push when one comes back in stock."""
import datetime, json, os, re, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (compatible; personal-restock-checker)"}

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
        return r.read().decode("utf-8", "replace")

def shopify(item):
    """Shopify shops publish product data at /products/<name>.js (prices in cents)."""
    base, handle = item["url"].split("?")[0].split("/products/")
    base = base.split("/collections/")[0]
    data = json.loads(get(f"{base}/products/{handle}.js"))
    skip = item.get("skip_variant")
    variants = [v for v in data["variants"] if not (skip and skip in v["title"])]
    if not variants:
        return "unknown", None
    live = [v for v in variants if v["available"]]
    price = min(v["price"] for v in (live or variants)) / 100
    return ("in" if live else "out"), price

def walk(node):
    if isinstance(node, dict):
        yield node
        for v in node.values():
            yield from walk(v)
    elif isinstance(node, list):
        for v in node:
            yield from walk(v)

def structured_data(item):
    """Other shops: read the schema.org product block search engines use."""
    html = get(item["url"])
    for block in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S | re.I):
        try:
            data = json.loads(block.strip())
        except ValueError:
            continue
        for node in walk(data):
            if "offers" in node and "guillotine" in str(node.get("name", "")).lower():
                offers = [o for o in walk(node["offers"]) if "availability" in o]
                if not offers:
                    continue
                live = [o for o in offers if str(o["availability"]).endswith(("InStock", "LimitedAvailability"))]
                try:
                    price = float((live or offers)[0].get("price"))
                except (TypeError, ValueError):
                    price = None
                return ("in" if live else "out"), price
    return "unknown", None

def check(item):
    methods = [shopify, structured_data] if "/products/" in item["url"] else [structured_data]
    for method in methods:
        try:
            status, price = method(item)
            if status != "unknown":
                return status, price
        except Exception as e:
            print(f"{item['store']}: {method.__name__} failed: {e}")
    return "unknown", None

def notify(topic, item, price):
    text = f"{item['store']} has Guillotine in stock" + (f" for ${price:.2f}" if price else "")
    req = urllib.request.Request(f"https://ntfy.sh/{topic}", data=text.encode(),
        headers={"Title": "Guillotine is back!", "Priority": "high", "Click": item["url"]})
    urllib.request.urlopen(req, timeout=20).close()

def main():
    config = json.load(open("config.json"))
    old = {}
    if os.path.exists("status.json"):
        old = {r["url"]: r for r in json.load(open("status.json"))["results"]}
    results = []
    for item in config["listings"]:
        status, price = check(item)
        alerted = old.get(item["url"], {}).get("alerted", False)
        fair = price is None or price <= config["max_price"]
        if status == "out":
            alerted = False
        elif status == "in" and fair and not alerted:
            try:
                notify(config["ntfy_topic"], item, price)
                alerted = True
            except Exception as e:
                print(f"Alert failed, will retry next run: {e}")
        results.append({"store": item["store"], "url": item["url"], "status": status,
                        "price": price, "alerted": alerted})
        print(item["store"], status, price)
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    json.dump({"checked": now, "results": results}, open("status.json", "w"), indent=2)

if __name__ == "__main__":
    main()
