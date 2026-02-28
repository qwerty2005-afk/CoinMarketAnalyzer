# -*- coding: utf-8 -*-
DB_FILE = "coin_prices.db"

# eBay
EBAY_AUTH_TOKEN = "ebay_auth_token"  
EBAY_API_URL = "https://api.ebay.com/buy/browse/v1/item_summary/search"

# Początkowe monety
COINS_LIST = [
    "Jan Paweł II moneta",
    "Mieszko I moneta",
    "100 lecie niepodległości moneta",
    "Lech Kaczyński moneta",
]

OCCASION_THRESHOLD = 0.8  # 80% średniej ceny uznawane za okazję
ALERT_INTERVAL = 600      # co ile sekund sprawdzać nowe ceny (w sekundach)
