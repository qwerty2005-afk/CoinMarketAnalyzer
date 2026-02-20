import requests
from config import EBAY_AUTH_TOKEN, EBAY_API_URL


COINS_CATEGORY_ID = "11116"  # Coins & Paper Money


def fetch_prices(phrase):
    headers = {
        "Authorization": f"Bearer {EBAY_AUTH_TOKEN}",
        "Content-Type": "application/json",
    }

    params = {
        "q": phrase,
        "limit": "20",
        "sort": "price",
        "category_ids": COINS_CATEGORY_ID,
        "filter": "soldItemsOnly:true"
    }

    try:
        r = requests.get(EBAY_API_URL, headers=headers, params=params)

        if r.status_code != 200:
            print("❌ Błąd eBay:", r.status_code)
            return []

        data = r.json()
        prices = []

        words = phrase.lower().split()

        for item in data.get("itemSummaries", []):

            title = item.get("title", "").lower()

            # ❌ Odrzucamy repliki
            if any(bad in title for bad in ["copy", "replica", "plated", "fake"]):
                continue

            # ✅ Muszą występować wszystkie słowa z zapytania
            if not all(word in title for word in words):
                continue

            price = item.get("price", {}).get("value")

            if price:
                price = float(price)

                # ❌ Odrzucamy śmiesznie niskie ceny
                if price < 5:
                    continue

                prices.append(price)

        # Minimum 5 sensownych wyników
        if len(prices) < 5:
            return []

        return prices

    except Exception as e:
        print("❌ Błąd eBay:", e)
        return []


# TEST
if __name__ == "__main__":
    test_prices = fetch_prices("American Silver Eagle 1oz")
    print("Pobrane ceny:", test_prices)