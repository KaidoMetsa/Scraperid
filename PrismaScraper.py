import requests
import json
import time
import pandas as pd  # pip install pandas openpyxl

url = "https://graphql-api.prismamarket.ee/"

headers = {
    "User-Agent": "Mozilla/5.0",
    "Content-Type": "application/json",
    "Origin": "https://www.prismamarket.ee",
    "Referer": "https://www.prismamarket.ee/"
}

limit = 24
from_offset = 0
total_products = None
all_products = []

while True:
    payload = {
        "operationName": "RemoteFilteredProducts",
        "variables": {
            "includeStoreEdgePricing": True,
            "storeEdgeId": "542860184",
            "facets": [
                {"key": "brandName", "order": "asc"},
                {"key": "labels"}
            ],
            "generatedSessionId": "db774a8c-afee-4a5b-b583-2d83d4cec4b0",
            "includeAgeLimitedByAlcohol": True,
            "limit": limit,
            "queryString": "",
            "slug": "piim-munad-ja-rasvad",
            "storeId": "542860184",
            "useRandomId": False,
            "from": from_offset
        },
        "extensions": {
            "persistedQuery": {
                "version": 1,
                "sha256Hash": "1b26a4342fc8c1d98f8afed1f57da721aad937ee887d8d5cd8d9e392131ce832"
            }
        }
    }

    response = requests.post(url, headers=headers, json=payload)
    data = response.json()

    if "data" not in data or "store" not in data["data"]:
        print("⚠️ No products found, stopping.")
        break

    store_products = data["data"]["store"]["products"]
    items = store_products.get("items", [])

    if total_products is None:
        total_products = store_products.get("total", 0)
        print(f"Total products to fetch: {total_products}")

    if not items:
        break

    for p in items:
        name = p.get("name", "N/A")
        price = p.get("pricing", {}).get("currentPrice", p.get("price", "N/A"))
        all_products.append((name, price))
        print(f"{name} - {price}€")

    from_offset += limit
    if from_offset >= total_products:
        break

    time.sleep(0.2)

# ✅ Save to Excel
df = pd.DataFrame(all_products, columns=["Name", "Price"])
df.to_excel("PrismaProducts.xlsx", index=False)
print(f"\n✅ Finished fetching {len(all_products)} products. Saved to PrismaProducts.xlsx")
