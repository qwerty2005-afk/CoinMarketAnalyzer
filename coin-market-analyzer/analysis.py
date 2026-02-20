from dataclasses import dataclass
from typing import List, Optional
from db import save_price
from config import USE_MOCK, OCCASION_THRESHOLD
from services.mock_service import fetch_prices as fetch_mock
from services.ebay_service import fetch_prices as fetch_ebay

@dataclass
class PriceResult:
    coin_id: int
    coin: str
    min_price: Optional[float]
    max_price: Optional[float]
    avg_price: Optional[float]

def analyze_coin(coin_id, coin_name) -> PriceResult:
    prices = fetch_mock(coin_name) if USE_MOCK else fetch_ebay(coin_name)
    if not prices:
        return PriceResult(coin_id, coin_name, None, None, None)
    min_p = min(prices)
    max_p = max(prices)
    avg_p = round(sum(prices)/len(prices), 2)
    save_price(coin_id, min_p, max_p, avg_p)
    return PriceResult(coin_id, coin_name, min_p, max_p, avg_p)

def check_occasion(result: PriceResult):
    if result.min_price and result.avg_price and result.min_price < result.avg_price * OCCASION_THRESHOLD:
        return True
    return False
